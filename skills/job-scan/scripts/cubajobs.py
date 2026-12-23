#!/usr/bin/env python3
"""CubaJobs (`cubajobs.net`, Cuba): a WordPress WorkScout / WP Job Manager board, read on its own list. Issue #2733.

  cubajobs.py list [--limit N]

THE TERMS (`/aviso-legal/`, linked from `/`, read 2026-12-22): «Como usuario, solo puedes hacer un uso estrictamente
personal y privado de los contenidos»; reproduction and distribution need the owner's leave. Nothing names robots,
scraping or automated means: `personal-use`, the board runs (`shared/reading-terms.md`).

THE RULES (`robots.txt`, 200, 170 B, 2026-12-22): Yoast's block, `*` disallows nothing, one sitemap. No crawl delay;
2 s is ours. Claude-User.

THE LIST: `/buscar-trabajo/` renders 15 cards a page on the server (`li.job_listing`) and a pager of its own,
`?cj_job_page=N` (3 pages on 2026-12-22). The walk reads the lowest linked page not yet read until none is left. The
board states no total: the witness is the pager's highest page, and every linked page must read. WP Job Manager takes
an advert off the list when it expires, so there is no closing date on the card; a job posted more than 60 days ago is
emitted and counted as likely stale.

THE RECORD: the post id (`data-job_id`), the job page, title, employer, place, contract, category (from the card's
`job_listing_category-<slug>` class) and the posting date (`<time datetime>`).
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

HOST = "cubajobs.net"
BASE = f"https://{HOST}"
LIST = f"{BASE}/buscar-trabajo/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 40
CARD_RE = re.compile(r'(?s)<li[^>]*class="[^"]*\bjob_listing\b[^"]*"[^>]*>.*?(?=<li[^>]*class="[^"]*\bjob_listing\b|</ul>)')
PAGE_RE = re.compile(r'href="https://cubajobs\.net/buscar-trabajo/\?cj_job_page=(\d+)"')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cubajobs] {msg}", file=sys.stderr)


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


def page_url(n):
    return LIST if n == 1 else f"{LIST}?cj_job_page={n}"


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST or parts.path != "/buscar-trabajo/" or parts.fragment:
        die(f"{url}: only {LIST} and its pages are read — never sent", EXIT_REFUSED)
    if parts.query and not re.fullmatch(r"cj_job_page=(?:[2-9]|[1-9]\d+)", parts.query):
        die(f"{url}: a query other than the pager's — never sent", EXIT_REFUSED)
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


def record(block):
    """The card's record, or None when it gives no post id, job page or title."""
    pid = re.search(r'data-job_id="(\d+)"', block[:800])
    link = re.search(r'<a class="cj-feed-card-link" href="(https://cubajobs\.net/job/[a-z0-9%][a-z0-9%-]*/)"', block)
    title = field(block, r'<span class="cj-feed-title-link">(.*?)</span>')
    if not pid or not link or not title:
        return None
    when = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})', block)
    cat = re.search(r"\bjob_listing_category-([a-z0-9-]+)", block[:800])
    place = re.search(r'<span class="cj-feed-location[^"]*">(?:\s*<svg.*?</svg>)?(.*?)</span>', block, re.S)
    return {"source": "cubajobs", "country": "CU", "ledger_id": f"cubajobs:{pid.group(1)}", "id": pid.group(1),
            "url": link.group(1), "title": title,
            "employer": field(block, r'<p class="cj-feed-company[^"]*">(.*?)</p>'),
            "place": (text(place.group(1)) or None) if place else None,
            "contract": field(block, r'<span class="job-type[^"]*">(.*?)</span>'),
            "category": cat.group(1) if cat else None,
            "posted": when.group(1) if when else None}


def cmd_list(a):
    on = today()
    linked, read, failed = {1}, set(), []
    seen, emitted, stale, undated, bad = set(), 0, 0, 0, 0
    while linked - read and len(read) < MAX_PAGES:
        n = min(linked - read)
        read.add(n)
        url = page_url(n)
        code, page = request(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}", EXIT_PARTIAL)
            failed.append(f"page {n} ({code})")
            continue
        linked |= {int(x) for x in PAGE_RE.findall(page)}
        blocks = CARD_RE.findall(page)
        if not blocks:
            if n == 1:
                size = f"{len(page):,}".replace(",", " ")
                die(f"{url}: HTTP 200, {size} characters, no job card — the page changed shape, or the board has no "
                    "job; INDETERMINATE, not a zero.", EXIT_PARTIAL)
            failed.append(f"page {n} (no card)")
            continue
        for block in blocks:
            r = record(block)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if not r["posted"]:
                undated += 1
            elif (on - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
                stale += 1                       # emitted all the same, and said: the rule for weak boards
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    left = sorted(linked - read)
    note(f"{len(seen)} distinct over {len(read)} page(s) (the pager's highest: {max(linked)}): {emitted} emitted, "
         f"{stale} posted more than {STALE_DAYS} days ago (likely stale), {undated} with no date, {bad} card(s) that "
         "do not read; the board states no total")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if left:
        note(f"stopped at {MAX_PAGES} pages; linked and not read: {left[:5]}")
    if failed or left or bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="CubaJobs — the list and its pages. Issue #2733.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job on the list, the stale ones counted")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
