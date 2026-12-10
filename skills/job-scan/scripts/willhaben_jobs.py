#!/usr/bin/env python3
"""willhaben Jobs (`www.willhaben.at`, Austria): a DECLARED SAMPLE — page 1 of `/jobs/suche` and
page 1 of every query-free `/jobs/suche/<facet>` the pages write — because the pager is refused in
writing.

  willhaben_jobs.py list [--limit N]

THE RULES (#2004): both tokens fall under `*`, which writes `Disallow: /jobs/suche?*`. **Any query on
`/jobs/suche` is refused, so the pager (`?page=N`) is closed on every route** (a written Disallow
binds them all), and `gate()` refuses a `?` on `/jobs/suche` before asking the rules. The query-free
facet pages (`/jobs/suche/wien`, `/jobs/suche/it-edv`, …) and the adverts are allowed. Every URL is
guarded with `agents=("claude-user",)`. Never asked: sign-in, CV pages. 2 s between requests.

THE ROUTE: `/jobs/` and `/jobs/suche` write the facet paths (40 on 2026-12-09); each page carries a
server-rendered `__NEXT_DATA__` → `props.pageProps.jobsSearchResultRoot.data`: `totalResults`,
`adsPerPage` 30 and `entries` (30 plus top jobs). Each page is read ONCE; adverts are deduplicated by
`id` across pages, and the run line prints «sample N of `totalResults`, pages 1 only». A facet page
without that structure (`/jobs/suche/firmen` may be a company list) is named and set aside.

THE RECORD: id, title, employer, places, position, employment modes, salary as stated, top job,
first publication; the advert URL `/jobs/job/<slugTitle>/<id>` is the form the page writes for the
entries it renders server-side. **`description` is never emitted** (it carries recruiters' names
and phone numbers, #75), nor any contact field. `isExpired: true` is counted and not emitted.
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

HOST = "www.willhaben.at"
BASE = f"https://{HOST}"
ROOTS = ("/jobs/", "/jobs/suche")
FACET = re.compile(r'href="(?:https://www\.willhaben\.at)?(/jobs/suche/[a-z0-9-]+)"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "locations", "position",
        "employment_modes", "salary", "salary_period", "top_job", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "willhaben-jobs", "host": "www.willhaben.at", "by": "robots-comment", "clause": "comment in robots.txt",
           "says": "It is expressively forbidden to use spiders, search robots or other automatic methods to access "
                   "willhaben.at. Only if willhaben.at has given such access is allowed.",
           "at": "https://www.willhaben.at/robots.txt", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[willhaben] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    if parts.path.startswith("/jobs/suche") and parts.query:
        die(f"{url}: a query on /jobs/suche is refused in writing (`Disallow: /jobs/suche?*`) — never asked", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "de-AT"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def result(page):
    """`jobsSearchResultRoot.data` of the page's `__NEXT_DATA__`, or None."""
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page or "", re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(1))["props"]["pageProps"]["jobsSearchResultRoot"]["data"]
    except (ValueError, KeyError, TypeError):
        return None
    return d if isinstance(d.get("entries"), list) else None


def record(e):
    comp = e.get("company") or {}
    return {"source": "willhaben", "country": "AT", "ledger_id": f"willhaben:{e['id']}", "id": str(e["id"]),
            "url": f"{BASE}/jobs/job/{e['slugTitle']}/{e['id']}", "title": e.get("title"),
            "employer": comp.get("title"), "locations": [x.get("name") for x in e.get("jobLocations") or [] if x.get("name")],
            "position": e.get("position"), "employment_modes": e.get("employmentModes") or [],
            "salary": e.get("salary"), "salary_period": e.get("salaryTimeFrame"), "top_job": bool(e.get("topJob")),
            "posted": (e.get("firstPublishDate") or "")[:10] or None}


def cmd_list(a, get=None):
    get = get or fetch
    seen, emitted, dup, expired, aside, unread, total, read = set(), 0, 0, 0, [], [], None, 0
    todo, done = [ROOTS[1]], set()
    code, page = get(BASE + ROOTS[0])
    facets = set(FACET.findall(page)) if code == 200 else set()
    if code != 200:
        unread.append(BASE + ROOTS[0])
        note(f"{BASE + ROOTS[0]}: HTTP {code} — not read, named here")
    while todo:
        path = todo.pop(0)
        done.add(path)
        url = BASE + path
        code, page = get(url)
        if code != 200:
            unread.append(url)
            note(f"{url}: HTTP {code} — not read, named here")
            continue
        if path == ROOTS[1]:
            facets |= set(FACET.findall(page))
            todo.extend(sorted(facets - done - set(todo)))
        d = result(page)
        if d is None:
            if path == ROOTS[1]:
                die(f"{url}: no `jobsSearchResultRoot` in `__NEXT_DATA__` — the markup changed; a misreading.", EXIT_PARTIAL)
            aside.append(path)
            note(f"{url}: no job list in `__NEXT_DATA__` (not a job page) — set aside, named here")
            continue
        read += 1
        if path == ROOTS[1]:
            total = d.get("totalResults")
        for e in d["entries"]:
            if not e.get("id") or not e.get("slugTitle"):
                aside.append(f"{path}#entry-without-id")
                continue
            if e["id"] in seen:
                dup += 1
                continue
            seen.add(e["id"])
            if e.get("isExpired"):
                expired += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            rec = record(e)
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    note(f"a DECLARED SAMPLE, pages 1 only — the pager is refused in writing (`Disallow: /jobs/suche?*`): {read} page(s) "
         f"read (`/jobs/suche` and {read - 1} facet(s) of {len(facets)} written), {len(unread)} unread, {len(aside)} set aside "
         f"({', '.join(aside) or 'none'}); {len(seen)} distinct ({dup} repeated across facets), {expired} expired (not emitted); "
         f"**sample {emitted} of `totalResults` {total}**. `description` is never emitted.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="willhaben Jobs (Austria): a declared sample, pages 1 only.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="page 1 of /jobs/suche and of every query-free facet the pages write")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
