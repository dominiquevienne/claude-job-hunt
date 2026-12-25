#!/usr/bin/env python3
"""Sajjil (`sajjil.gov.jo`, Jordan) — the Ministry of Labour's national employment platform:
the opportunities its own list renders.

  sajjil.py jobs [--details] [--max-pages N] [--limit N]

THE LIST

`/opportunities` is rendered server-side, 5 `<div class="result-item">` a page, newest first
(ids 57904–57908 on page 1, 50921 on page 290, 2026-12-08), with the site's own pager
`?page=N` and its last page linked from page 1. **The list states no total**: the walk reads
up to the last page the pager names and reports what it read against `5 × pages`.

The rules (2026-12-08): `User-agent: *` and an empty `Disallow:` — nothing is refused. No
`Crawl-delay`: 2 s are ours.

WHAT IS OPEN

The list shows no dates. Each advert's own page (`/opportunities/N/info`) states its
publication date («تاريخ النشر») and its deadline («آخر موعد للتقديم»). On 2026-12-08, 7
advert pages read across the list (pages 1, 50, 150, 250, 290, posted 29.08 to 08.12) ALL
closed on or after that day (10.12 to 31.01.2027): **the list behaved as the set of open
opportunities**, measured on 7, not proven. So:

- by default `jobs` emits the list's records, `closes` unknown — about 10 minutes;
- `--details` also reads each advert's page (≈ 1 450 pages, 2 s apart, about 50 minutes),
  fills `posted` and `closes`, and **never emits an advert whose deadline has passed**; their
  number is printed, so the default's basis is re-measured by every detailed run.

EACH ADVERT

From the list: the id and address, the sector, the job title («المسمى الوظيفي»), the
opportunity type («نوع الفرصة»: employment, training leading to employment…), the employer,
the city, the summary (one line, written by the employer: COUNTED, never copied). The advert
page carries the ministry's switchboard and address, not the employer's contact; none of it
is carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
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
import _withdrawn  # noqa: E402  (#2273, Q96)

HOST = "sajjil.gov.jo"
LIST = f"https://{HOST}/opportunities"
PAGE_SIZE = 5
ITEM = re.compile(r'(?s)<div class="result-item">(.*?)href="https?://sajjil\.gov\.jo/opportunities/(\d+)/info"')
PAGER = re.compile(r'href="https?://sajjil\.gov\.jo/opportunities\?page=(\d+)"')
# The employer is the link's text in `div.pic`; some items also carry a programme badge whose
# hidden label («البرنامج الوطني للتشغيل») is NOT the employer (676 of 1 446 have no badge).
EMPLOYER = re.compile(r'(?s)<div class="pic">.*?<a [^>]*>(.*?)</a>')
BADGE = re.compile(r'(?s)<span class="visually-hidden">.*?</span>')
SUMMARY = re.compile(r'(?s)<h3>\s*نبذة عن الفرصة\s*</h3>\s*<p[^>]*>(.*?)</p>')
POSTED = re.compile(r"تاريخ النشر\s*:\s*(\d{4}-\d{2}-\d{2})")
CLOSES = re.compile(r"آخر موعد للتقديم\s*:\s*(\d{4}-\d{2}-\d{2})")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1790: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sajjil] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "ar-JO,ar;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def last_page(page):
    nums = [int(n) for n in PAGER.findall(page)]
    return max(nums) if nums else None


def labelled(body, label):
    m = re.search(re.escape(label) + r"\s*:\s*([^<]+)", re.sub(r"</?strong>", "", body))
    return text(m.group(1)) if m else None


def items(page):
    """[(id, record or None)] in the page's order."""
    out = []
    for body, oid in ITEM.findall(page):
        flat = re.sub(r"\s+", " ", body)
        title = labelled(flat, "المسمى الوظيفي")
        if not title:
            out.append((oid, None))
            continue
        titles = re.findall(r'(?s)<div class="title">\s*<span[^>]*>(.*?)</span>', body)
        emp = EMPLOYER.search(body)
        summ = SUMMARY.search(body)
        out.append((oid, {
            "source": "sajjil", "country": "JO",
            "ledger_id": f"sajjil:{oid}", "id": oid, "url": f"https://{HOST}/opportunities/{oid}/info",
            "title": title,
            "sector": text(titles[0]) if titles and "المسمى الوظيفي" not in titles[0] else None,
            "opportunity_type": labelled(flat, "نوع الفرصة"),
            "employer": text(BADGE.sub("", emp.group(1))) or None if emp else None,
            "location": labelled(flat, "المدينة") or None,   # the board leaves it empty on some
            "posted": None, "closes": None,
            # the employer's summary: counted, never copied
            "description_chars": len(text(summ.group(1))) if summ else 0,
        }))
    return out


def details(page):
    """(posted, closes) from an advert's own page."""
    t = text(page)
    p, c = POSTED.search(t), CLOSES.search(t)
    return (p.group(1) if p else None), (c.group(1) if c else None)


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    seen, emitted, bad, pages, last, failed = set(), 0, 0, 0, None, None
    expired = undated = 0
    n = 1
    while True:
        url = page_url(n)
        code, page = get(url)
        if code is None:
            code, page = get(url)
        if code != 200:
            failed = f"page {n}: " + (f"HTTP {code}" if code else f"no answer twice ({page})")
            break
        if last is None:
            last = last_page(page) or 1
        pages += 1
        got = items(page)
        if not got:
            if n == 1:
                die(f"{url}: no `result-item` on the first page — the page changed.", EXIT_PARTIAL)
            break
        new = 0
        for oid, rec in got:
            if rec is None:
                bad += 1
                continue
            if oid in seen:
                continue
            seen.add(oid)
            new += 1
            if a.limit and emitted >= a.limit:
                continue
            if a.details:
                dc, dp = get(rec["url"])
                if dc != 200:
                    bad += 1
                    continue
                rec["posted"], rec["closes"] = details(dp)
                if rec["closes"] is None:
                    undated += 1
                    continue
                if rec["closes"] < today:
                    expired += 1
                    continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if not new or n >= last or (a.limit and emitted >= a.limit):
            break
        if n >= a.max_pages:
            failed = f"--max-pages {a.max_pages} reached"
            break
        n += 1
    short = (last or 0) - pages if not a.limit else 0
    note(f"{pages} page(s) of {pages and last} the pager names; {len(seen)} distinct, {emitted} "
         f"emitted, {bad} unreadable"
         + (f"; with --details: {expired} past their deadline and {undated} without one, "
            f"neither emitted" if a.details else "; deadlines not read (--details reads them)")
         + (f"; stopped: {failed}" if failed else "")
         + (f". **{short} page(s) of the pager not read.**" if short > 0 else ".")
         + " The list states no total.")
    if not emitted and not (a.details and expired):
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


WITHDRAWN = {"board": "sajjil", "why": "its terms exist and could not be read",
             "decided": "Q96", "since": "2026-12-24", "card": "shared/boards/sajjil.md"}


def main():
    _withdrawn.stop(WITHDRAWN)     # #2273, Q96: the owner withdrew this board; no key reopens it
    p = argparse.ArgumentParser(description="Sajjil (Jordan)'s open opportunities, through the list its own site renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every opportunity the list renders, up to the pager's last page")
    j.add_argument("--details", action="store_true",
                   help="read each advert's page for its dates; never emit one past its deadline")
    j.add_argument("--max-pages", type=int, default=400)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
