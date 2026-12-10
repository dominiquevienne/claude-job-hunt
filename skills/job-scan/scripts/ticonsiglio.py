#!/usr/bin/env python3
"""TiConsiglio (`www.ticonsiglio.com`, Italy): an editorial site that writes one article per public
competition («concorso») or recruiting employer. One row per ARTICLE. Issue #2205.

  ticonsiglio.py list [--section concorsi|offerte] [--pages N] [--limit N] [--max-age 60]

A SECONDARY SOURCE, NEVER SUMMED

The site draws on inPA, the official portal the adapter `inpa` already covers, on the official
gazette and on employers' own pages. `same_as: "inpa:<id>"` is written only when the article itself
links exactly one inPA notice, in the form `inpa.py` writes. An article with several is given
`inpa_ids` and no `same_as`. An article with none may still overlap: nothing here proves it does not.

THE RULES (read 2026-12-10). ClaudeBot has a named group and Claude-User falls under `*`; both are
allowed everything but `/*?s=`, the site's search. `anthropic-ai`, refused, is a name we do not send.
No `Crawl-delay`: 2 s is ours. The terms (`/condizioni-di-utilizzo/`, read 13:14 UTC)
reserve the contents for personal use and forbid copying them, and write nothing on automated access:
no article text is emitted.

THE ROUTE

1. Five lists (`HUBS`) and the first page of `/ricerca-concorsi/` carry structured cards: entity,
   region, posts, deadline, each linking its article.
2. The two archives `/concorsi-pubblici/` and `/offerte-di-lavoro/` are walked by `/page/N/`,
   newest first, until the articles are older than `--max-age`.
3. Every article kept so far is opened, for its closing date and its inPA link.

**`/ricerca-concorsi/` states the total (1 176 on 2026-12-10) and only its first 30 are in the page.**
The other pages come from a data address its script calls, which is not used. Many of those
competitions have no article at all, so the rows here are articles and are not comparable one to one.

THE CLOSING DATE is the card's, when the article has a card: the latest, when it has several.
Otherwise it is read in the article's own sentences about applying («Le domande si presentano online
entro giovedì 17 dicembre 2026»), the LATEST such date, because one article can cover several
competitions and the article is open while one of them is. An article that writes none is kept up to
`--max-age` days after publication. **An article whose competition is over says so in a note at its top
(«Le domande per questo bando si sono chiuse il …»): that note closes it, whatever else it writes.** A
sentence of the article saying the same («le domande si sono chiuse il …») closes it when no date to
come is read. A title that announces a hiring event («Recruiting Day a Roma il 24 novembre 2026») and
writes no limit closes on the day of the event (`closes_from: "event"`).

NOT EMITTED, AND COUNTED: closed; old; the weekly and monthly round-ups and the news; competitions
announced and not open yet; grants and courses; «lavora con noi» guides to an employer.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import Open, add_max_age, day, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.ticonsiglio.com"
BASE = f"https://{HOST}"
SECTIONS = {"concorsi": "/concorsi-pubblici/", "offerte": "/offerte-di-lavoro/"}
SEARCH = "/ricerca-concorsi/"
HUBS = ("/concorsi-pubblici/", "/concorsi-pubblici/concorsi-diplomati/", "/concorsi-pubblici/concorsi-laureati/",
        "/concorsi-pubblici/concorsi-licenza-media/", "/concorsi-pubblici/maxi-concorsi/")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
REFUSALS = (401, 403, 429)    # the host refused: nothing more is asked of it in this run

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "kind", "employer", "regions", "posts", "education",
        "posted", "closes", "closes_from", "aggregated_from", "same_as", "inpa_ids", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
YEARS = re.compile(r"(?:19|20)\d\d(?:\s*[-/]\s*\d{1,4}|\s+(?:19|20)\d\d){1,2}")    # «Bando 2026 2027», «2026-2027»: no telephone

ARTICLE = re.compile(r'<article class="entry-tpl-grid[^"]*?\bpost-(\d+) ([^"]*)">(.*?)</article>', re.S)
HUB_CARD = re.compile(r'<article class="tcca-card"(.*?)</article>', re.S)
INPA = re.compile(r"https://(?:www\.)?inpa\.gov\.it/bandi-e-avvisi/dettaglio-bando-avviso/\?concorso_id=([0-9a-f]{32})(?![0-9a-f])")

MONTHS = {m: i for i, m in enumerate(("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
                                      "settembre", "ottobre", "novembre", "dicembre"), 1)}
# «entro [le ore 12:00 di] [giovedì] 17 dicembre 2026», «fino al 18 …», «al 14 …», «entro l'11 …»
DEADLINE = re.compile(r"(?:\bentro\b|\bfino\b|\bscad\w+|\bal(?:l['’])?)(?:[^.;]|(?<=\d)\.(?=\d)){0,45}?\b(\d{1,2})[°º]?\s+(" + "|".join(MONTHS) + r")\s+(20\d\d)\b", re.I)
APPLYING = re.compile(r"\b(?:domand[ae]|candidatur[ae]|candidars\w+|candidarti|adesion[ei]|partecipare|iscrizion[ei]|c['’]è tempo)\b", re.I)

# a date that limits something else in a sentence about applying: a degree to obtain, the period of the post
OTHER_LIMIT = re.compile(r"(?:\bsi laurea|\blaure(?:ino|ano|arsi)|\bconsegu\w+[^.;]{0,30}|\bperiodo dal\b[^.;]{0,30})\s*$", re.I)
CLOSED_NOTE = re.compile(r'<div class="tc-scaduto"[^>]*>(.*?)</div>', re.S)
EVENT = re.compile(r"\brecruiting day\b.*?\b(\d{1,2})[°º]?\s+(" + "|".join(MONTHS) + r")\s+(20\d\d)\b", re.I)    # a hiring event is over after its day
CLOSED_SAID = re.compile(r"\b(?:domande|candidature) (?:si )?sono chiuse\b", re.I)
CLOSED_ON = re.compile(r"si sono chiuse il (\d{1,2})[°º]? (" + "|".join(MONTHS) + r") (20\d\d)", re.I)

REGIONS = {"abruzzo": "Abruzzo", "basilicata": "Basilicata", "calabria": "Calabria", "campania": "Campania",
           "emilia-romagna": "Emilia Romagna", "friuli-venezia-giulia": "Friuli Venezia Giulia", "lazio": "Lazio",
           "liguria": "Liguria", "lombardia": "Lombardia", "marche": "Marche", "molise": "Molise", "piemonte": "Piemonte",
           "puglia": "Puglia", "sardegna": "Sardegna", "sicilia": "Sicilia", "toscana": "Toscana",
           "trentino-alto-adige": "Trentino Alto Adige", "umbria": "Umbria", "valle-daosta": "Valle d'Aosta", "veneto": "Veneto"}

ROUNDUP, UPCOMING, GRANT, GUIDE = "round-up or news", "announced, not open yet", "grant or course", "guide to an employer"
DIPLOMA = "recognition of a diploma, no post"
CATEGORY_ASIDE = {"concorsi-in-scadenza": ROUNDUP, "prove-concorsi": ROUNDUP, "news-pubblica-amministrazione": ROUNDUP,
                  "prossimi-concorsi-pubblici": UPCOMING, "borse-di-studio": GRANT, "corsi": GRANT}
TITLE_ASIDE = ((re.compile(r"^concorsi pubblici\b.*\b(?:20\d\d|scaden\w+)", re.I), ROUNDUP),
               (re.compile(r"\bbando in arrivo\b", re.I), UPCOMING),
               (re.compile(r"\bborse? di studio\b", re.I), GRANT),
               (re.compile(r"\briconoscimento del titolo\b", re.I), DIPLOMA),
               (re.compile(r"\blavora con noi\b", re.I), GUIDE))


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ticonsiglio] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(code, body); code None when the connection itself failed: one lost page is counted, not the end of the run."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "it,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def scrub(title):
    """(title, what was actually taken out of it)"""
    took = []
    out = MAIL_RE.sub("[e-mail withheld]", title)
    if out != title:
        took.append("title:e-mail")
    done = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) or YEARS.fullmatch(m.group(0)) else "[telephone withheld]", out)
    if done != out:
        took.append("title:telephone")
    return done, took


def slug_of(url):
    m = re.fullmatch(r"https://www\.ticonsiglio\.com/([a-z0-9-]+)/", url)
    return m.group(1) if m else None


def number(s):
    m = re.search(r"\d[\d.]*", s or "")
    return int(m.group(0).replace(".", "")) if m else None


def hub_cards(page):
    """{article url: [competition, …]} from the structured cards of a list page, the hidden ones included."""
    out = collections.defaultdict(list)
    for attrs_body in HUB_CARD.findall(page):
        link = re.search(r'class="tcca-card-title"><a href="([^"]+)"[^>]*>(.*?)</a>', attrs_body, re.S)
        if not link:
            continue
        meta = [text(x) for x in re.findall(r"<li>(.*?)</li>", (re.search(r'class="tcca-meta".*?</ul>', attrs_body, re.S) or [""])[0], re.S)]
        closes = re.search(r'Scadenza\s*<time datetime="(\d{4}-\d\d-\d\d)', attrs_body)
        posts = next((number(x) for x in meta if re.fullmatch(r"[\d.]+ post[oi]", x)), None)
        since = re.search(r'data-published="(\d+)"', attrs_body)
        name = text(link.group(2))
        profiles = re.search(r'class="tcca-profiles">(.*?)</ul>', attrs_body, re.S)
        out[link.group(1)].append({
            "profiles": sorted(text(x) for x in re.findall(r"<li>(.*?)</li>", profiles.group(1), re.S)) if profiles else [],
            "employer": name.split(" — ")[0], "title": name, "posts": posts, "closes": closes.group(1) if closes else None,
            "region": meta[0] if meta and not re.match(r"[\d.]+ post", meta[0]) else None,
            "education": next((x for x in meta if x in ("Diploma", "Laurea", "Licenza media", "Qualifica professionale")), None),
            "posted": datetime.datetime.fromtimestamp(int(since.group(1)), datetime.timezone.utc).date().isoformat() if since else None})
    return out


def search_cards(page):
    """(stated total, {article url: [competition, …]}) from the first page the search serves; (None, {}) if unreadable."""
    m = re.search(r"var TCRC_CONFIG = ", page)
    try:
        first = json.JSONDecoder().raw_decode(page[m.end():])[0]["initial"]
        total, items = int(first["total"]), list(first["items"])
    except (AttributeError, ValueError, KeyError, TypeError):
        return None, {}
    out = collections.defaultdict(list)
    for it in items:
        if it.get("has_article") and it.get("article_url"):
            out[it["article_url"]].append({
                "profiles": [],
                "employer": it.get("entity") or None, "title": it.get("title"), "posts": it.get("positions") or None,
                "closes": (it.get("deadline_iso") or "")[:10] or None,
                "region": it.get("region_display") or None,
                "education": it.get("education_label") or None, "posted": None})
    return total, out


def merge(hubs, search):
    """One list of competitions per article. The same card stands on several lists, so they are joined by the most times
    ONE list shows it, never added up. The search cuts an article into its profiles and shows only some of them on its
    first page (50 posts of 60 for one article on 2026-12-10): it is used only for an article no list carries."""
    joined = collections.defaultdict(collections.Counter)
    for hub in hubs:
        for url, cs in hub.items():
            joined[url] |= collections.Counter(json.dumps(c, sort_keys=True) for c in cs)
    out = {url: [json.loads(k) for k in c.elements()] for url, c in joined.items()}
    return {**{url: cs for url, cs in search.items()}, **out}


def archive(page):
    """The articles of an archive page, in order, the structured cards above them left out."""
    out = []
    for pid, classes, body in ARTICLE.findall(page):
        link = re.search(r'entry-title"><a href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)
        when = re.search(r'class="entry-date" datetime="(\d{4}-\d\d-\d\d)', body)
        if not link:
            continue
        out.append({"pid": pid, "url": link.group(1), "title": text(link.group(2)), "posted": when.group(1) if when else None,
                    "labels": re.findall(r"\b(?:category|tag)-([\w-]+)", classes)})
    return out


def aside(art):
    """Why this article is no advert, by the site's own category or an explicit title; None when it is one."""
    for label in art["labels"]:
        if label in CATEGORY_ASIDE:
            return CATEGORY_ASIDE[label]
    return next((why for motif, why in TITLE_ASIDE if motif.search(art["title"])), None)


def body_of(page):
    """The article's own text: from `entry-content` to its end, the lists of other articles left out."""
    m = re.search(r'<div[^>]*\bclass="[^"]*\bentry-content\b[^"]*"[^>]*>', page)
    if not m:
        return None
    rest = page[m.end():]
    end = re.search(r'<(?:footer|aside|section)\b|class="[^"]*\b(?:g1-related-entries|golden-author-bio|entry-tpl-)', rest)
    return rest[:end.start()] if end else rest


def a_day(d, month, y):
    try:
        return datetime.date(int(y), MONTHS[month.lower()], int(d)).isoformat()
    except ValueError:
        return None


def deadline(body):
    """The latest date a sentence about applying gives as its limit; None when no sentence does."""
    found = []
    blocks = re.split(r"</(?:p|li|h\d|div|td)>|<br\s*/?>", body)
    for sentence in (x for b in blocks for x in re.split(r"[.;]\s+(?=[A-ZÈ«])", text(b))):
        if not APPLYING.search(sentence):
            continue
        for m in DEADLINE.finditer(sentence):
            if not OTHER_LIMIT.search(sentence[:m.start()]):
                found.append(a_day(*m.groups()))
    return max((x for x in found if x), default=None)


def closed_note(body):
    """(body without it, whether the site says applications are closed, since when). The site puts this note at the top
    of an article whose competition is over, with links to others still open, whose dates are not this one's."""
    note_ = CLOSED_NOTE.search(body)
    if not note_:
        return body, False, None
    on = CLOSED_ON.search(text(note_.group(1)))
    return body[:note_.start()] + body[note_.end():], True, a_day(*on.groups()) if on else None


def posts_of(cards):
    """The posts of an article. Its card for graduates and its card for diploma holders can each list the WHOLE article
    («3 posti» twice for the same three profiles, 2026-12-10), or each its own share: the profiles tell which. Two
    equal cards that name no profile do not, and give None."""
    shares = {}
    for c in cards:
        key = tuple(c["profiles"]) or (c["title"], c["posts"])
        if key in shares and not c["profiles"]:
            return None
        shares[key] = c["posts"]
    return sum(shares.values()) if shares and all(shares.values()) else None


def record(art, cards, body):
    title, took = scrub(art["title"])
    labels = [re.sub(r"^concorsi-", "", x) for x in art["labels"]]
    regions = list(dict.fromkeys([REGIONS[x] for x in labels if x in REGIONS] + [c["region"] for c in cards if c["region"]]))
    closes, origin = max((c["closes"] for c in cards if c["closes"]), default=None), "card"
    if not closes:
        closes = deadline(body)
        origin = "article" if closes else None
    event = None if closes else EVENT.search(art["title"])
    if event:
        closes = a_day(*event.groups())
        origin = "event" if closes else None
    inpa = list(dict.fromkeys(INPA.findall(htmlmod.unescape(body))))
    employers = list(dict.fromkeys(c["employer"] for c in cards if c["employer"]))
    rec = {"source": "ticonsiglio", "country": None if "estero" in labels else "IT",
           "ledger_id": f"ticonsiglio:{art['slug']}", "id": art["slug"], "url": art["url"], "title": title,
           "kind": art["kind"], "employer": "; ".join(employers) or None, "regions": regions or None,
           "posts": posts_of(cards),
           "education": "; ".join(dict.fromkeys(c["education"] for c in cards if c["education"])) or None,
           "posted": art["posted"], "closes": closes, "closes_from": origin,
           "aggregated_from": "inpa.gov.it" if inpa else None,
           "same_as": f"inpa:{inpa[0]}" if len(inpa) == 1 else None, "inpa_ids": inpa if len(inpa) > 1 else None,
           "withheld_fields": took or None}
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    o = Open(today or today_utc(), max_age=a.max_age)
    unread, why, seen, arts, repeats, stops = [], collections.Counter(), set(), [], 0, []
    sections = [a.section] if a.section else list(SECTIONS)
    refused = None

    def read(path):
        nonlocal refused
        url = path if path.startswith("https:") else BASE + path
        if refused:
            unread.append(url)
            return None
        code, page = get(url)
        if code in REFUSALS:
            refused = code
            stops.append(f"the host refused (HTTP {code}), nothing more was asked of it")
        if code != 200:
            unread.append(url)
            note(f"{url}: HTTP {code} — not read, named here")
            return None
        return page

    cards, total, kept_pages = {}, None, {}
    if "concorsi" in sections:
        hubs = []
        for path in HUBS:
            page = read(path)
            kept_pages[path] = page
            hubs.append(hub_cards(page) if page else {})
        page = read(SEARCH)
        total, found = search_cards(page) if page else (None, {})
        if page and total is None:
            unread.append(SEARCH)
            note(f"{SEARCH}: no readable first page in it — the markup changed; a misreading.")
        if any(kept_pages.values()) and not any(hubs):
            unread.append("the structured cards")
            note("no structured card on any list — the markup changed; a misreading.")
        cards = merge(hubs, found)

    pages = 0
    for kind in sections:
        path, n = SECTIONS[kind], 1
        while True:
            here = path if n == 1 else f"{path}page/{n}/"
            page = kept_pages.get(here) or (read(here) if here not in kept_pages else None)
            got = archive(page) if page else []
            if not got:
                if n == 1:
                    die(f"{BASE}{here}: no article read — the markup changed, or the page did not answer; "
                        "a misreading, not an empty board.", EXIT_REFUSED if refused else EXIT_PARTIAL)
                if page:
                    unread.append(here)
                    note(f"{here}: no article on it — the markup changed; a misreading.")
                stops.append(f"{kind}: stopped at page {n}, unreadable")
                break
            pages += 1
            for art in got:
                if art["url"] in seen:
                    repeats += 1
                    continue
                seen.add(art["url"])
                art["kind"] = kind
                arts.append(art)
            last = next((day(x["posted"]) for x in reversed(got) if x["posted"]), None)
            if o.max_age and last and (o.today - last).days > o.max_age:
                break
            if f"{path}page/{n + 1}/" not in page:
                break
            if a.pages and n >= a.pages:
                stops.append(f"{kind}: stopped by --pages at {n}, the pager goes on")
                break
            n += 1

    # a competition still open on its card, whose article is older than the walk
    extra = [u for u in cards if u not in seen]
    for url in extra:
        arts.append({"pid": None, "url": url, "title": None, "posted": next((c["posted"] for c in cards[url] if c["posted"]), None),
                     "labels": [], "kind": "concorsi"})

    emitted, empty, kinds, linked, several, no_country, dates = 0, collections.Counter(), collections.Counter(), 0, 0, 0, collections.Counter()
    limited = by_note = 0
    for art in arts:
        mine = cards.get(art["url"], [])
        art["slug"] = slug_of(art["url"])
        if not art["slug"]:
            why["address not of an article"] += 1
            continue
        reason = aside(art) if art["title"] else None
        if reason and not (reason == UPCOMING and mine):
            why[reason] += 1
            continue
        known = max((c["closes"] for c in mine if c["closes"]), default=None)
        aged = day(art["posted"]) and o.max_age and (o.today - day(art["posted"])).days > o.max_age
        if (known and day(known) < o.today) or (aged and not known):
            o.keep(known, art["posted"])    # settled without opening it
            continue
        if a.limit and emitted >= a.limit:
            limited += 1
            continue
        page = read(art["url"])
        if page is None:
            continue
        body = body_of(page)
        if body is None:
            unread.append(art["url"])
            note(f"{art['url']}: no article text in it — the markup changed; a misreading.")
            continue
        head = page[:page.find(body)]
        body, shut, since = closed_note(body)
        if shut:
            by_note += 1
            o.keep(since, art["posted"], closed=True)
            continue
        if not art["posted"]:   # some articles are shown without a date on the lists: the card's, else the article's own head
            when = re.search(r'class="entry-date" datetime="(\d{4}-\d\d-\d\d)', head)
            art["posted"] = next((c["posted"] for c in mine if c["posted"]), None) or (when.group(1) if when else None)
        if not art["title"]:
            h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
            art["title"] = text(h1.group(1)) if h1 else mine[0]["title"]
            if aside(art) and aside(art) != UPCOMING:
                why[aside(art)] += 1
                continue
        rec = record(art, mine, body)
        # some articles follow a competition to its end and say it in a sentence, not in the note
        over = CLOSED_SAID.search(text(body)) and not (day(rec["closes"]) and day(rec["closes"]) >= o.today)
        if not o.keep(rec["closes"], rec["posted"], closed=bool(over)):
            continue
        for k in ("employer", "regions", "posts", "closes"):
            empty[k] += rec[k] is None
        kinds[art["kind"]] += 1
        linked += rec["same_as"] is not None
        several += rec["inpa_ids"] is not None
        no_country += rec["country"] is None
        dates[rec["closes_from"]] += 1
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1

    note(f"{pages} archive page(s) read, {len(arts) - len(extra)} article(s) on them ({repeats} repeat(s) across the pages counted once), "
         f"{len(extra)} more from the cards of competitions still open; **{emitted} emitted**: {kinds['concorsi']} competition article(s), "
         f"{kinds['offerte']} of private employers.")
    note(o.said() + (f" {by_note} of the closed ones by the site's own note on the article." if by_note else ""))
    note("No advert, set aside: " + (", ".join(f"{v} {k}" for k, v in why.most_common()) or "none") + ".")
    note(f"Closing date: {dates['card']} from the site's card, {dates['article']} read in the article's sentences, {dates['event']} the day of a hiring event, {dates[None]} with none. "
         f"Without employer {empty['employer']}, region {empty['regions']}, number of posts {empty['posts']}: the title says them, no field does. "
         f"{no_country} filed under work abroad, country not established.")
    if "concorsi" in sections:
        note((f"The site states {total} open competitions" if total else "The total the site states was not read") + "; a row here is an ARTICLE, which can cover several, "
             "and many competitions have none. The rest of that list comes from a data address its script calls, not used.")
    note(f"A SECONDARY SOURCE: it overlaps the adapter `inpa` and is never to be summed with it. {linked} row(s) carry `same_as: inpa:<id>`, "
         f"{several} link several inPA notices (`inpa_ids`), {emitted - linked - several} name none, which does not establish that they are not there.")
    if limited:
        stops.append(f"--limit {a.limit}: {limited} article(s) not opened")
    if stops:
        note("STOPPED: " + "; ".join(stops) + ".")
    if unread:
        note(f"{len(unread)} page(s) not read: the count is a floor.")
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="TiConsiglio (Italy): public competitions and jobs, one row per article; overlaps inPA.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the archives and open each article")
    s_.add_argument("--section", choices=tuple(SECTIONS))
    s_.add_argument("--pages", type=int, help="archive pages per section at most")
    s_.add_argument("--limit", type=int, help="emit at most N rows")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
