#!/usr/bin/env python3
"""Belize Job Hub (`belizejobhub.com`, Belize): a national job board, its list and the pages the list links, read
over HTTP. Issue #2689.

  belizejobhub.py list [--limit N]

THE RULES (`robots.txt`, 200, 144 B, 2026-12-22): `*` allows `/` and refuses `/admin/`, `/company-home`, `/home`
and `/api/`. No crawl delay; 2 s is ours. The request goes out under Claude-User.

THE TERMS (`/cms/terms-of-use`, linked from `/`, read 2026-12-22): the body is lorem ipsum, the template's
placeholder. Read, and no clause: `no-clause`.

THE ROUTE: `/search-jobs` is rendered by the server. It states «<N> Jobs Found … Total <N>», shows 24 cards a page
and links its pages as `/search-jobs?page=<n>`. The next page read is the lowest-numbered page linked and not yet
read, so no path is composed. The distinct jobs are counted against N: a shortfall is exit 6. `/api/` is refused by
the rules and never requested.

THE RECORD: each card gives the job page (`/job/<slug>-<id>`), the title, the employer, the job type, where the
listing comes from («Posted by employer»…), the place, the date shown on the card and the salary text. The card
carries no closing date, and no job page is requested.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "belizejobhub.com"
BASE = f"https://{HOST}"
LIST = "/search-jobs"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
CARD_RE = re.compile(r'(?s)<div class="jobint bjh-job-card">(.*?)<!-- job end -->')
TITLE_RE = re.compile(r'(?s)<h4><a href="(https://belizejobhub\.com/job/[^"/?#]*?-(\d+))"[^>]*>(.*?)</a></h4>')
TOTAL_RE = re.compile(r'Showing Jobs\s*:\s*[\d,]+\s*-\s*[\d,]+\s*Total\s+([\d,]+)')
PAGE_RE = re.compile(r'href="https://belizejobhub\.com/search-jobs\?page=(\d+)"')
MAX_PAGES = 100
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[belizejobhub] {msg}", file=sys.stderr)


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


def shown(value):
    """«Dec 21, 2026» → 2026-12-21; anything else → None."""
    try:
        return datetime.datetime.strptime(value, "%b %d, %Y").date().isoformat()
    except (TypeError, ValueError):
        return None


def record(block):
    """One card → the record, or None when it cannot be named."""
    m = TITLE_RE.search(block)
    if not m or not text(m.group(3)):
        return None
    emp = re.search(r'(?s)<a [^>]*class="bjh-company-name"[^>]*>(.*?)</a>', block)
    typ = re.search(r'(?s)<div class="fticon"><i [^>]*></i>(.*?)</div>', block)
    origin = re.search(r'(?s)<div class="bjh-origin"[^>]*>(.*?)</div>', block)
    place = re.search(r'(?s)<i class="fas fa-map-marker-alt"></i>(.*?)</span>', block)
    date = re.search(r'(?s)<i class="far fa-calendar"></i>(.*?)</span>', block)
    salary = re.search(r'(?s)<div class="salary[^"]*">(.*?)</div>', block)
    raw_date = text(date.group(1)) if date else None
    return {
        "source": "belizejobhub", "country": "BZ", "ledger_id": f"belizejobhub:{m.group(2)}", "id": m.group(2),
        "title": text(m.group(3)), "employer": text(emp.group(1)) if emp else None,
        "contract": (text(typ.group(1)) or None) if typ else None,
        "origin": (text(origin.group(1)) or None) if origin else None,
        "place": (text(place.group(1)) or None) if place else None,
        "date": shown(raw_date), "date_raw": raw_date,
        "salary": (re.sub(r"^Salary:\s*", "", text(salary.group(1))) or None) if salary else None,
        "url": m.group(1),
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
                die(f"{url}: no «Showing Jobs : a - b Total N» — the page has changed", EXIT_PARTIAL)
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
    note(f"{emitted} emitted, {bad} cards that do not read, {len(seen)} distinct over {pages} page(s); "
         f"the list states {total}")
    note("the list and the pages it links; no job page is read, and the cards carry no closing date.")
    if bad or url or len(seen) != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Belize Job Hub (Belize) — the list and the pages it links. Issue #2689.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list (1 request a page of 24)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
