#!/usr/bin/env python3
"""Ethiojobs (`ethiojobs.net`, Ethiopia): the job list's own server-rendered pages, read from
their `__NEXT_DATA__`, page by page as the list writes its pager.

  ethiojobs.py list [--limit N] [--pages N]

THE LIST (#1980)

`/jobs` is a Next.js page; its `__NEXT_DATA__` carries `pageProps.jobs.data` (12 a page) and
`pageProps.jobs.meta` (`total` 1458, `lastPage` 122, `itemsPerPage` 12 on 2026-12-09). The page
writes its pager, `/jobs?page=N`; the adapter reads that FORM on page 1 before asking any page
beyond it, and walks to `lastPage`. «emitted N, the list states M».

**`pageProps.token` IS NEVER READ.** The page also carries a 399-character `token`, for the API
its own script calls (`api.ethiojobs.net`). This adapter reads only `pageProps.jobs`, never
calls that API, and never sends the token anywhere; a test asserts it (#1980).

THE RECORD

From each entry: `slug` (the stable identifier; the entry's `id` is an encrypted blob), `title`,
`company.name`, `state` (the place), `location_type`, `date_published`, `date_expiry`; the URL
is the page's own `/job/<slug>`. **Only `KEEP` leaves** (#75): the description, the application
e-mail and form, and the company's contacts are never emitted. An advert whose `date_expiry`
has passed is not emitted. 2 s between requests; no `Crawl-delay`.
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "ethiojobs.net"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
PAGER = "/jobs?page={n}"                        # the form the page writes (read on page 1, asserted)
NEXT = re.compile(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "location_type",
        "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ethiojobs] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def jobs(page):
    """`pageProps.jobs` and nothing else of the page's props — the `token` beside it is never read."""
    m = NEXT.search(page)
    if not m:
        return None
    try:
        props = json.loads(m.group(1))["props"]["pageProps"]
    except (ValueError, KeyError, TypeError):
        return None
    j = props.get("jobs") if isinstance(props, dict) else None
    return j if isinstance(j, dict) and isinstance(j.get("data"), list) else None


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", v) if isinstance(v, str) else None
    return m.group(1) if m else None


def record(e):
    slug = e["slug"]
    return {"source": "ethiojobs", "country": "ET", "ledger_id": f"ethiojobs:{slug}", "id": slug,
            "url": f"{BASE}/job/{slug}", "title": (e.get("title") or "").strip() or None,
            "employer": ((e.get("company") or {}).get("name") or "").strip() or None,
            "location": (e.get("state") or "").strip() or None, "location_type": e.get("location_type"),
            "posted": day(e.get("date_published")), "closes": day(e.get("date_expiry"))}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.date.today()).isoformat()
    code, page = get(LIST)
    j = jobs(page) if code == 200 else None
    if j is None:
        die(f"{LIST}: HTTP {code}, no `pageProps.jobs` in `__NEXT_DATA__` — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    meta = j.get("meta") or {}
    stated, last_page = meta.get("total"), meta.get("lastPage")
    if not isinstance(last_page, int) or last_page < 1:
        # measured 2026-12-09: `pageProps.jobs.meta` is {pageNumber, itemsPerPage, lastPage, total};
        # without `lastPage` the walk would end after page 1 and look like a small board
        die(f"{LIST}: `pageProps.jobs.meta` carries no `lastPage` ({sorted(meta)}) — the markup changed; not guessed.", EXIT_PARTIAL)
    if last_page > 1 and f'href="{PAGER.format(n=2)}"' not in page:
        die(f"{LIST}: the page no longer writes its pager as `{PAGER.format(n=2)}` — not composed; the markup changed.", EXIT_PARTIAL)
    last = min(last_page, a.pages) if a.pages else last_page
    seen, emitted, closed, dup, unread, n = set(), 0, 0, 0, [], 1
    while True:
        for e in j.get("data") or []:
            if not isinstance(e, dict) or not e.get("slug"):
                continue
            rec = record(e)
            if rec["id"] in seen:
                dup += 1
                continue
            seen.add(rec["id"])
            if rec["closes"] and rec["closes"] < today:
                closed += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                last = n
                break
        n += 1
        if n > last:
            break
        url = BASE + PAGER.format(n=n)
        code, page = get(url)
        j = jobs(page) if code == 200 else None
        if j is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, no `pageProps.jobs` — not read, named here")
            j = {"data": []}
    read = len(seen)
    if stated is None or a.limit or a.pages:
        diff = ""
    elif read == stated:
        diff = " — equal"
    else:
        diff = f" — {abs(stated - read)} {'short' if read < stated else 'over'} (a list that moves during the walk, or a page unread)"
    note(f"{min(n, last)} page(s) of {last_page}, {len(unread)} unread; {read} distinct read ({dup} repeated on a later page), "
         f"the list states {stated}{diff}; {closed} past their date_expiry; **{emitted} emitted**.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ethiojobs: the job list's own pages, from their __NEXT_DATA__; the page's token is never read.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /jobs to the last page its state gives")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--pages", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
