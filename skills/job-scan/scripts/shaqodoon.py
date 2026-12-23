#!/usr/bin/env python3
"""Shaqodoon (`shaqodoon.net`, Somalia): «Somalia's No.1 Job Portal», a Jobmonster (WordPress) board, read on its own
list and pager against the count the list states. Issue #2777.

  shaqodoon.py list [--limit N]

THE RULES (`robots.txt`, 200, 117 B, 2026-12-23): `*` refuses `/wp-admin/` only; one sitemap; no crawl delay. 2 s is
ours. Claude-User.

THE TERMS (`/terms-of-service/`, linked from `/`, read 2026-12-23 before any list): the common template — «Permission
is granted to temporarily download one copy of the materials … for personal, non-commercial transitory viewing only» —
and nothing on robots, scraping or automated access. `personal-use`: the user reads for their own job search.

THE LIST: `/jobs/` (linked from `/`) states «Showing 1–10 of N jobs» and links its pager `/jobs/page/K/` up to the last
page (92 jobs, 10 pages on 2026-12-23). A card is `<article class="… noo_job …" data-url="/jobs/<slug>/">` with the
title (`h3.loop-item-title`), the company, the place, `<time datetime>` and «dd/mm/yyyy - dd/mm/yyyy», posted and
closing. The walk reads every page the list's own pager names; a job past its closing date is counted and not emitted.

THE RECORD: the slug (the ledger key), the job page, title, company, place, posted, closes.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "shaqodoon.net"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/"
PAGE_RE = re.compile(r"^https://shaqodoon\.net/jobs/page/(\d{1,3})/$")
JOB_RE = re.compile(r"^https://shaqodoon\.net/jobs/([a-z0-9%][a-z0-9%-]*)/$")
ART_RE = re.compile(r'(?s)<article\b[^>]*class="[^"]*\bnoo_job\b[^"]*"[^>]*>.*?</article>')
STATED_RE = re.compile(r"Showing\s+\d+\s*(?:&ndash;|–|-)\s*\d+\s+of\s+(\d[\d,]*)\s+jobs")
SOMALILAND = {"somaliland", "hargeisa", "berbera", "burao", "borama", "erigavo", "gabiley", "sheikh", "wajaale"}
DATE_RE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
PER_PAGE = 10
MAX_PAGES = 60
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[shaqodoon] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url != LIST and not PAGE_RE.match(url):
        die(f"{url}: only {LIST} and its own pager are read — never sent", EXIT_REFUSED)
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


def field(block, pattern):
    m = re.search(pattern, block, re.S)
    return (text(m.group(1)) or None) if m else None


def date(s):
    m = DATE_RE.search(s or "")
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def stated(page):
    m = STATED_RE.search(page or "")
    return int(m.group(1).replace(",", "")) if m else None


def last_page(page):
    pages = [int(m.group(1)) for m in (PAGE_RE.match(u) for u in re.findall(r'href="([^"]+)"', page or "")) if m]
    return max(pages) if pages else 1


def country(location):
    """`SOL` only when EVERY place the card names is a Somaliland town or «Somaliland»; a card that also names a place
    elsewhere in Somalia, or names Las Anod (contested between the two), stays `SO` — the board does not say, so we
    do not decide for it (#2777)."""
    places = [p.strip().lower() for p in re.split(r"\s*,\s*", location or "") if p.strip()]
    return "SOL" if places and all(p in SOMALILAND for p in places) else "SO"


def card(block):
    m = re.search(r'data-url="([^"]+)"', block)
    j = JOB_RE.match(m.group(1)) if m else None
    if not j:
        return None
    where = field(block, r'class="job-location">(.*?)</span>')
    return {"source": "shaqodoon", "country": country(where), "ledger_id": f"shaqodoon:{j.group(1)}", "id": j.group(1),
            "url": m.group(1), "title": field(block, r'<h3 class="loop-item-title">(.*?)</h3>'),
            "company": field(block, r'<span class="job-company"\s*>(.*?)</span>\s*</a>'),
            "location": where,
            "posted": date(field(block, r'class="job-date__posted"\s*>(.*?)</span>')),
            "closes": date(field(block, r'class="job-date__closing"\s*>(.*?)</span>'))}


def cmd_list(a):
    on = today().isoformat()
    code, first = request(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL)
    n = stated(first)
    if n is None:
        die(f"{LIST}: HTTP 200 but no «Showing … of N jobs» — the page changed shape; INDETERMINATE.", EXIT_PARTIAL)
    last = last_page(first)
    if last > MAX_PAGES:
        die(f"{LIST}: the pager names {last} pages, over the {MAX_PAGES} this adapter walks — not walked.", EXIT_PARTIAL)
    blocks, failed = ART_RE.findall(first), []
    if not blocks and n:
        die(f"{LIST}: the list states {n} but no card was read — INDETERMINATE, not a zero.", EXIT_PARTIAL)
    for k in range(2, last + 1):
        code, page = request(f"{BASE}/jobs/page/{k}/")
        got = ART_RE.findall(page) if code == 200 else []
        if code != 200 or (k < last and len(got) < PER_PAGE):
            failed.append(f"page {k} ({code}, {len(got)} card(s))")
        blocks += got
    seen, emitted, closed, bad = set(), 0, 0, 0
    for b in blocks:
        r = card(b)
        if r is None or not r["title"]:
            bad += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["closes"] and r["closes"] < on:
            closed += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    word = "equal" if len(seen) == n else "NOT equal"
    note(f"{last} list page(s), {len(seen)} distinct job(s) read, the list states {n} — {word}. {emitted} emitted, "
         f"{closed} past their closing date (not emitted), {bad} card(s) that do not read")
    if failed:
        note("gaps: " + "; ".join(failed))
    if failed or bad or len(seen) != n:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Shaqodoon — the list and its own pager, against its stated count. Issue #2777.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job on the list; closed ones counted and set aside")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
