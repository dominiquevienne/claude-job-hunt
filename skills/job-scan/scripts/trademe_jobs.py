#!/usr/bin/env python3
"""Trade Me Jobs (`www.trademe.co.nz`, New Zealand): the category lists the rules leave
open to everyone, first pages only, each card read from the page's own embedded state.

  trademe_jobs.py list [--max-pages N | --full] [--limit N]

WHAT THE RULES LEAVE, AND WHAT THIS ADAPTER THEREFORE NEVER ASKS (#1962)

`Claude-User` is not named in `/robots.txt` (345 543 B on 2026-12-09), so the `*` group
governs (decision of #1842; we never present ourselves as ClaudeBot because its group
allows more). That group:
- **opens 611 list pages EXACTLY** (`Allow: /a/jobs/…$`): `/a/jobs`, each category,
  sub-category, region, district and work-type list;
- **refuses the pager** (`Disallow: /a/*page=`) and every query string `/a/*?*)`-style;
- refuses the adverts under the measure `_robots` used until #1975, and permits them under
  RFC 9309's. **The adverts are not fetched either way** (pilot, 2026-12-09): the card on
  the list carries what the record needs, and a new route needs its own measurement.

So the walk starts at `/a/jobs`, follows the LIST links the pages themselves write (never a
path composed from the rules), keeps those an EXACT `Allow: …$` rule of the `*` group decides
(`allowed(..., agents=("claude-user",))`, not the default, which picks the `claudebot`
group on this host — #1965/Q41), and never sends a URL with a query string: **`page=` and
`?` are refused in the code, whatever any guard answers**, and a test asserts it.

THE RECORD, FROM THE PAGE'S OWN STATE

Each list page embeds its results as JSON (`<script id="frend-state">`,
`NGRX_STATE.listing.cachedSearchResults.entities`): `listingId`, `title`, `company`,
`region`, `district`, `jobType`, `priceDisplay`, `startDate`, `endDate`,
`canonicalPath`. **Only `KEEP` leaves** (#75). The state also carries the advertiser's
application contact (`jobApplicationDetails`) and the advert's body; neither is emitted.
An advert whose `endDate` has passed is not emitted.

THE COUNT

`/a/jobs` states «We have 7,293 jobs across New Zealand» (2026-12-09). Each list shows its
first page only (about 22 cards), but the lists overlap by region, district and work type: the
whole walk of 2026-12-09 read 7,062 distinct adverts, in six hours, before a reset connection
ended it. **So the default reads a declared sample of 40 list pages** (the categories come
first), and `--full` walks every permitted list. 2 s between requests; no `Crawl-delay`.

**Some links the pages write answer 404**: 758 on that walk, every one of them a list that puts a
work type before a region and a district (`…/full-time/auckland/auckland-city`). They are counted
apart as dead links, not as unread lists. A network error is an unread list, named, and the walk
goes on; three in a row end it.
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
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.trademe.co.nz"
BASE = f"https://{HOST}"
ROOT = f"{BASE}/a/jobs"
AGENTS = ("claude-user",)              # the `*` group, which governs us here (#1962, #1965)
LIST_LINK = re.compile(r'href="(/a/jobs(?:/[a-z0-9-]+)*)"')
STATE = re.compile(r'<script id="frend-state" type="application/json">(.*?)</script>', re.S)
STATED = re.compile(r"We have ([\d,]+) jobs across")

SAMPLE_PAGES, DOWN_AFTER = 40, 3

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "region", "district",
        "work_type", "salary_as_shown", "posted", "closes")
WORK_TYPE = {"FT": "full-time", "PT": "part-time", "CT": "contract-temp", "CS": "casual"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "trademe-jobs", "host": "www.trademe.co.nz", "by": "terms", "clause": "§ 3.3",
           "says": "No scraping: You may not use a robot, spider, scraper or other unauthorised automated means to access "
                   "the Site or information featured on it for any purpose.",
           "at": "https://help.trademe.co.nz/hc/en-us/articles/360007001532-Trade-Me-site-terms-and-conditions", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[trademe_jobs] {msg}", file=sys.stderr)


def never_paged(url):
    """`page=` and any query string are refused here, whatever a guard answers (#1962)."""
    parts = urllib.parse.urlsplit(url)
    return not parts.query and "page=" not in url and "?" not in url


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not never_paged(url):
        die(f"{url}: a query string or `page=` — never sent by this adapter (#1962).", EXIT_REFUSED)
    return a


def permitted(url):
    """True only when the `*` group opens `url` by an EXACT list rule (`Allow: …$`).

    `Allow: /` also permits pages that are not lists (`/a/jobs/profile/start`, the salary
    guide); the 611 `$` rules under `/a/jobs` are the list pages the operator declared, so
    the walk follows a link the page writes only when one of them is what decides."""
    if not never_paged(url):
        return False
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    return a.get("allowed") is True and str(a.get("rule") or "").endswith("$")


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en-NZ,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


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


def cmd_list(a, get=None, today=None, allow=None):
    get = get or fetch
    allow = allow or permitted
    today = (today or datetime.date.today()).isoformat()
    queue, seen_pages, refused = [ROOT], {ROOT}, set()
    seen, emitted, closed, unread, stated, pages = set(), 0, 0, [], None, 0
    dead, down, most = 0, 0, None if a.full else (a.max_pages or SAMPLE_PAGES)
    while queue:
        if most and pages >= most:
            break
        url = queue.pop(0)
        code, page = get(url)
        pages += 1
        down = down + 1 if code is None else 0
        if code == 404 and url != ROOT:
            dead += 1
            continue
        if code != 200:
            unread.append(url)
            note(f"{url}: {'no answer' if code is None else f'HTTP {code}'} — not read, named here")
            if down >= DOWN_AFTER:
                note(f"{down} requests in a row without an answer — the walk ends here")
                break
            continue
        if url == ROOT:
            m = STATED.search(page)
            stated = int(m.group(1).replace(",", "")) if m else None
        for href in LIST_LINK.findall(page):
            nxt = BASE + href
            if nxt in seen_pages or nxt in refused:
                continue
            if allow(nxt) is True:
                seen_pages.add(nxt)
                queue.append(nxt)
            else:
                refused.add(nxt)
        items = entities(page)
        if items is None and url != ROOT:
            unread.append(url)
            note(f"{url}: no embedded state — the page changed shape; named here")
            continue
        for item in items or ():
            rec = record(item)
            if rec["id"] in seen or not rec["url"]:
                continue
            seen.add(rec["id"])
            if rec["closes"] and rec["closes"] < today:
                closed += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                break
        if a.limit and emitted >= a.limit:
            break
    gap = f"{len(seen):,} distinct advert(s) read of {stated:,} stated by the site" if stated else \
        f"{len(seen):,} distinct advert(s) read; the site's count was not read"
    if queue:
        why = f"{len(queue)} permitted list(s) already seen were not read" + (
            "" if a.full else " — a SAMPLE (`--full` walks them all, about six hours)")
    else:
        why = "every permitted list the pages link was asked; **the gap is the rules'**: `*` refuses the pager (`/a/*page=`)"
    note(f"{pages} list page(s) asked (first pages only), {dead} dead link(s) (404), {len(refused)} link(s) not followed (no exact "
         f"`Allow: …$` list rule of `*` decides them); **{emitted} emitted**, {closed} past their endDate, {len(unread)} unread — "
         f"**{gap}**; {why}. Adverts are not fetched (#1962).")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Trade Me Jobs: the first page of every list the `*` group permits, cards from the page's own state; never a pager, never an advert.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the permitted list pages from /a/jobs and emit their open cards")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, help=f"sample size in list pages (default {SAMPLE_PAGES})")
    s_.add_argument("--full", action="store_true", help="walk every permitted list (about six hours on 2026-12-09)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
