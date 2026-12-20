#!/usr/bin/env python3
"""CareerCenter (`careercenter.am`, Armenia) — the first page of its job list, as the server renders it. **A partial sweep by design.**

  careercenter.py jobs [--limit N]

THE PAGE (#2515): `/en/jobs?view=list` (the «classic» view). The server renders the newest jobs:
23 on 2026-12-20, 24 on 2026-12-19. It states their number in `data-cc-list-count`. Each job is an
`<a class="job-single">` with `data-job-id`, `data-slug`, `data-title` and an «Opening Date».

WHY ONLY THE FIRST PAGE: the page loads the rest itself, with `loadMoreJobs()`. That is a GET to
`/en/jobs?view=list&offset=N` returning JSON. The page sends it with an `X-CSRF-TOKEN` header taken
from its own `<meta name="csrf-token">` (`$.ajaxSetup`). **Q60 (owner, 2026-12-14): a CSRF token
means stop.** No offset request is ever sent. The site ignores `page`: `&page=2` served the same
list (2026-12-19). The pilot chose this adapter (2026-12-20); whether a CSRF header on a GET counts is
the owner's question Q81. Every run says it read the first page only.

THE RULES: `robots.txt` gives `*` `Allow: /` (2026-12-20); only SemrushBot and AhrefsBot are refused.
No `Crawl-delay`.
THE TERMS: `/en/terms-and-conditions`, read 2026-12-19. They are terms of sale for paying clients;
clause 15 binds «the Client» and names no automated access (`no-clause`).

THE RECORD:
- id `job_id`; url `/en/jobs/<slug>`, never opened.
- title from `data-title`; `opened` from the «Opening Date».
- The list shows the employer only as a logo, so `employer` is null.
No offer page is opened; no description or contact is carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmllib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "careercenter.am"
BASE = f"https://{HOST}"
LIST = f"{BASE}/en/jobs?view=list"

ITEM_RE = re.compile(r'<a href="https://careercenter\.am/en/jobs/[^"]+"\s+id="job_\d+"(.*?)</a>', re.S)
COUNT_RE = re.compile(r'data-cc-list-count="(\d+)"')
DATE_RE = re.compile(r'title="Opening Date"[^>]*>\s*([^<]+?)\s*<')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `jobs` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-20. **SCOPE: the FIRST PAGE of the list only (23 on 2026-12-20) — the rest loads by
# a request that carries a CSRF token, which Q60 forbids.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "opened"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[careercenter] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    if url != LIST:
        die(f"{url}: not the first page of the list — this adapter asks for nothing else "
            "(the next pages need the page's CSRF token, Q60)", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "en,hy;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def attr(chunk, name):
    m = re.search(rf'{name}="([^"]*)"', chunk)
    return htmllib.unescape(m.group(1)).strip() if m else ""


def day(s):
    try:
        return datetime.datetime.strptime(s.strip(), "%d %b %Y").date().isoformat()
    except (ValueError, AttributeError):
        return None


def record(chunk):
    jid, slug, title = attr(chunk, "data-job-id"), attr(chunk, "data-slug"), attr(chunk, "data-title")
    if not (jid.isdigit() and slug and title):
        return None
    m = DATE_RE.search(chunk)
    return {
        "source": "careercenter", "country": "AM", "ledger_id": f"careercenter:{jid}", "id": jid,
        "url": f"{BASE}/en/jobs/{urllib.parse.quote(slug)}",
        "title": title, "employer": None,
        "opened": day(htmllib.unescape(m.group(1))) if m else None,
    }


def cmd_jobs(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    rows, seen = [], set()
    for chunk in ITEM_RE.findall(body or ""):
        r = record(chunk)
        if r and r["id"] not in seen:
            seen.add(r["id"])
            rows.append(r)
    m = COUNT_RE.search(body or "")
    stated = int(m.group(1)) if m else None
    if not rows and stated != 0:
        die(f"{LIST}: no job read — the page changed shape.")
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(rows)} job(s) read on the FIRST PAGE of the list"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + ". **A partial sweep by design:** the rest loads by a request that carries the page's CSRF "
           "token (Q60), and it is never sent.")
    if stated is None:
        note("the page stated no `data-cc-list-count` — nothing to compare.")
    elif stated == len(rows):
        note(f"the page's own `data-cc-list-count` is {stated} — all read.")
    else:
        note(f"the page's own `data-cc-list-count` is {stated} — **{len(rows)} read**.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="CareerCenter (Armenia): the first page of the job list, as the server renders it — a partial sweep by design (Q60).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("jobs", help="the newest jobs, from the list's first page")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
