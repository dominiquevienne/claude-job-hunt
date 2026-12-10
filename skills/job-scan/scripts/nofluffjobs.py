#!/usr/bin/env python3
"""No Fluff Jobs (`nofluffjobs.com`, Poland): A DECLARED SAMPLE — the adverts served on `/pl` and
on each category page `/pl/<category>` that `/pl` itself links, each page read once.

  nofluffjobs.py list [--limit N] [--max-age DAYS]

THE RULES (#2048): `*` is `Allow: /` with `Disallow: /api/`, `/posting/`, `/pl/posting/` (and the
other languages), `/pdf/`, `*/job/job/*` and `/signal`; Claude-User falls under `*`. Every URL is
guarded with `agents=("claude-user",)`. **The list beyond its first page is under
`Disallow: /api/`**: the site's pager is a call to `/api/search/posting`, which no route of ours
makes, a browser tab included. After asking the rules, `gate()` refuses every shape but `/pl` and
`/pl/<category>`: no `/api/`, no `/pl/posting/`, no advert page, no query.

THE ROUTE

`/pl` and the category pages are server-rendered Angular. Each carries its list in the state the
page embeds (`<script id="serverApp-state" type="application/json">`): up to 20 `postings`, with
`totalCount`. `/pl` adds 8 «offers of the day» in a second list. The HTML links the same adverts;
a page whose links and state disagree is named and the run ends partial. The adverts shown are the
site's selection, not a random one: **this sample says nothing of the adverts it does not show.**

WHAT THE STATED TOTAL COUNTS. `totalCount` counts an advert once per place it names, the remote
label and each province included, while the page shows it once; the state's `divs` counts it once.
Established 2026-12-10 on the 7 category pages that fit on one page: `totalCount` equalled the sum
of the places, and `divs` the number of adverts, on all 7. The run line gives both.

THE RECORD — FROM THE STATE: reference, title, employer, places, remote, category, seniority,
salary when the site shows one, contract type, first posting and renewal dates. `salary_*` are None
where the advert shows no amount; 0 is the site's «bezpłatny staż» (unpaid internship). The site gives no deadline: an advert first posted more than
`--max-age` days ago (60) is counted, never emitted, whatever its renewal date. 2 s between requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _iso3 import alpha2
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "nofluffjobs.com"
BASE = f"https://{HOST}"
LIST = BASE + "/pl"
OURS = re.compile(r"/pl(?:/[a-z0-9-]+)?")
STATE = re.compile(r'<script id="serverApp-state" type="application/json">(.*?)</script>', re.S)
ADVERT = re.compile(r'href="/pl/job/([^"/?#]+)"')
CATEGORY = re.compile(r'href="(/pl/[a-z0-9-]+)"')
# What `/pl` links that is not a list of adverts. Anything new is read, and named if it holds no list.
NOT_LISTS = {"/pl/companies", "/pl/kalkulator-wynagrodzen", "/pl/wizard", "/pl/pricing", "/pl/employers"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "work_mode", "category", "seniority",
        "salary_min", "salary_max", "salary_currency", "salary_unit", "contract", "posted", "renewed")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "nofluffjobs", "host": "nofluffjobs.com", "by": "terms", "clause": "§ 2 (9)",
           "says": "Repeated or systematic downloading or re-publishing on the Internet and other telecommunications or "
                   "computer networks of data provided by the Job Board that constitutes the database, in particular "
                   "individual job advertisements, is prohibited.",
           "note": "the clause names the repeated downloading, not robots",
           "at": "https://nofluffjobs.com/static/No_Fluff_Jobs_Terms_and_Conditions.pdf", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nofluffjobs] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.query or not OURS.fullmatch(parts.path):
        die(f"{url}: not `/pl` nor a category page `/pl/<category>` — this sample reads nothing else (#2048)", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "pl,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def day(ms):
    """The UTC day of a millisecond timestamp, or None."""
    try:
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).date()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def country(places):
    """ISO-2 where every place that names a country names the same one, else None. The state writes
    Poland `POL` and, on some adverts, `pl`."""
    codes = {alpha2((p.get("country") or {}).get("code") or "") for p in places if isinstance(p, dict)} - {"", None}
    return codes.pop() if len(codes) == 1 else None


def place(loc):
    """The cities; else «Remote» for a fully remote advert (whose provinces are the whole country);
    else the provinces."""
    places = [p for p in loc.get("places") or [] if isinstance(p, dict)]
    cities = [p["city"] for p in places if p.get("city") and p["city"] != "Remote"]
    if cities:
        return "; ".join(dict.fromkeys(cities))
    if loc.get("fullyRemote"):
        return "Remote"
    return "; ".join(dict.fromkeys(p["province"] for p in places if p.get("province"))) or None


def record(x):
    loc, pay = x.get("location") or {}, x.get("salary") or {}
    ref = x.get("reference") or x.get("id")  # an «offer of the day» carries its reference as `id`
    first, again = day(x.get("posted")), day(x.get("renewed"))
    shown = pay.get("from") is not None or pay.get("to") is not None
    return {"source": "nofluffjobs", "country": country(loc.get("places") or []), "ledger_id": f"nofluffjobs:{ref}", "id": ref,
            "url": f"{BASE}/pl/job/{x['url']}", "title": re.sub(r"\s+", " ", x.get("title") or "").strip() or None,
            "employer": re.sub(r"\s+", " ", x.get("name") or "").strip() or None, "place": place(loc),
            "work_mode": loc.get("type"), "category": x.get("category"), "seniority": x.get("seniority") or None,
            "salary_min": pay.get("from"), "salary_max": pay.get("to"), "salary_currency": pay.get("currency") if shown else None,
            "salary_unit": pay.get("period") if shown else None, "contract": pay.get("type"),
            "posted": first.isoformat() if first else None, "renewed": again.isoformat() if again else None}


def served(page):
    """`(records, totalCount, divs)` of one page, or None where its state holds no list. The state's keys
    are hashes that change, so a list is known by what it holds: `postings` and `totalCount`, or the
    plain list of the «offers of the day»."""
    m = STATE.search(page or "")
    try:
        state = json.loads(m.group(1)) if m else None
    except ValueError:
        state = None
    if not isinstance(state, dict):
        return None
    adverts, total, shown, found = [], None, None, False
    for v in state.values():
        if isinstance(v, dict) and isinstance(v.get("postings"), list) and "totalCount" in v:
            found, total, shown = True, v["totalCount"], v.get("divs")
            adverts += v["postings"]
        elif isinstance(v, list):
            adverts += v
    adverts = [x for x in adverts if isinstance(x, dict) and x.get("url") and (x.get("reference") or x.get("id"))]
    return ([record(x) for x in adverts], total, shown) if found else None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    code, first = get(LIST)
    head = served(first) if code == 200 else None
    if not head or not head[0]:
        die(f"{LIST}: HTTP {code}, no advert in the state the page embeds — the markup changed; "
            f"a misreading, not an empty board.", EXIT_PARTIAL)
    cats = [c for c in dict.fromkeys(CATEGORY.findall(first)) if c not in NOT_LISTS]
    if not cats:
        note(f"{LIST}: links no category page — the markup changed; the sample is `/pl` alone")
    seen, unread, stopped = set(), [], False
    emitted = repeats = old = undated = nowhere = unpaid = loose = empty = bare = read = 0
    for path in ["/pl"] + cats:
        if a.limit and emitted >= a.limit:
            stopped = True
            break
        if path == "/pl":
            page, got = first, head
        else:
            code, page = get(BASE + path)
            got = served(page) if code == 200 else None
        if got is None:
            unread.append(path)
            note(f"{path}: HTTP {code}, no list in its state — not read, named here")
            continue
        read += 1
        empty += not got[0]
        gap = set(ADVERT.findall(page)) ^ {r["url"].rsplit("/", 1)[1] for r in got[0]}
        if gap:
            loose += len(gap)
            note(f"{path}: {len(gap)} advert(s) in its links or in its state, not in both: {', '.join(sorted(gap)[:5])}")
        for rec in got[0]:
            if rec["id"] in seen:
                repeats += 1
                continue
            if a.limit and emitted >= a.limit:
                stopped = True
                break
            seen.add(rec["id"])
            if rec["posted"] and rec["posted"] < cut.isoformat():
                old += 1
                continue
            undated += rec["posted"] is None
            nowhere += rec["country"] is None
            bare += not (rec["title"] and rec["employer"] and rec["place"])
            unpaid += rec["salary_currency"] is None
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    note(f"**sample {emitted}, the site's selection, of {head[1]}; the rest under `Disallow: /api/`**. "
         f"That total is `/pl`'s `totalCount`, which counts an advert once per place; its `divs` counts {head[2]} adverts. "
         f"{read} page(s) read of {1 + len(cats)} (`/pl` and the {len(cats)} categories it links), once each, first page only; {repeats} repeat(s) of an "
         f"advert already read, {old} first posted more than {a.max_age} days ago (set aside), {undated} undated, "
         f"{nowhere} with no single country established, {unpaid} with no salary shown, {bare} with no title, employer or place, {empty} page(s) with an empty list, "
         f"{len(unread)} page(s) unread{': ' + ', '.join(unread) if unread else ''}, {loose} advert(s) in the links or the state "
         f"but not both{f'; stopped by --limit {a.limit}' if stopped else ''}.")
    if unread or loose or bare or not cats:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="No Fluff Jobs (Poland): a declared sample, the first page of /pl and of each category it links.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read /pl and each category page it links, once each")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-age", type=int, default=60, help="days since the first posting (default 60)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
