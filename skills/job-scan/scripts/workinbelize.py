#!/usr/bin/env python3
"""Work in Belize (`www.workinbelize.com`, Belize): a job board for Belize, its list and the pages the list links,
read over HTTP. Issue #2691.

  workinbelize.py list [--limit N]

THE RULES (`robots.txt`, 200, 239 B, 2026-12-22): `*` allows `/` and refuses the account pages and
`/jobs/*/apply`. No crawl delay; 2 s is ours. The request goes out under Claude-User.

THE TERMS (`/terms`, «Terms of use», linked from `/`, Version 2026-09-29, read 2026-12-22): no clause on automated
access. «Acceptable use» forbids bypassing access controls and extracting PRIVATE CANDIDATE information without
authorization: a clause about candidates' data, not about the public list, so `no-clause`.

THE ROUTE: `/jobs` is rendered by the server (Next.js). It states «<N> opportunities», shows a «Recommended» block
and ten «Newest jobs» a page, and links some of its pages as `/jobs?page=<n>` (page 1 links 2 and the last). The
next page read is the lowest-numbered page linked and not yet read, so no path is composed. The «Recommended» cards
repeat jobs of the same list and are removed by their slug. The distinct jobs are counted against N: a shortfall,
or a page left unlinked, is exit 6.

THE RECORD: each `<article class="job-row">` gives the job page (`/jobs/<slug>`), the title, the employer, whether
the employer is verified, the place and the job type and work arrangement, the pay text and the posting time
(`<time dateTime>`). No closing date is on the card, and no job page is requested.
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

HOST = "www.workinbelize.com"
BASE = f"https://{HOST}"
LIST = "/jobs"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
CARD_RE = re.compile(r'(?s)<article class="job-row">(.*?)</article>')
TITLE_RE = re.compile(r'(?s)<h3><a href="/jobs/([a-z0-9][a-z0-9-]*)">(.*?)</a></h3>')
TOTAL_RE = re.compile(r'<p aria-live="polite"><strong>([\d,]+)</strong>\s*(?:<!-- -->)?\s*opportunit')
PAGE_RE = re.compile(r'href="/jobs\?page=(\d+)"')
MAX_PAGES = 200
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[workinbelize] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if parts.path != LIST or (parts.query and not re.fullmatch(r"page=\d+", parts.query)):
        die(f"{url}: only the list and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def record(block):
    """One card → the record, or None when it cannot be named."""
    m = TITLE_RE.search(block)
    if not m or not text(m.group(2)):
        return None
    emp = re.search(r'(?s)<a class="job-row-company"[^>]*>(.*?)</a>', block)
    meta = re.search(r'(?s)<div class="job-row-meta">(.*?)</div>', block)
    spans = [text(s) for s in re.findall(r"(?s)<span>(.*?)</span>", meta.group(1))] if meta else []
    place = spans[0] if spans and "lucide-map-pin" in meta.group(1).split("</span>", 1)[0] else None
    kinds = [s for s in spans if s and s != place]
    pay = re.search(r'(?s)<div class="job-row-pay"><strong>(.*?)</strong>', block)
    posted = re.search(r'<time class="job-posted-date" dateTime="([^"]+)"', block)
    return {
        "source": "workinbelize", "country": "BZ", "ledger_id": f"workinbelize:{m.group(1)}", "id": m.group(1),
        "title": text(m.group(2)), "employer": text(emp.group(1)) if emp else None,
        "verified_employer": 'class="verified-employer"' in block,
        "place": place, "kinds": kinds,
        "pay": (text(pay.group(1)) or None) if pay else None,
        "posted": posted.group(1) if posted else None,
        "url": f"{BASE}/jobs/{m.group(1)}",
    }


def cmd_list(a):
    url, read, linked, seen, emitted, bad, total, pages, current = BASE + LIST, set(), set(), set(), 0, 0, None, 0, 1
    while url and pages < MAX_PAGES:
        code, page = request(url)
        pages += 1
        read.add(current)
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        if total is None:
            m = TOTAL_RE.search(page)
            if not m:
                die(f"{url}: no «N opportunities» — the page has changed", EXIT_PARTIAL)
            total = int(m.group(1).replace(",", ""))
        for block in CARD_RE.findall(page):
            r = record(block)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        linked |= {int(n) for n in PAGE_RE.findall(page)}
        left = sorted(linked - read - {1})
        url, current = (f"{BASE}{LIST}?page={left[0]}", left[0]) if left else (None, None)
    gaps = sorted(set(range(1, max(read | linked) + 1)) - read)
    note(f"{emitted} emitted, {bad} cards that do not read, {len(seen)} distinct over {pages} page(s); "
         f"the list states {total}")
    if gaps:
        note(f"pages never linked from a page read: {gaps}")
    note("the list and the pages it links; «Recommended» repeats are removed by slug; no job page is read.")
    if bad or url or gaps or len(seen) != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Work in Belize (Belize) — the list and the pages it links. Issue #2691.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list (1 request a page of 10)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
