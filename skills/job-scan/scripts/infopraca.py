#!/usr/bin/env python3
"""infoPraca (`www.infopraca.pl`, Poland): the list `/praca` and its pager `?pg=N`, each card
joined by advert id to the `JobPosting` block where the page serves one.

  infopraca.py list [--max-age 60] [--pages N] [--limit N]

THE RULES (#2046): one `*` group, which refuses `/admin/*`, `/candidate/*` and `/employer/*` and
nothing else; no `Crawl-delay`. Every URL is guarded with `agents=("claude-user",)`. The apply
link (`/candidate/…`), the sign-in pages and the employer packages are never asked for.

THE ROUTE

`/praca` shows 18 cards a page, most recently UPDATED first, and its pager names the last page.
**The last page it names may not exist**: on 2026-12-10 the pager named 556, and 556 and 557 both
redirected to 555. So the walk reads the pager again on every page, and a page that redirects to
the one just read is the end of the list, not a fault.

**A card can carry several adverts.** «Zobacz więcej lokalizacji» lists the same post in other
places, each with its own id and its own page; that is why 555 pages of 18 hold 15 000 adverts.
Every one of them is emitted, with its own id, URL and place. The employer, title, update day,
working time and pay are the card's, which shows them once.

THE COUNTRY COMES FROM THE PLACE, AND NEVER FROM THE `JobPosting`

The card writes «Warszawa, mazowieckie» or «Niemcy, Hanower, zagranica» («abroad»). A voivodeship
establishes PL; abroad, the country the place names establishes its code. **The site writes
`addressCountry: PL` on adverts whose place is «Niemcy, zagranica»** (read on advert 18343438,
2026-12-10), so that field says nothing and is not used. A place abroad that names no country, or
several, or a country name beside a voivodeship, leaves `country` empty and is counted.

THE DATES

The card states the day of its last update, not of its publication: `updated`. `posted` and
`closes` come from the `JobPosting`, which only page 1 served, for its first 10 adverts. An advert
closed by its own date is not emitted; one with no closing date and no update within `--max-age`
days is not emitted either; both are counted.

NOT CARRIED: the card's description, and the «call» and WhatsApp badges. Never emitted, and
counted: an advert whose own title says it is a tender, a grant, a person looking for work or an
adult offer. 2 s between requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _ldjson

HOST = "www.infopraca.pl"
BASE = f"https://{HOST}"
MAX_AGE = 60

ADVERT = r"/praca/[^\"/?#]+/[^\"/?#]+/(\d+)"
CARD = re.compile(r'<article class="job-card\b[^"]*"(.*?)</article>', re.S)
TITLE = re.compile(r'<a class="job-card__title-link" href="(' + ADVERT + r')">(.*?)</a>', re.S)
EMPLOYER = re.compile(r'<p class="job-card__company">(.*?)</p>', re.S)
META = re.compile(r'<span class="job-card__meta-item">(.*?</svg>)(.*?)</span>', re.S)
OTHER = re.compile(r'<a class="job-card__location-link" href="(' + ADVERT + r')">\s*'
                   r'<span class="job-card__location-name">(.*?)</span>', re.S)
UPDATED = re.compile(r'<time class="job-card__date" datetime="(\d{4}-\d{2}-\d{2})T')
LINK = re.compile(r'href="(?:https://www\.infopraca\.pl)?' + ADVERT + '"')
PAGER = re.compile(r'href="/praca\?pg=(\d+)"')
STATED = re.compile(r'<h2 class="search-page__results-count">\s*([\d\s ]+?)\s*ofert')
# The card labels its facts by icon only; each icon is known by the start of its drawing.
ICONS = (("place", "M12 12.5C13.6569"), ("time", "clip0_clock"), ("salary", "M4.99935 9.16683"))

VOIVODESHIPS = {"dolnośląskie", "kujawsko-pomorskie", "lubelskie", "lubuskie", "łódzkie", "małopolskie", "mazowieckie",
                "opolskie", "podkarpackie", "podlaskie", "pomorskie", "śląskie", "świętokrzyskie", "warmińsko-mazurskie",
                "wielkopolskie", "zachodniopomorskie"}
ABROAD = "zagranica"
COUNTRIES = {"niemcy": "DE", "niemczech": "DE", "holandia": "NL", "niderlandy": "NL", "belgia": "BE", "francja": "FR",
             "szwajcaria": "CH", "austria": "AT", "luksemburg": "LU", "liechtenstein": "LI", "czechy": "CZ",
             "słowacja": "SK", "węgry": "HU", "słowenia": "SI", "chorwacja": "HR", "rumunia": "RO", "bułgaria": "BG",
             "grecja": "GR", "cypr": "CY", "malta": "MT", "włochy": "IT", "hiszpania": "ES", "portugalia": "PT",
             "wielka brytania": "GB", "anglia": "GB", "szkocja": "GB", "irlandia": "IE", "islandia": "IS",
             "norwegia": "NO", "szwecja": "SE", "dania": "DK", "finlandia": "FI", "estonia": "EE", "łotwa": "LV",
             "litwa": "LT", "ukraina": "UA", "turcja": "TR", "usa": "US", "stany zjednoczone": "US", "kanada": "CA",
             "australia": "AU", "izrael": "IL", "katar": "QA", "zjednoczone emiraty arabskie": "AE"}
COUNTRY = re.compile(r"(?<!\w)(" + "|".join(sorted(map(re.escape, COUNTRIES), key=len, reverse=True)) + r")(?!\w)")

# Only a title that says it outright («Specjalista ds. przetargów» is a job, not a tender).
NOT_A_JOB = (("tender", re.compile(r"^\W*(?:przetarg|zapytanie ofertowe|zamówienie publiczne)\b", re.I)),
             ("grant", re.compile(r"^\W*(?:stypendium|stypendia|dotacja|dotacje|grant|granty)\b", re.I)),
             ("looking for work", re.compile(r"^\W*(?:szukam|poszukuję|podejmę)\s+(?:\w+\s+)?prac[yęa]\b", re.I)),
             ("adult", re.compile(r"\b(?:erotyczn\w*|seks\w*|sex\w*|escort|striptiz\w*)\b", re.I)))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "working_time", "salary",
        "updated", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[infopraca] {msg}", file=sys.stderr)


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
    """(code, body, the URL that answered). A transport failure is code 0: one page lost, not the walk."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "pl,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0], r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, "", url
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, "", url


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def country_of(place):
    """The country the shown place establishes, or None. See the docstring: never the JobPosting's."""
    parts = [p.strip() for p in (place or "").lower().split(",")]
    named = {COUNTRIES[m] for m in COUNTRY.findall(", ".join(parts[:-1]) if len(parts) > 1 else "")}
    if parts[-1] in VOIVODESHIPS:
        return None if named else "PL"
    if parts[-1] == ABROAD and len(named) == 1:
        return named.pop()
    return None


def not_a_job(title):
    return next((why for why, rx in NOT_A_JOB if rx.search(title or "")), None)


def postings(page):
    """{advert id: JobPosting}, from the list's own `ItemList`."""
    out = {}
    for p in _ldjson.postings(page):
        m = re.search(ADVERT + r"$", str(p.get("url") or ""))
        if m:
            out[m.group(1)] = p
    return out


def day(value):
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:T|$)", str(value or ""))
    try:
        return datetime.date.fromisoformat(m.group(1)).isoformat() if m else None
    except ValueError:
        return None


def cards(page):
    ld, out = postings(page), []
    for block in CARD.findall(page):
        t = TITLE.search(block)
        if not t:
            continue
        facts = {}
        for icon, value in META.findall(block):
            for name, drawing in ICONS:
                if drawing in icon:
                    facts.setdefault(name, text(value) or None)
        e, u = EMPLOYER.search(block), UPDATED.search(block)
        places = {t.group(2): (t.group(1), facts.get("place"))}
        for path, n, name in OTHER.findall(block):
            places.setdefault(n, (path, text(name) or None))
        for n, (path, place) in places.items():
            p = ld.get(n, {})
            out.append({"source": "infopraca", "country": country_of(place), "ledger_id": f"infopraca:{n}", "id": n,
                        "url": BASE + path, "title": text(t.group(3)) or None,
                        "employer": (text(e.group(1)) if e else "") or None, "place": place,
                        "working_time": facts.get("time"), "salary": facts.get("salary"),
                        "updated": day(u.group(1)) if u else None,
                        "posted": day(p.get("datePosted")), "closes": day(p.get("validThrough"))})
    return out


def unread_ids(page, got):
    """Advert ids the page links and `cards` did not read: a card shape this script does not know."""
    return set(LINK.findall(page)) - {r["id"] for r in got}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    seen, n_cards, pages, unread, lost = set(), 0, 0, [], set()
    emitted = repeats = closed = old = undated = no_country = 0
    apart, empty, first, stated, stop = {}, {}, None, None, None
    n, last, misses = 1, 1, 0
    while n <= last and not stop:
        if a.pages and n > a.pages:
            stop = f"stopped by --pages {a.pages}, the pager names {last}"
            break
        url = BASE + "/praca" + (f"?pg={n}" if n > 1 else "")
        code, page, served = get(url)
        if code == 200 and n > 1:
            m = re.search(r"[?&]pg=(\d+)", served)
            at = int(m.group(1)) if m else 1
            if at == n - 1:
                note(f"page {n} redirects to page {at}, already read: the end of the list")
                break
            if at != n:
                unread.append(n)
                note(f"page {n} redirects to page {at}: not the end of the walk; stopped, the rest is unread")
                break
        got = cards(page) if code == 200 else []
        s = STATED.search(page) if code == 200 else None
        if not got or not any(r["place"] for r in got):
            why = f"HTTP {code}, " + ("no card read" if not got else "no card shows a place")
            if n == 1:
                if code in (401, 403, 429):
                    die(f"{url}: HTTP {code}: the host refuses.", EXIT_REFUSED)
                die(f"{url}: {why}: the page is not the one this script reads; a misreading, not an empty board.",
                    EXIT_PARTIAL if code == 200 else EXIT_BROKEN)
            unread.append(n)
            misses += 1
            note(f"page {n}: {why}; not read")
            if code in (401, 403, 429) or misses == 3:
                stop = f"stopped at page {n} of {last}: " + ("the host refuses" if misses < 3 else "3 pages in a row unread")
            n += 1
            continue
        misses = 0
        pages += 1
        n_cards += len(CARD.findall(page))
        if s:
            stated = int(re.sub(r"\D", "", s.group(1)))
            first = stated if first is None else first
        missed = unread_ids(page, got)
        named = [int(x) for x in PAGER.findall(page)]
        if named:
            last = max(named)
        elif n == 1 and (stated is None or stated > len(got) + len(missed)):
            unread.append("the pager")
            note("page 1 names no other page though more adverts are stated: the pager changed")
        if missed:
            lost |= missed
            note(f"page {n}: {len(missed)} advert(s) linked in a shape this script does not read")
        for rec in got:
            if rec["id"] in seen:
                repeats += 1
                continue
            if a.limit and emitted >= a.limit:
                stop = f"stopped by --limit {a.limit} on page {n}, the pager names {last}"
                break
            seen.add(rec["id"])
            why = not_a_job(rec["title"])
            if why:
                apart[why] = apart.get(why, 0) + 1
                continue
            if rec["closes"]:
                if rec["closes"] < today.isoformat():
                    closed += 1
                    continue
            elif not (rec["updated"] or rec["posted"]):
                undated += 1
            elif (rec["updated"] or rec["posted"]) < cut:
                old += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            no_country += rec["country"] is None
            for k in ("title", "employer", "place"):
                if not rec[k]:
                    empty[k] = empty.get(k, 0) + 1
        n += 1
    lost -= seen
    aside = [f"{closed} closed by their own date", f"{old} with no closing date and not updated since {cut}"]
    aside += [f"{c} by title ({w})" for w, c in sorted(apart.items())]
    total = "no total is stated" if stated is None else (
        f"the site states {stated}" if first == stated else f"the site states {stated} (it stated {first} on page 1)")
    line = (f"**{emitted} emitted** over {pages} page(s), {n_cards} card(s) and {len(seen)} distinct advert(s); {total}; "
            f"set aside: {', '.join(aside)}; {repeats} repeat(s) of an id already read; emitted undated: {undated}; "
            f"emitted with no country established: {no_country}; emitted without "
            + ", ".join(f"{k}: {empty.get(k, 0)}" for k in ("title", "employer", "place"))
            + f"; unread: {len(unread)} page(s){' ' + str(unread[:20]) if unread else ''}, {len(lost)} advert(s)")
    if stop:
        line += f"; {stop}"
    elif stated is not None and len(seen) + len(lost) < stated:
        line += (f"; {stated - len(seen)} stated advert(s) never shown to this walk: the list is ordered by update and moves "
                 "while it is read, and an advert updated after the walk began goes to a page already read")
    note(line + ".")
    if unread or lost or (stop and "--" not in stop):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="infoPraca (Poland): the list /praca and its pager, every advert of every card.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /praca?pg=1..N")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"days since the last update, for an advert with no closing date (default {MAX_AGE})")
    s_.add_argument("--pages", type=int, help="stop after this many pages; the run line says so")
    s_.add_argument("--limit", type=int, help="stop after this many adverts; the run line says so")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
