#!/usr/bin/env python3
"""ThaiJob (`www.thaijob.com`, Thailand): a national job board, its list of vacancies. Issue #2193.

  thaijob.py list [--limit N] [--days D]

**OFF BY DEFAULT.** The site's terms of service, in their list of forbidden uses (9), name
«เว็บสไปเบอร์ การรวบรวมข้อมูล» (web spiders, the collection of data) (`shared/boards/thaijob.md`,
`REFUSED`). The script stops before any request, and `checked_run.py` answers «off», until the user
writes `boards.thaijob.terms_acknowledged: true`. The adapter was written from one reading of the
rules and of the list's first two pages, under the owner's decision of 2026-12-14 (Q56), on
2026-12-22 at 11:55:04–11:55:33Z.

THE LIST: `/search.php`, then the same search with `&page=N` as the page links it, 20 adverts a
page, newest first. It states «ตำแหน่งว่าง 529 ตำแหน่ง» (529 vacancies, 2026-12-22) on every
page. Each advert is a `div.item`: `h3.title` with the address `/job/<id>`, the employer
(`a.co`), the day (`p.date`, «22 ธ.ค. 69»: Thai month, two-digit Buddhist year), and the place
(`div.loc`: the province, then the district).

OLD ADVERTS STAY ON THE LIST (the last page went back to 2020 on 2026-12-10). So the walk keeps
the adverts of the last `--days` days (60 by default), counts the older ones apart, and stops at
the first page whose adverts are all older. The window is said on every run.

THE RULES: `User-agent: *` / `Allow: /` (2026-12-22). THE RECORD: id, address (never opened),
title, employer, place, posted. **No advert page is opened.**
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
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.thaijob.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/search.php"
QUERY = "?q=&s_jobtype=&s_province=&s_keyword=&s_amphur=&s_jobgr=&s_bns=&page="
PAGE_URL = re.compile(re.escape(LIST) + r"(?:" + re.escape(QUERY) + r"([2-9]|[1-9]\d))?")
MAX_PAGES = 60
DAYS = 60

ITEM = '<div class="item"'
TITLE = re.compile(r'<h3 class="title">\s*<a href="https://www\.thaijob\.com/job/(\d+)">(.*?)</a>', re.S)
EMPLOYER = re.compile(r'<a class="co" href="[^"]*">(.*?)</a>', re.S)
WHEN = re.compile(r'<p class="date">\s*(\d{1,2})\s+(\S+)\s+(\d{2})\s*</p>')
PLACE = re.compile(r'<div class="loc">(.*?)</div>', re.S)
VERIFIED = "ผู้ประกอบการยืนยันตัวตนแล้ว"  # «verified employer», a badge set before the name
STATED = re.compile(r'ตำแหน่งว่าง\s*([\d,]+)\s*ตำแหน่ง')
MONTHS = {"ม.ค.": 1, "ก.พ.": 2, "มี.ค.": 3, "เม.ย.": 4, "พ.ค.": 5, "มิ.ย.": 6,
          "ก.ค.": 7, "ส.ค.": 8, "ก.ย.": 9, "ต.ค.": 10, "พ.ย.": 11, "ธ.ค.": 12}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

REFUSED = {"board": "thaijob", "host": "www.thaijob.com", "by": "terms", "clause": "(9)",
           "says": "เว็บสไปเบอร์ การรวบรวมข้อมูล",
           "means": "web spiders and the collection of data, among the uses the terms forbid",
           "at": "https://www.thaijob.com/terms-of-service.php", "read": "2026-12-10"}

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# reading of 2026-12-22.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[thaijob] {msg}", file=sys.stderr)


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
    return LIST if n == 1 else f"{LIST}{QUERY}{n}"


def fetch(url):
    if not PAGE_URL.fullmatch(url):
        die(f"{url}: not a page of the vacancies list — this adapter asks for nothing else", EXIT_REFUSED)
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip(" ,") or None


def employer(markup):
    name = text(markup)
    if name and name.startswith(VERIFIED):
        name = name[len(VERIFIED):].strip() or None
    return name


def day(m):
    """`22 ธ.ค. 69` → 2026-12-22: the Thai month, and the Buddhist year's last two digits (2569 − 543)."""
    month = MONTHS.get(m.group(2))
    if not month:
        return None
    try:
        return datetime.date(2500 + int(m.group(3)) - 543, month, int(m.group(1)))
    except ValueError:
        return None


def adverts(body):
    """`[row or None]` of the page's adverts, in order; one that does not read is `None`, so it is counted."""
    out = []
    for chunk in (body or "").split(ITEM)[1:]:
        t, w = TITLE.search(chunk), WHEN.search(chunk)
        title = text(t.group(2)) if t else None
        posted = day(w) if w else None
        if not t or not title or not posted:
            out.append(None)
            continue
        e, p = EMPLOYER.search(chunk), PLACE.search(chunk)
        out.append({
            "source": "thaijob", "country": "TH", "ledger_id": f"thaijob:{t.group(1)}", "id": t.group(1),
            "url": f"{BASE}/job/{t.group(1)}", "title": title, "employer": employer(e.group(1)) if e else None,
            "place": re.sub(r"\s*,\s*", ", ", text(p.group(1)) or "") or None if p else None, "posted": posted,
        })
    return out


def cmd_list(a, get=fetch, today=None):
    _refusal.stop(REFUSED)          # before any request, the rules file included
    today = today or datetime.date.today()
    floor = today - datetime.timedelta(days=a.days)
    out, seen, stated, broken, old, n, ended = [], set(), None, 0, 0, 0, False
    for n in range(1, MAX_PAGES + 1):
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        s = STATED.search(body or "")
        stated = int(s.group(1).replace(",", "")) if s else stated
        if n == 1 and stated is None:
            die(f"{url}: HTTP 200 and no stated count — not the vacancies list, or the page changed.")
        found = adverts(body)
        if not found:
            if n == 1:
                die(f"{url}: the list states {stated} and shows no advert — the adverts changed shape.")
            ended = True
            break
        for r in found:
            if r is None:
                broken += 1
            elif r["posted"] < floor:
                old += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        if all(r is not None and r["posted"] < floor for r in found):
            ended = True
            break
        if f"page={n + 1}\"" not in (body or ""):
            ended = True
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(dict(r, posted=r["posted"].isoformat()), ensure_ascii=False))
    note(f"{len(out)} advert(s) of the last {a.days} days (since {floor.isoformat()}) read on {n} page(s); "
         f"the list states {stated}" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if old:
        note(f"{old} older advert(s) set aside: the list keeps old adverts.")
    if broken:
        note(f"{broken} advert(s) did not read (no address, title or day).")
    if not ended:
        note(f"the walk stopped at the {MAX_PAGES}-page bound before the window ended.")
        sys.exit(EXIT_PARTIAL)
    if broken:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="ThaiJob (Thailand): the vacancies of the national board. Off by default (terms (9)).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies of the last --days days")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--days", type=int, default=DAYS, help=f"how far back to keep adverts (default {DAYS})")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
