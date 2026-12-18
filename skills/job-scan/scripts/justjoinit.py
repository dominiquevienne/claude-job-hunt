#!/usr/bin/env python3
"""Just Join IT (`justjoin.it`, Poland): the list of every location and its `?page=N`, read from
the offers the served page itself carries.

  justjoinit.py list [--pages N] [--limit N] [--max-age 60]

THE RULES (#2044): one `*` group, read 2026-12-10. It disallows `/api/`, `/profile`, `/pdf/` and
others; `/job-offers/all-locations` and its `?page=N` are allowed. No `Crawl-delay`: 2 s between
requests is our own pace. Every URL is guarded with `agents=("claude-user",)`.

THE ROUTE — AND ITS CEILING

`/job-offers/all-locations?page=N`, 50 offers a page. The pager links page 200 and nothing after
it, and **page 201 answers HTTP 404** (measured 2026-12-10): the list serves at most 10 000 offers
while its heading states more than 20 000. So a full walk is NOT the whole board, and the run line
says so with both numbers. The two do not count the same thing for certain: on 2026-12-10 the 9 978
offers read named 18 042 city URLs, and the site's own sitemap of active offers held 11 164. The walk follows the highest page the pages link.

WHAT IS READ

The HTML is server-rendered Next.js and carries, in its own `self.__next_f.push(…)` scripts, the
list of offers the cards are drawn from. That list is read, and checked against the links of the
cards on the same page (`<a class="offer-card" href=…>`): an offer linked and not read is counted
and makes the run partial. **No request goes to the site's data address, and no advert page is
opened.**

THE RECORD

One record per offer the list links, under its own URL. Where the site gives one offer several
cities («Kraków, +2 Locations»), `locations` holds each city with the URL the site gives it; those
other URLs are not records of their own unless the list links them too. Where the employer filed
one offer per city (EPAM), the list links each and each is a record: no guess joins them.

`posted` is `lastPublishedAt`. **`publishedAt` is not a posting date**: it is the slot the list is
sorted by, it moves when an offer is bumped, and it was seen hours in the FUTURE. `closes` is
`expiredAt`. **The card shows a shorter figure**: «20d left» on an offer whose `expiredAt` is 80 days
away. On 2026-12-10, 7 731 of the 7 871 cards showing «Nd left» showed the days to `expiredAt` less
0, 30 or 60, so `closes` is the end the offer's data states, not the countdown on the card.
`salary` keeps the currency the employer wrote (`currencySource: original`), never the site's
conversions.

`country`: the list carries no country field. It is `PL` when the place is «Polska» / «Poland», or
when every city it names is in the table of Polish names below AND its coordinates fall in Poland.
Any other offer (Lisbon, London, Pune, a small Polish town) has None, counted in the run line.

Never emitted: the consent and information clauses (the employer's free text), the street, the
logo, the coordinates.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import _refusal
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body, decompress_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "justjoin.it"
BASE = f"https://{HOST}"
LIST = "/job-offers/all-locations"
OFFER = "/job-offer/"
MAX_AGE = 60

PUSH = re.compile(r'self\.__next_f\.push\((\[1,".*?"\])\)</script>', re.S)
OFFERS = re.compile(r'"offers":(?=\[)')
CARD = re.compile(r'<a class="offer-card"[^>]*\shref="(?:https://justjoin\.it)?/job-offer/([^"?#]+)"')
PAGER = re.compile(r'href="(?:https://justjoin\.it)?/job-offers/all-locations\?page=(\d+)"')
STATED = re.compile(r'<title>[^<]*?(\d[\d\s.,]*)\s+job offers', re.I)

# City names as the list wrote them on 2026-12-10, casefolded, for `country` only. The box alone would
# not do: Praha and Brno fall inside it. The table alone would not either: «Szczecin» was served with
# Berlin's coordinates.
PL_CITIES = frozenset("""warszawa|warsaw|kraków|krakow|cracow|wrocław|wroclaw|poznań|poznan|gdańsk|gdansk|gdynia|sopot|trójmiasto
|łódź|lodz|katowice|lublin|białystok|bydgoszcz|szczecin|toruń|rzeszów|gliwice|zielona góra|opole|kielce|olsztyn|częstochowa
|bielsko-biała|radom|rybnik|jelenia góra|płock|polkowice|bielany wrocławskie|pabianice|suwałki|piła|zabierzów|koszalin
|konstancin-jeziorna|słupsk|gorzów wielkopolski|chorzów|złotów|szczecinek|międzyrzec podlaski|polanica-zdrój|mielec
|bolesławiec|bytów|brzeg dolny|radzymin|wałbrzych|skawina|jawor|zambrów|rumia|dzierżoniów|kąty wrocławskie|ostrołęka
|kalisz""".replace("\n", "").split("|"))
PL_NAMES = ("polska", "poland")      # the place IS the country: «Polska», «Poland (Remote)», «Poland Remote»
PL_BOX = (49.0, 54.9, 14.1, 24.2)   # south, north, west, east

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "offer_id", "url", "title", "employer", "place", "locations",
        "workplace", "level", "working_time", "contract_types", "salary", "skills", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[justjoinit] {msg}", file=sys.stderr)


# #2273, Q68: the Just Join IT Regulamin forbid automated access: off by default (shared/setup.md 5j).
REFUSED = {"board": "justjoinit",
           "host": "justjoin.it",
           "by": "terms",
           "clause": "§ 11.3",
           "says": "In particular, no one may automatically extract any data from the Website without our express written consent.",
           'note': "the same paragraph calls any use of the site's content without express written consent a breach of copyright and of the database right, with civil and criminal liability; the Polish text says the same («Zakazane jest w szczególności automatyczne pobieranie przez kogokolwiek bez wyraźnej pisemnej zgody Usługodawcy danych zawartych w Serwisie»); no sum is set and no clause speaks of artificial intelligence; Regulamin of 2026-11-04, downloaded by the owner on 2026-12-18",
           "at": "https://justjoin.it/terms-and-privacy-policies",
           "read": "2026-12-18"}


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED)     # #2273/Q68: before the rules file is asked for
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """`(code, text)`; code 0 when the transport itself failed, so a long walk names the page and goes on."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en",
                                                         "Accept-Encoding": "gzip"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, EOFError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(v):
    """A string of the page's own data, or None. A value starting with one `$` is a reference to
    another part of the stream («$undefined», «$5f»), not text; a real leading `$` is written `$$`."""
    if not isinstance(v, str):
        return None
    if v.startswith("$$"):
        v = v[1:]
    elif v.startswith("$"):
        return None
    return re.sub(r"\s+", " ", v).strip() or None


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})T", v) if isinstance(v, str) else None
    try:
        return datetime.date.fromisoformat(m.group(1)) if m else None
    except ValueError:
        return None


def items(v):
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def texts(v):
    return [t for t in (text(x) for x in v) if t] if isinstance(v, list) else []


def offers(page):
    """The offers of the page's own stream, each once, in order."""
    parts = []
    for raw in PUSH.findall(page):
        try:
            parts.append(json.loads(raw)[1])
        except ValueError:
            continue
    stream, out, seen = "".join(parts), [], set()
    for m in OFFERS.finditer(stream):
        try:
            got = json.JSONDecoder().raw_decode(stream, m.end())[0]
        except ValueError:
            continue
        for o in items(got):
            slug = text(o.get("slug"))
            if slug and slug not in seen:
                seen.add(slug)
                out.append(o)
    return out


def country(o):
    """`PL` or None. «Warszawa (Mazowieckie)» and «Płock/Warszawa» read; every city named must be Polish."""
    place = re.sub(r"\([^)]*\)", " ", text(o.get("city")) or "").casefold()
    if re.sub(r"\s+remote\s*$", "", place).strip() in PL_NAMES:
        return "PL"
    names = [x.strip() for x in re.split(r"[/,]", place) if x.strip()]
    lat, lon = o.get("latitude"), o.get("longitude")
    if not names or not PL_CITIES.issuperset(names) or not all(isinstance(x, (int, float)) for x in (lat, lon)):
        return None
    s, n, w, e = PL_BOX
    return "PL" if s <= lat <= n and w <= lon <= e else None


def salary(o):
    return [{"from": e.get("from"), "to": e.get("to"), "currency": text(e.get("currency")), "unit": text(e.get("unit")),
             "gross": e.get("gross"), "contract": text(e.get("type"))}
            for e in items(o.get("employmentTypes"))
            if e.get("currencySource") == "original" and (e.get("from") is not None or e.get("to") is not None)]


def record(o):
    slug = text(o["slug"])
    posted, closes = day(o.get("lastPublishedAt")), day(o.get("expiredAt"))
    places = [{"city": text(x.get("city")), "url": BASE + OFFER + text(x.get("slug"))}
              for x in items(o.get("multilocation")) if text(x.get("slug"))]
    types = [text(e.get("type")) for e in items(o.get("employmentTypes"))]
    return {"source": "justjoinit", "country": country(o), "ledger_id": f"justjoinit:{slug}", "id": slug,
            "offer_id": text(o.get("guid")), "url": BASE + OFFER + slug, "title": text(o.get("title")),
            "employer": text(o.get("companyName")), "place": text(o.get("city")), "locations": places or None,
            "workplace": text(o.get("workplaceType")), "level": text(o.get("experienceLevel")),
            "working_time": text(o.get("workingTime")), "contract_types": list(dict.fromkeys(t for t in types if t)) or None,
            "salary": salary(o) or None, "skills": texts(o.get("requiredSkills")) or None,
            "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None}


def stated_total(page):
    m = STATED.search(htmlmod.unescape(page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    cut = today - datetime.timedelta(days=a.max_age)
    seen, unread, stated, stop = set(), [], None, None
    n_read = emitted = closed = old = undated = repeats = unplaced = several = lost = standing = urls = 0
    last, n = 1, 1
    while n <= last:
        if a.pages and n > a.pages:
            stop = f"stopped by --pages {a.pages}, the pager links {last}"
            break
        url = BASE + LIST + ("" if n == 1 else f"?page={n}")
        code, page = get(url)
        got = offers(page) if code == 200 else []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no offer read — " + ("the markup changed; a misreading, not an empty board."
                    if code == 200 else "nothing was read."), EXIT_PARTIAL if code == 200 else EXIT_BROKEN)
            unread.append(n)
            note(f"{url}: HTTP {code}, no offer — not read, named here")
            if code in (401, 403, 429, 503):
                stop = f"stopped at page {n}: the host answered HTTP {code}, the rest was not asked"
                break
            n += 1
            continue
        n_read += 1
        if stated is None:
            stated = stated_total(page)
        last = max([last] + [int(x) for x in PAGER.findall(page)])
        recs = [record(o) for o in got]
        linked = {htmlmod.unescape(x) for x in CARD.findall(page)}
        bad = [r["id"] for r in recs if not r["title"]]
        miss = sorted(linked - {r["id"] for r in recs}) + bad
        if not linked:
            miss.append("no card link at all")
        if miss:
            lost += len(miss)
            note(f"{url}: {len(miss)} offer(s) linked and not read, or without a title: {', '.join(miss[:3])}")
        for rec in recs:
            if rec["id"] in seen:
                repeats += 1
                continue
            if not rec["title"]:
                continue
            seen.add(rec["id"])
            urls += max(1, len(rec["locations"] or ()))
            if rec["closes"] and rec["closes"] < today.isoformat():
                closed += 1
                continue
            if not rec["closes"] and rec["posted"] and rec["posted"] < cut.isoformat():
                old += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            standing += bool(rec["posted"]) and rec["posted"] < cut.isoformat()
            undated += not rec["posted"]
            unplaced += rec["country"] is None
            several += len(rec["locations"] or ()) > 1
            if a.limit and emitted >= a.limit:
                break
        if a.limit and emitted >= a.limit:
            stop = f"stopped by --limit {a.limit} on page {n}"
            break
        n += 1
    if stated is None:
        total = "no total is stated"
    else:
        total = f"the site states {stated}"
        if len(seen) < stated:
            total += f", {stated - len(seen)} more than the distinct offers read"
            if not stop and not unread:
                total += f": the pager ends at page {last}, so the list serves no more than that"
    note(f"**{emitted} emitted** from {len(seen)} distinct offer(s), naming {urls} city URL(s), on {n_read} page(s) read, pager linked up to {last}; {total}. "
         f"Set aside: {closed} closed by their own date, {old} without a deadline and posted before {cut.isoformat()} "
         f"({a.max_age} days). {repeats} repeat(s) met again, {standing} emitted posted before that date but with a deadline still open, {undated} emitted undated, {unplaced} emitted without an "
         f"established country, {several} emitted with several cities. Unread: {len(unread)} page(s)"
         + (f" ({', '.join(map(str, unread[:20]))})" if unread else "") + f", {lost} offer(s)." + (f" {stop}." if stop else ""))
    if unread or lost:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Just Join IT (Poland): the list of all locations and its ?page=N.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /job-offers/all-locations and its ?page=N")
    s_.add_argument("--pages", type=int, help="read at most N pages (printed as a stop)")
    s_.add_argument("--limit", type=int, help="emit at most N offers (printed as a stop)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"days since posting, for an offer without a deadline (default {MAX_AGE})")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
