#!/usr/bin/env python3
"""Somali National Job Portal (`jobs.gov.so`, Somalia): the Ministry of Labour and Social Affairs' portal, read through the
request its own home page sends. Issue #2766.

  jobs_gov_so.py list [--limit N]

THE RULES (`robots.txt`, 200, 24 B, 2026-12-23): `*` with an empty `Disallow`, so nothing is refused. No crawl delay;
2 s is ours.

THE TERMS: the home page links no terms of use and no privacy page (`none-found`, 2026-12-23).

THE ROUTE: the home page is an Inertia.js page; its `data-page` JSON carries `props.stats.jobs_count`, the portal's own
count (1 on 2026-12-23). Its `LatestJobs` component sends `GET /api/jobs/latest` (a public request of the page itself,
replayed under Q60), which returns a JSON list. A job's address is the site's own route `jobs.show`, `jobs/{slug}`, with
`slug` = `unique_identifier` (from the route table in the page and the `JobListItem` component). The run compares the
list with the stated count: fewer jobs in the list than the count makes the run partial.

THE RECORD: the slug (the ledger key), the job's address, title, employer, city, category, kind, the relative age and
deadline as the portal says them («2 weeks ago», «1 week from now»). The logo and description are not kept.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobs.gov.so"
BASE = f"https://{HOST}"
HOME = f"{BASE}/"
LATEST = f"{BASE}/api/jobs/latest"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
PAGE_RE = re.compile(r'data-page="([^"]+)"')
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs-gov-so] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url not in (HOME, LATEST):
        die(f"{url}: only {HOME} and {LATEST} are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    accept = "application/json" if url == LATEST else "text/html,*/*;q=0.8"
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": accept})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def stated(page):
    """The portal's own `props.stats.jobs_count`, or None when the page has no such field."""
    m = PAGE_RE.search(page or "")
    if not m:
        return None
    try:
        n = json.loads(htmlmod.unescape(m.group(1)))["props"]["stats"]["jobs_count"]
    except (ValueError, KeyError, TypeError):
        return None
    return n if isinstance(n, int) and n >= 0 else None


def clean(v):
    v = re.sub(r"\s+", " ", str(v)).strip() if v is not None else ""
    return v or None


def cmd_list(a):
    code, page = request(HOME)
    if code != 200:
        die(f"{HOME}: HTTP {code}", EXIT_PARTIAL)
    n = stated(page)
    if n is None:
        die(f"{HOME}: HTTP 200 but no `stats.jobs_count` in its data-page — the page changed shape; INDETERMINATE.",
            EXIT_PARTIAL)
    code, body = request(LATEST)
    if code != 200:
        die(f"{LATEST}: HTTP {code}", EXIT_PARTIAL)
    try:
        jobs = json.loads(body)
    except ValueError:
        die(f"{LATEST}: HTTP 200 but not JSON — INDETERMINATE.", EXIT_PARTIAL)
    if not isinstance(jobs, list):
        die(f"{LATEST}: HTTP 200 but not a list — INDETERMINATE.", EXIT_PARTIAL)
    emitted, bad, seen = 0, 0, set()
    for j in jobs:
        slug = clean(j.get("unique_identifier")) if isinstance(j, dict) else None
        title = clean(j.get("title")) if isinstance(j, dict) else None
        if not slug or not SLUG_RE.match(slug) or not title:
            bad += 1
            continue
        if slug in seen:
            continue
        seen.add(slug)
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps({"source": "jobs-gov-so", "country": "SO", "ledger_id": f"jobs-gov-so:{slug}", "id": slug,
                          "url": f"{BASE}/jobs/{slug}", "title": title, "company": clean(j.get("employer")),
                          "location": clean(j.get("city_name")), "category": clean(j.get("job_category")),
                          "employment_type": clean(j.get("job_type")), "posted_ago": clean(j.get("published_at")),
                          "deadline_as_written": clean(j.get("deadline"))}, ensure_ascii=False))
        emitted += 1
    word = "equal" if len(seen) == n else ("SHORT — the latest list does not carry every job" if len(seen) < n else "MORE")
    note(f"{len(seen)} distinct job(s) in the portal's latest list, the portal states {n} — {word}. {emitted} emitted, "
         f"{bad} unreadable")
    if bad or len(seen) != n:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Somali National Job Portal — the jobs its home page lists. Issue #2766.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the latest jobs, compared with the portal's own count")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
