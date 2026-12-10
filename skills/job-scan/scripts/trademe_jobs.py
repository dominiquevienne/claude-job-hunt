#!/usr/bin/env python3
"""Trade Me Jobs (`www.trademe.co.nz`, New Zealand): every category its own menu lists, page by page,
each card read from the page's embedded state.

  trademe_jobs.py list [--max-pages N | --full] [--limit N]

THE RULES, AND THE NAME EACH REQUEST CARRIES (#1962, #1965)

`/robots.txt` (345 295 B on 2026-12-10) does not name `Claude-User`, so the `*` group governs it: that
group opens each category's first page (`Allow: /a/jobs/accounting$`) and refuses the pager
(`Disallow: /a/*page=`). It names `ClaudeBot`, whose group opens all of `/a/` except my-trade-me, Buy,
Sell, login and the finance forms, and sets no `Crawl-delay`.

The owner decided on 2026-12-10 (Q41): the more permissive of our two names applies, **and the request is
sent under that name**. So `gate` asks for `Claude-User` first, then for `ClaudeBot`, and returns the
name whose rules opened the URL; `fetch` sends that one, and a redirect is judged for it too. In practice
the first pages go out as `Claude-User` and the pager as `ClaudeBot`. A URL that neither may read is not
sent.

THE WALK: `/a/jobs` holds a menu whose first tab lists the 26 categories (the others cut the same adverts
by work type and by region). Each category's page 1 is read, then the `?page=N` its pages write; no number
is composed. All first pages come first, then all second pages, so a bounded run spreads over the
categories. 2 s between requests.

THE RECORD, FROM THE PAGE'S OWN STATE

Each list page embeds its results as JSON (`<script id="frend-state">`,
`NGRX_STATE.listing.cachedSearchResults.entities`): `listingId`, `title`, `company`,
`region`, `district`, `jobType`, `priceDisplay`, `startDate`, `endDate`,
`canonicalPath`. **Only `KEEP` leaves** (#75). The state also carries the advertiser's
application contact (`jobApplicationDetails`) and the advert's body; neither is emitted.
An advert whose `endDate` has passed is not emitted. No advert page is opened.

THE COUNT: `/a/jobs` states «We have 7,406 jobs across New Zealand» (2026-12-10). The categories' own totals
add up to 7 801, and the whole walk read 7 794 distinct adverts in 371 pages: more than the headline, and not
because an advert sits in two categories (3 repeats in 7 797 cards). What the headline leaves out is not
established, so the run line prints both. The default reads a declared sample of 40 pages, `--full` all.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import BOT_TOKEN, TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.trademe.co.nz"
BASE = f"https://{HOST}"
ROOT = f"{BASE}/a/jobs"
MENU = re.compile(r'<ul [^>]*class="browse-menu-dropdown-tabs__body[^"]*"[^>]*>(.*?)</ul>', re.S)
LIST_LINK = re.compile(r'href="(/a/jobs/[a-z0-9-]+)"')
STATE = re.compile(r'<script id="frend-state" type="application/json">(.*?)</script>', re.S)
STATED = re.compile(r"We have ([\d,]+) jobs across")
TOTAL = re.compile(r'"totalCount":(\d+)')
SHAPE = re.compile(r"/a/jobs(?:/[a-z0-9-]+(?:\?page=\d+)?)?")

SAMPLE_PAGES, DOWN_AFTER = 40, 3

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "region", "district",
        "work_type", "salary_as_shown", "posted", "closes")
WORK_TYPE = {"FT": "full-time", "PT": "part-time", "CT": "contract-temp", "CS": "casual"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[trademe_jobs] {msg}", file=sys.stderr)


def gate(url):
    """The name this URL may be read under, `Claude-User` first; refused, unknown or foreign URLs end the run."""
    parts = urllib.parse.urlsplit(url)
    answers = []
    for token in (TOKEN, BOT_TOKEN):
        a = robots_allowed(parts.netloc, full_path(parts), agents=(token.lower(),))
        if a["allowed"] is None:
            die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
        if a["allowed"]:
            if parts.netloc != HOST or not SHAPE.fullmatch(full_path(parts)):
                die(f"{url}: not `/a/jobs`, a category or a page of one — never sent by this adapter.", EXIT_REFUSED)
            return token
        answers.append(a)
    die(f"{url}: closed to both our names. {answers[0]['reason']}", EXIT_REFUSED)


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    token = gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(token), "Accept-Language": "en-NZ,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60, allow=lambda h, p: robots_allowed(h, p, agents=(token.lower(),))) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def categories(page):
    """The lists of the menu's first tab, in the page's order. [] when the menu is not there."""
    m = MENU.search(page)
    return list(dict.fromkeys(LIST_LINK.findall(m.group(1)))) if m else []


def pages_named(page, path):
    return {int(n) for n in re.findall(r'href="' + re.escape(path) + r'\?page=(\d+)"', page)}


def day(v):
    m = re.match(r"(?:__date__:)?(\d{4}-\d{2}-\d{2})", v) if isinstance(v, str) else None
    return m.group(1) if m else None


def entities(page):
    """The listings the page's embedded state carries, as dicts."""
    m = STATE.search(page)
    if not m:
        return None
    try:
        state = json.loads(m.group(1))
    except ValueError:
        return None
    out = []
    def walk(o):
        if isinstance(o, dict):
            ents = o.get("cachedSearchResults", {}).get("entities") if isinstance(o.get("cachedSearchResults"), dict) else None
            if isinstance(ents, dict):
                for e in ents.values():
                    item = e.get("item") if isinstance(e, dict) else None
                    if isinstance(item, dict) and item.get("listingId"):
                        out.append(item)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(state)
    return out


def record(item):
    lid = str(item["listingId"])
    path = item.get("canonicalPath") or ""
    return {"source": "trademe_jobs", "country": "NZ", "ledger_id": f"trademe_jobs:{lid}", "id": lid,
            "url": f"{BASE}/a{path}" if path.startswith("/jobs/") else None,
            "title": (item.get("title") or "").strip() or None,
            "employer": (item.get("company") or "").strip() or None,
            "region": item.get("region") or None, "district": item.get("district") or None,
            "work_type": WORK_TYPE.get(item.get("jobType"), item.get("jobType")),
            "salary_as_shown": (item.get("priceDisplay") or "").strip() or None,
            "posted": day(item.get("startDate")), "closes": day(item.get("endDate"))}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.date.today()).isoformat()
    code, page = get(ROOT)
    lists = categories(page) if code == 200 else []
    if not lists:
        die(f"{ROOT}: {'no answer' if code is None else f'HTTP {code}'}, no category in its menu — the markup changed; "
            f"a misreading, not an empty board.")
    m = STATED.search(page)
    stated = int(m.group(1).replace(",", "")) if m else None
    most = None if a.full else (a.max_pages or SAMPLE_PAGES)
    todo = {(1, k) for k in range(len(lists))}
    done, totals, seen = set(), {}, set()
    emitted, cards, closed, unread, down, pages, stop = 0, 0, 0, [], 0, 0, False
    while todo and not stop and (most is None or pages < most):
        n, k = key = min(todo)
        todo.discard(key)
        done.add(key)
        path = lists[k]
        url = BASE + path + ("" if n == 1 else f"?page={n}")
        code, page = get(url)
        pages += 1
        down = down + 1 if code is None else 0
        items = entities(page) if code == 200 else None
        if items is None:
            unread.append(url)
            note(f"{url}: {'no answer' if code is None else f'HTTP {code}'}, no embedded list — not read, named here")
            if down >= DOWN_AFTER:
                note(f"{down} requests in a row without an answer — the walk ends here")
                break
            continue
        if n == 1:
            t = TOTAL.search(page)
            totals[k] = int(t.group(1)) if t else None
        todo |= {(x, k) for x in pages_named(page, path)} - done
        for item in items:
            rec = record(item)
            cards += 1
            if rec["id"] in seen or not rec["url"]:
                continue
            seen.add(rec["id"])
            if rec["closes"] and rec["closes"] < today:
                closed += 1
                continue
            print(json.dumps({x: rec.get(x) for x in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                stop = True
                break
    known = [t for t in totals.values() if t is not None]
    left = "" if not todo else (f"; {len(todo)} page(s) the pager wrote were not read"
                                + ("" if a.full else " — a SAMPLE (`--full` reads them all, about 370 pages)"))
    note(f"{pages} page(s) read over {len(totals)} of the {len(lists)} categories of the menu, {len(unread)} unread; {cards} card(s), "
         f"the categories read state {sum(known):,} between them; **{emitted} emitted**, {closed} past "
         f"their endDate — **{len(seen):,} distinct advert(s) read of "
         + (f"{stated:,} stated by the site" if stated else "a total the site did not state") + f"**{left}. No advert page is opened.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Trade Me Jobs: each category of the menu and the pages it writes; cards from the page's own state, never an advert page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the categories from /a/jobs and emit their open cards")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, help=f"sample size in list pages (default {SAMPLE_PAGES})")
    s_.add_argument("--full", action="store_true", help="read every page of every category (about 370)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
