#!/usr/bin/env python3
"""CharityVillage (`www.charityvillage.com`, Canada): non-profit jobs, read from the list's own `__NEXT_DATA__`, with the
volunteer posts the site mixes in taken out by the volunteer list it links. Issue #2218.

  charityvillage.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated access in its terms (`REFUSED`, #2273). Nothing is sent, not even for
`robots.txt`, until the user writes `boards.charityvillage.terms_acknowledged: true` (owner, Q48, 2026-12-11).

THE RULES (`robots.txt`, 2026-12-23): `*` allows `/` and refuses `/api/gmapi`; `Crawl-delay: 10`, which `Pace` keeps.

THE LIST: `/jobs` serves 10 records a page in `__NEXT_DATA__` (`props.pageProps.data.jobs`): id, title, organisation,
`published`, `expiration`, `address`, remote options; `result_count` is the site's own total («1,151 Jobs» on
2026-12-23), and its facets count each employment type. Its pager is `/jobs?page=N`. **Top jobs are pinned first**, then
the rest newest first.

THE TRAP: **more than half the list is unpaid volunteering** — «Unpaid Volunteer Position» 615 of 1 151 on 2026-12-23 —
and a list record does not carry its employment type (only the advert's JobPosting does). `/jobs` links ONE filtered
list, `/jobs/unpaid-volunteer-position`; its ids are taken out of `/jobs`.

THE BOUND (the pilote, 2026-12-23): `/jobs` is read newest first to `--pages` (default 15; `0` = to the end, about 180
pages and 30 minutes at the 10 s the rules ask). Its oldest `published` read is the FLOOR. The volunteer list is read
until a page's newest non-pinned record is older than the floor, so every volunteer post at or after the floor is known.
A record older than the floor is never emitted. Every run says the bound against the site's total.

COUNTED APART, NEVER EMITTED: volunteer posts (by the volunteer list's ids), requests for proposals (a title that opens
with «RFP» or «Request for Proposal(s)»: the site's facet counts them, a record does not say), expired posts
(`expiration` past).

THE RECORD: `charityvillage:<id>`, the advert's address, title, organisation, place, posted, closes, remote options.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.charityvillage.com"
BASE = f"https://{HOST}"
LIST = "/jobs"
VOLUNTEER = "/jobs/unpaid-volunteer-position"   # the one filtered list `/jobs` links, read from that link
DEFAULT_PAGES = 15
NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
RFP = re.compile(r"(?i)^\s*(?:RFP\b|Requests? for Proposals?\b)")
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "posted", "closes", "remote")
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "charityvillage", "host": "www.charityvillage.com", "by": "terms", "clause": "the terms and conditions",
           "says": "use any data mining, robots, spiders or other similar data gathering or extraction methods",
           "at": "https://www.charityvillage.com/terms-and-conditions", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[charityvillage] {msg}", file=sys.stderr)


def addressed(url):
    """Only the two lists, on this host, over https: any other address is refused before anything is sent."""
    u = urllib.parse.urlsplit(url)
    return u.scheme == "https" and u.netloc == HOST and u.path in (LIST, VOLUNTEER) and not u.fragment


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=10.0)   # the rules ask 10 s; `Pace` reads them, and 10 s is ours if they cannot be read


def fetch(url):
    """(code, body). No refusal is retried."""
    if not addressed(url):
        die(f"{url}: not one of the two lists this adapter reads — refused before sending", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en-CA,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def data(page):
    """The list's own data, or None: {"records": [...], "total": int|None, "types": {label: count}}."""
    m = NEXT.search(page or "")
    try:
        jobs = json.loads(m.group(1))["props"]["pageProps"]["data"]["jobs"] if m else None
    except (ValueError, KeyError, TypeError):
        return None
    if not isinstance(jobs, dict) or not isinstance(jobs.get("pages"), list):
        return None
    types = {}
    for f in jobs.get("facets") or []:
        if isinstance(f, dict) and f.get("name") == "field_job_employment_type":
            types = {v.get("label"): v.get("totalCount") for v in f.get("values") or [] if isinstance(v, dict)}
    return {"records": [r for r in jobs["pages"] if isinstance(r, dict) and r.get("id")],
            "total": jobs.get("result_count"), "types": types}


def linked(page, path):
    """The address `page` links for `path` (its own query kept), or None: a list is read from a link, never composed."""
    for href in re.findall(r'href="([^"#]+)"', page or ""):
        href = htmlmod.unescape(href)
        if urllib.parse.urlsplit(href).path == path:
            return urllib.parse.urljoin(BASE, href)
    return None


def next_page(page, url, n):
    """The address of page `n` of the list at `url`, as that page writes it, or None."""
    want = urllib.parse.urlsplit(url).path
    for href in re.findall(r'href="([^"#]+)"', page or ""):
        u = urllib.parse.urlsplit(urllib.parse.urljoin(BASE, htmlmod.unescape(href)))
        if u.path == want and urllib.parse.parse_qs(u.query).get("page") == [str(n)]:
            return urllib.parse.urlunsplit(u)
    return None


def when(s):
    try:
        return dt.datetime.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def record(r):
    path = r.get("urlNoPrefix") or ((r.get("url") or {}).get("path") if isinstance(r.get("url"), dict) else None)
    org = r.get("organization")
    place = r.get("address") if isinstance(r.get("address"), list) else []
    remote = [t.get("label") for t in r.get("remoteOptions") or [] if isinstance(t, dict) and t.get("label")]
    p, c = when(r.get("published")), when(r.get("expiration"))
    return {"source": "charityvillage", "country": "CA", "ledger_id": f"charityvillage:{r['id']}", "id": str(r["id"]),
            "url": BASE + path if path else None, "title": (r.get("title") or "").strip() or None,
            "employer": org.strip() if isinstance(org, str) and org.strip() else None,
            "place": "; ".join(str(x) for x in place) or None, "posted": p.date().isoformat() if p else None,
            "closes": c.date().isoformat() if c else None, "remote": ", ".join(remote) or None,
            "_published": p, "_expires": c, "_top": bool(r.get("isTopJob"))}


def walk(get, start, stop_page, unread):
    """Read the list at `start` page by page, its own pager, until `stop_page(n, records)` says so or the pager ends.
    Yields (n, data). A page that does not serve its data is named in `unread` and ends the walk."""
    url, n = start, 1
    while url:
        code, page = get(url)
        d = data(page) if code == 200 else None
        if d is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, no list data — not read, named here")
            return
        yield n, d, page
        if stop_page(n, d["records"]):
            return
        n += 1
        url = next_page(page, url, n)


def cmd_list(a, get=None, now=None):
    get = get or fetch
    now = now or dt.datetime.now(dt.timezone.utc)
    unread, seen, order, first = [], set(), [], None
    for n, d, page in walk(get, BASE + LIST, lambda n, recs: bool(a.pages) and n >= a.pages, unread):
        first = first or (d, page)
        for r in d["records"]:
            if str(r["id"]) not in seen:
                seen.add(str(r["id"]))
                order.append(record(r))
        pages_read = n
    if first is None:
        die(f"{BASE + LIST}: no page served its list data — a misreading, not an empty board.", EXIT_PARTIAL)
    d1, page1 = first
    dated = [r["_published"] for r in order if r["_published"]]
    floor = min(dated) if dated else None
    vol_url = linked(page1, VOLUNTEER)
    volunteers, vol_pages, vol_total = set(), 0, None
    if not vol_url:
        unread.append(BASE + VOLUNTEER)
        note(f"{BASE + LIST}: links no volunteer list — volunteer posts cannot be taken out; nothing is emitted")
    else:
        reached = []

        def past_floor(n, recs):
            free = [when(r.get("published")) for r in recs if not r.get("isTopJob")]
            free = [p for p in free if p]
            if floor and free and max(free) < floor:
                reached.append(n)
            return bool(reached)
        before = len(unread)
        for n, d, _ in walk(get, vol_url, past_floor, unread):
            vol_pages, vol_total = n, d["total"]
            volunteers.update(str(r["id"]) for r in d["records"])
        if len(unread) == before and not reached and len(volunteers) < (vol_total or 0):
            unread.append(vol_url)   # its pager ended above the floor and short of its own total: not all known
            note(f"{vol_url}: the pager ends after page {vol_pages}, above the floor and at {len(volunteers)} of "
                 f"{vol_total} — the volunteers are not all known")
        if len(unread) > before:
            vol_url = None   # a volunteer list read in part would let volunteers through: nothing is emitted
    total, types = d1["total"], d1["types"]
    counts = {"volunteer": 0, "rfp": 0, "expired": 0, "older": 0}
    emitted = 0
    for r in order if vol_url else []:
        if r["id"] in volunteers:
            counts["volunteer"] += 1
        elif r["title"] and RFP.search(r["title"]):
            counts["rfp"] += 1
        elif r["_expires"] and r["_expires"] < now:
            counts["expired"] += 1
        elif floor and r["_published"] and r["_published"] < floor:
            counts["older"] += 1
        elif not (a.limit and emitted >= a.limit):
            print(json.dumps({k: r.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    bound = "to the end" if not a.pages else f"its first {pages_read} page(s), --pages {a.pages}"
    note(f"/jobs: {len(order)} record(s) read, {bound}, of the {total} the site states; floor "
         f"{floor.date().isoformat() if floor else 'none'}. Volunteer list: {vol_pages} page(s) read to that floor, "
         f"{len(volunteers)} id(s), of the {vol_total} it states. Counted apart, not emitted: {counts['volunteer']} "
         f"volunteer (the site's facet: {types.get('Unpaid Volunteer Position')}), {counts['rfp']} request(s) for "
         f"proposal by their title (facet: {types.get('Request for Proposal')}), {counts['expired']} expired. "
         f"**{emitted} emitted.**")
    if unread:
        sys.exit(EXIT_PARTIAL)
    if not order:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="CharityVillage — non-profit jobs, volunteer posts taken out. Issue #2218. "
                                            "Off until boards.charityvillage.terms_acknowledged: true.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest jobs, volunteer posts, RFPs and expired posts counted apart")
    s.add_argument("--pages", type=int, default=DEFAULT_PAGES,
                   help=f"pages of /jobs to read, 10 records each (default {DEFAULT_PAGES}); 0 = to the end, about 180 "
                        "pages with the volunteer list, some 30 minutes at the 10 s the site's rules ask")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
