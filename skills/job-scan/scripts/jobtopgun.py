#!/usr/bin/env python3
"""JOBTOPGUN (`www.jobtopgun.com`, Thailand): a national job board, its list of open positions. Issue #2191.

  jobtopgun.py list [--limit N] [--pages P]

**OFF BY DEFAULT.** The site's terms (§ 3.3) refuse in writing «Screen Scraping», «Data Mining»,
«Robots» and «Data Gathering» without the publisher's prior written consent
(`shared/boards/jobtopgun.md`, `REFUSED`). The script stops before any request, and `checked_run.py`
answers «off», until the user writes `boards.jobtopgun.terms_acknowledged: true`. The adapter was
written from one reading of the rules and of the list's first two pages, under the owner's decision of
2026-12-14 (Q56), on 2026-12-22 at 11:28:50–11:29:04Z.

THE LIST: `/th/jobs`, then `/th/jobs?page=N` while the page links the next one, 30 posts a page.
It states its total on every page, «งานทั้งหมด 7,586 ตำแหน่ง» (all jobs, 7,586 positions,
2026-12-22). **The walk reads `--pages` pages (20 by default, 600 posts) and says how far it got
against that total: partial by design.** Each post is an `<article aria-label="<title> at
<employer>, <province>">` holding the address `/th/jobs/<id>`, the employer, the province, the
employment type, the salary when stated, and `<time dateTime="YYYY-MM-DD">`.

THE RULES: `User-Agent: *` allows `/` and `/jobs/`, refuses `/api/`, accounts and applications
(2026-12-22). THE RECORD: id, address (never opened), title, employer, place, type, salary, posted.
**No post page is opened.**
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
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.jobtopgun.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/th/jobs"
PAGE_URL = re.compile(r"https://www\.jobtopgun\.com/th/jobs(?:\?page=([2-9]|[1-9]\d{1,2}))?")
PAGES = 20
MAX_PAGES = 300

ARTICLE = re.compile(r'<article\b[^>]*>(.*?)</article>', re.S)
TITLE = re.compile(r'<h2[^>]*>\s*<a href="/th/jobs/(j\d+-\d+)"[^>]*>(.*?)</a>', re.S)
EMPLOYER = re.compile(r'<a href="/th/companies/[^"]+"[^>]*>(.*?)</a>', re.S)
PLACE = re.compile(r'<a href="/th/jobs/in-[a-z0-9-]+"[^>]*>(.*?)</a>', re.S)
TYPE = re.compile(r'</svg>\s*<span class="text-sm font-normal text-gray-700 leading-\[22px\] brea[^"]*">(.*?)</span>', re.S)
SALARY = re.compile(r'<span class="text-sm font-normal text-gray-700 leading-\[22px\] truncate">(.*?)</span>', re.S)
WHEN = re.compile(r'<time dateTime="(\d{4}-\d\d-\d\d)"')
STATED = re.compile(r'งานทั้งหมด\s*([\d,]+)\s*ตำแหน่ง')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

REFUSED = {"board": "jobtopgun", "host": "www.jobtopgun.com", "by": "terms", "clause": "§ 3.3",
           "says": "ห้ามผู้ใช้บริการใช้โปรแกรมดึงข้อมูล (Screen Scraping) การทำเหมืองข้อมูล (Data Mining) โรบอต (Robots)",
           "means": "users must not use screen scraping, data mining, robots or similar data gathering, without the publisher's prior written consent",
           "at": "https://www.jobtopgun.com/term", "read": "2026-12-10"}

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# reading of 2026-12-22.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobtopgun] {msg}", file=sys.stderr)


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def fetch(url):
    if not PAGE_URL.fullmatch(url):
        die(f"{url}: not a page of the jobs list — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "th,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def posts(body):
    """`[row or None]` of the page's posts, in order; one that does not read is `None`, so it is counted."""
    out = []
    for m in ARTICLE.finditer(body or ""):
        b = m.group(1)
        t, e, w = TITLE.search(b), EMPLOYER.search(b), WHEN.search(b)
        title = text(t.group(2)) if t else None
        if not t or not title or not w:
            out.append(None)
            continue
        jid = t.group(1)
        p, k, s = PLACE.search(b), TYPE.search(b), SALARY.search(b)
        out.append({
            "source": "jobtopgun", "country": "TH", "ledger_id": f"jobtopgun:{jid}", "id": jid,
            "url": f"{LIST}/{jid}", "title": title, "employer": text(e.group(1)) if e else None,
            "place": text(p.group(1)) if p else None, "type": text(k.group(1)) if k else None,
            "salary": text(s.group(1)) if s else None, "posted": w.group(1),
        })
    return out


def cmd_list(a, get=fetch):
    _refusal.stop(REFUSED)          # before any request, the rules file included
    out, seen, stated, broken, n, last = [], set(), None, 0, 0, False
    for n in range(1, min(a.pages, MAX_PAGES) + 1):
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        s = STATED.search(body or "")
        stated = int(s.group(1).replace(",", "")) if s else stated
        found = posts(body)
        if n == 1 and stated is None:
            die(f"{url}: HTTP 200 and no stated total — not the jobs list, or the page changed.")
        if not found:
            if n == 1:
                die(f"{url}: the list states {stated} and shows no post — the posts changed shape.")
            last = True
            break
        for r in found:
            if r is None:
                broken += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        if f'page={n + 1}"' not in (body or ""):
            last = True
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} post(s) read on {n} page(s), against the {stated} the list states"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} post(s) did not read (no address, title or date).")
    if not last:
        note(f"partial by design: {a.pages} page(s) read of about {-(-stated // 30)}; --pages reads further.")
    elif stated and len(out) < stated:
        note(f"the list ended at page {n} with {len(out)} of the {stated} it states.")
        sys.exit(EXIT_PARTIAL)
    if broken:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="JOBTOPGUN (Thailand): the open positions of the national board. Off by default (§ 3.3).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the open positions, page by page")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--pages", type=int, default=PAGES, help=f"how many pages of 30 to read (default {PAGES})")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
