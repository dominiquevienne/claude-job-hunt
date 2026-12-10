#!/usr/bin/env python3
"""Concorsando (`www.concorsando.it`, Italy): the one page on which a competition-preparation site
lists public competitions still open. Issue #2206.

  concorsando.py list [--limit N] [--max-age 60]

A SELECTION BY ITS OWN WORDS, AND A SECONDARY SOURCE

The page says it: «I bandi sono selezionati per rilevanza e numero di posti disponibili e provengono
da Gazzetta Ufficiale, portale InPA, Bollettini Regionali e siti istituzionali». On 2026-12-10 no
competition on it had fewer than 10 posts. Its count is never the country's, and it is never summed
with the adapter `inpa`. `same_as: "inpa:<id>"` is written only when the notice's own page links that
inPA notice, in the form `inpa.py` writes.

THE RULES (read 2026-12-10): `*` forbids `/batterie/*` only. No `Crawl-delay`: 2 s is ours. The
terms it links (`/blog/policy/`, read 13:28 UTC) govern its quiz simulator only: nothing on automated
access, nothing on the competition pages.

THE ROUTE: `/blog/concorsi-pubblici-non-scaduti/` carries every card in its HTML, with no pager and no
total: title, study title, region, sector, deadline. Then each notice's own page, for the employer, the
opening day and the official link. The data addresses its script calls are not used.

THE RECORD: one row per notice; `posts` is the number its title begins with. `opens` is kept: a notice
can be listed months before applications open. `employer_seat` is not carried: it is an office address,
not the place of work.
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

HOST = "www.concorsando.it"
LIST = f"https://{HOST}/blog/concorsi-pubblici-non-scaduti/"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
REFUSALS = (401, 403, 429)    # the host refused: nothing more is asked of it in this run

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "regions", "sector", "posts", "education",
        "opens", "closes", "aggregated_from", "same_as", "official_url", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
YEARS = re.compile(r"(?:19|20)\d\d(?:\s*[-/]\s*\d{1,4}|\s+(?:19|20)\d\d){1,2}")    # «Bando 2026 2027», «2026-2027»: no telephone

CARD = re.compile(r'<a class="filtribandi-card\b(.*?)</a>', re.S)
SLUG = re.compile(r"https://www\.concorsando\.it/blog/concorsi/([a-z0-9-]+)/")
INPA = re.compile(r"https://(?:www\.)?inpa\.gov\.it/bandi-e-avvisi/dettaglio-bando-avviso/\?concorso_id=([0-9a-f]{32})")
MONTHS = {m: i for i, m in enumerate(("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
                                      "settembre", "ottobre", "novembre", "dicembre"), 1)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[concorsando] {msg}", file=sys.stderr)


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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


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


def written_day(s):
    """«10 Dicembre 2026» -> 2026-12-10; None when it is not a day."""
    m = re.fullmatch(r"(\d{1,2})[°º]? (\w+) (20\d\d)", text(s))
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat() if m else None
    except (KeyError, ValueError):
        return None


def options(page, name):
    """{id: label} from the page's own filter, so that a card's region number reads as a region."""
    m = re.search(rf'data-filtro="{name}">(.*?)</select>', page, re.S)
    return {k: text(v) for k, v in re.findall(r'<option value="(\d+)">([^<]*)', m.group(1) if m else "") if k != "0"}


def cards(page):
    regions, sectors = options(page, "regione"), options(page, "settore")
    out = []
    for body in CARD.findall(page):
        link = re.search(r'href="([^"]+)"', body)
        slug = SLUG.fullmatch(link.group(1)) if link else None
        title = re.search(r'filtribandi-titolo">(.*?)</h3>', body, re.S)
        if not slug or not title:
            continue

        def labels(attr, names):
            ids = re.search(rf'data-{attr}="([\d,]+)"', body)
            return [names[i] for i in ids.group(1).split(",") if i in names] if ids else []
        until = re.search(r"Scade il <b>(.*?)</b>", body)
        study = re.search(r"Titolo di Studio</em>(.*?)</div>", body, re.S)
        posts = re.match(r"(\d[\d.]*) post[oi]\b", text(title.group(1)))
        out.append({"id": slug.group(1), "url": link.group(1), "title": text(title.group(1)),
                    "regions": labels("regione", regions) or None, "sector": "; ".join(labels("settore", sectors)) or None,
                    "posts": int(posts.group(1).replace(".", "")) if posts else None,
                    "education": text(study.group(1)) or None if study else None,
                    "closes": written_day(until.group(1)) if until else None})
    return out


def notice(page):
    """The fields of a notice's own page; None when it is not one."""
    if "filtribandi-dettaglio" not in page:
        return None
    ente = re.search(r'filtribandi-dett-ente-nome">(.*?)</strong>', page, re.S)
    since = re.search(r"Aperto dal (\d\d)/(\d\d)/(20\d\d)", page)
    links = {text(label): htmlmod.unescape(href) for href, label in re.findall(
        r'<a class="filtribandi-dett-link" href="([^"]+)"[^>]*>(.*?)<span', page, re.S)}
    official = links.get("Pagina ufficiale")
    inpa = INPA.fullmatch(official) if official else None
    return {"employer": text(ente.group(1)) or None if ente else None,
            "opens": "-".join(reversed(since.groups())) if since else None,
            "official_url": official, "aggregated_from": urllib.parse.urlsplit(official).netloc.lower() or None if official else None,
            "same_as": f"inpa:{inpa.group(1)}" if inpa else None}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    o = Open(today or today_utc(), max_age=a.max_age)
    code, page = get(LIST)
    got = cards(page) if code == 200 else []
    if not got:
        die(f"{LIST}: HTTP {code}, no competition card read — the markup changed, or the page did not answer; "
            "a misreading, not an empty board.", EXIT_REFUSED if code in REFUSALS else EXIT_PARTIAL)
    malformed = page.count('<a class="filtribandi-card') - len(got)
    seen, repeats, unread, emitted, limited, later = set(), 0, [], 0, 0, 0
    empty, froms = collections.Counter(), collections.Counter()
    refused = None
    for c in got:
        if c["id"] in seen:
            repeats += 1
            continue
        seen.add(c["id"])
        if day(c["closes"]) and day(c["closes"]) < o.today:
            o.keep(c["closes"])     # settled without opening it
            continue
        if a.limit and emitted >= a.limit:
            limited += 1
            continue
        if refused:
            unread.append(c["id"])
            continue
        code, body = get(c["url"])
        if code in REFUSALS:
            refused = code
            unread.append(c["id"])
            continue
        more = notice(body) if code == 200 else None
        if more is None:
            unread.append(c["id"])
            note(f"{c['url']}: HTTP {code}, no notice read on it — emitted from its card, without employer or official link.")
            more = {}
        if not o.keep(c["closes"]):
            continue
        title, took = scrub(c["title"])
        rec = {**c, **more, "source": "concorsando", "country": "IT", "ledger_id": f"concorsando:{c['id']}", "title": title,
               "withheld_fields": took or None}
        if withheld_a_contact(took):
            rec["contacts_withheld"] = True
        for k in ("employer", "regions", "posts", "opens", "official_url"):
            empty[k] += rec.get(k) is None
        froms[rec.get("aggregated_from")] += 1
        later += bool(day(rec.get("opens")) and day(rec["opens"]) > o.today)
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    linked = froms["www.inpa.gov.it"] + froms["inpa.gov.it"]
    note(f"{len(got)} card(s) on the page, {repeats} repeat(s) counted once; **{emitted} emitted**. No total is stated, and the page "
         "says it is A SELECTION, by importance and number of posts: never the country's count.")
    note(o.said())
    note(f"{later} not open for applications yet (`opens` is in the future). Without employer {empty['employer']}, region {empty['regions']}, "
         f"posts {empty['posts']}, opening day {empty['opens']}, official link {empty['official_url']}.")
    note("A SECONDARY SOURCE, never to be summed with the adapter `inpa`: official pages on "
         + (", ".join(f"{h or 'none'} {n}" for h, n in froms.most_common(6)) or "none")
         + (f", {len(froms) - 6} other host(s)" if len(froms) > 6 else "")
         + f". {linked} link inPA (`same_as: inpa:<id>` where the link is one notice); the others may be there too, this does not say.")
    if refused:
        note(f"STOPPED: the host refused (HTTP {refused}). {len(unread)} notice(s) not read, none of them asked again nor emitted.")
    if limited:
        note(f"STOPPED by --limit {a.limit}: {limited} notice(s) not opened.")
    if malformed:
        note(f"{malformed} card(s) not readable (no title or no notice address): the count is a floor.")
    if unread or malformed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Concorsando (Italy): a selection of public competitions still open; overlaps inPA.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the page and open each notice")
    s_.add_argument("--limit", type=int, help="emit at most N rows")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
