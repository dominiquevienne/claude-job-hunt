#!/usr/bin/env python3
"""Eswatini Jobs (`eswatinijobs.com`, Eswatini): a WordPress JobMonster board, read on its own list. Issue #2729.
OFF BY DEFAULT: its terms forbid scraping in writing (below); it runs only with `terms_acknowledged: true`.

  eswatinijobs.py list [--limit N]

THE TERMS (`/terms-conditions/`, linked from `/`, read 2026-12-22): a user must «not scrape, crawl, harvest or
bulk-copy listings, company details or candidate data, whether by automated means or by hand, except as a search
engine indexing public pages». No sum of money, nothing on AI. `forbids-automation`: the owner's rule of 2026-12-10/11
(`shared/setup.md` §5j, #2273, #2350) — off by default, the clause said, the user's own `terms_acknowledged: true`
gives the reading back. `_refusal.stop()` is the first line of `gate()`: without the answer, nothing is sent, not
even for `robots.txt`. The pages this adapter was written from were read once, on 2026-12-22 (Q56).

THE RULES (`robots.txt`, 200, 544 B, 2026-12-22): `*` refuses the WooCommerce internals and `/wp-admin/`; a second
`*` group disallows nothing; two sitemaps. No crawl delay; 2 s is ours. Claude-User.

THE LIST: `/jobs/` and the pages it links (`/jobs/page/N/`), 15 `article.noo_job` cards a page, «Showing 1–15 of N
jobs» (40 on 2026-12-22). Each card: the post id, the job page, the title, the contract, the place (`/jobs-in-<town>/`),
the posting time (`<time datetime>`) and the closing date (`span.job-date__closing`, «December 24, 2026»), the
category. **A tender** («RFQ», «RFP», «EOI», «ITB», «Tender», «Request for …») is counted and never emitted, as on
Gamjobs: a tender is not a vacancy. A job past its closing date is counted and not emitted; one with no closing date
posted more than 60 days ago is emitted and counted as likely stale. Some cards carry an EMPTY meta block
(`<p class="content-meta"></p>`, 22 of 40 on 2026-12-22): no date, no place; they are emitted and counted apart,
their age unknown. The run is whole when the distinct posts read
equal the stated «of N» (exit 6 otherwise).

THE RECORD: the post id, the job page, title, contract, place, category, posted, closes.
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent

HOST = "eswatinijobs.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 40
CARD_RE = re.compile(r'(?s)(<article[^>]*class="[^"]*\bnoo_job\b[^"]*"[^>]*>.*?)</article>')
STATED_RE = re.compile(r"Showing\s+\d+\s*(?:&ndash;|&#8211;|–|-)\s*\d+\s+of\s+(\d+)\s+jobs?", re.I)
PAGE_RE = re.compile(r'href="https://eswatinijobs\.com/jobs/page/(\d+)/"')
TENDER_RE = re.compile(r"^\s*(?:RFQ|RFP|EOI|ITB|IFB|Tender|Request for (?:Quotations?|Proposals?)|Expression of Interest)\b",
                       re.I)
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
REFUSED = {"board": "eswatinijobs", "host": "eswatinijobs.com", "by": "terms",
           "clause": "use of the site: scrape, crawl, harvest, automated means",
           "says": "not scrape, crawl, harvest or bulk-copy listings, company details or candidate data, whether by "
                   "automated means or by hand, except as a search engine indexing public pages",
           "at": "https://eswatinijobs.com/terms-conditions/", "read": "2026-12-22"}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[eswatinijobs] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    _refusal.stop(REFUSED)     # the FIRST line: before the rules file is asked for
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST or parts.query:
        die(f"{url}: not {HOST}, or a query — never sent", EXIT_REFUSED)
    if not re.fullmatch(r"/jobs/(?:page/(?:[2-9]|[1-9]\d+)/)?", parts.path):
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


def field(block, pattern):
    m = re.search(pattern, block, re.S)
    return (text(m.group(1)) or None) if m else None


def record(block):
    """The card's record, or None when it gives no post id, job page or title."""
    pid = re.search(r"\bpost-(\d+)\b", block[:600])
    link = re.search(r'<h3 class="loop-item-title">\s*<a href="(https://eswatinijobs\.com/jobs/[a-z0-9%][a-z0-9%-]*/)"'
                     r'[^>]*>(.*?)</a>', block, re.S)
    if not pid or not link or not text(link.group(2)):
        return None
    when = re.search(r'<time class="entry-date" datetime="(\d{4}-\d{2}-\d{2})', block)
    shut = field(block, r'<span class="job-date__closing">(.*?)</span>')
    try:
        closes = dt.datetime.strptime(shut, "%B %d, %Y").date().isoformat() if shut else None
    except ValueError:
        closes = None
    return {"source": "eswatinijobs", "country": "SZ", "ledger_id": f"eswatinijobs:{pid.group(1)}", "id": pid.group(1),
            "url": link.group(1), "title": text(link.group(2)),
            "contract": field(block, r'<span class="job-type">(.*?)</span>\s*</a>'),
            "place": field(block, r'class="job-location">(.*?)</span>'),
            "category": field(block, r'<span class="job-category">(.*?)</span>'),
            "posted": when.group(1) if when else None, "closes": closes}


def cmd_list(a):
    on = today()
    linked, read, failed, stated = {1}, set(), [], None
    seen, emitted, closed, tenders, stale, undated, bad, blank = set(), 0, 0, 0, 0, 0, 0, 0
    while linked - read and len(read) < MAX_PAGES:
        n = min(linked - read)
        read.add(n)
        url = LIST if n == 1 else f"{LIST}page/{n}/"
        code, page = request(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}", EXIT_PARTIAL)
            failed.append(f"page {n} ({code})")
            continue
        m = STATED_RE.search(page)
        if m and stated is None:
            stated = int(m.group(1))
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
            if TENDER_RE.match(r["title"]):
                tenders += 1                     # a tender is not a vacancy
                continue
            if r["closes"] and r["closes"] < on.isoformat():
                closed += 1
                continue
            if not r["closes"]:
                undated += 1
                if r["posted"] and (on - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
                    stale += 1                   # emitted all the same, and said: the rule for weak boards
                elif not r["posted"]:
                    blank += 1                   # the site renders an empty meta block: no date to judge by
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    left = sorted(linked - read)
    total = len(seen) + bad
    note(f"«of {stated if stated is not None else '?'}» stated; {len(seen)} distinct over {len(read)} page(s): "
         f"{emitted} emitted, {tenders} tender(s) and {closed} past their closing date (not emitted), {undated} with no "
         f"closing date ({stale} of them posted more than {STALE_DAYS} days ago, likely stale; {blank} with no date at all "
         f"on the card, age unknown), {bad} card(s) that do not read")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if left:
        note(f"stopped at {MAX_PAGES} pages; linked and not read: {left[:5]}")
    if stated is None:
        note("the list stated no count: the run cannot be said whole")
    elif total != stated:
        note(f"read {total} against {stated} stated: the run is not whole")
    if failed or left or bad or stated is None or total != stated:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Eswatini Jobs — the list and its pages; off unless terms_acknowledged. "
                                            "Issue #2729.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job on the list, tenders and closed ones counted and set aside")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
