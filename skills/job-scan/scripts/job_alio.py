#!/usr/bin/env python3
"""JOB-ALIO (`job.alio.go.kr`) — the Korean public institutions' recruitment system (Ministry of Economy and Finance), read on its own list against the count its rows carry.

  job_alio.py list [--limit N]

THE LIST NUMBERS ITS ROWS

`/recruit.do` («공공기관 채용정보시스템») lists the recruitments in progress
(«진행중»), newest first, and numbers each row down from the total: the first
row of page one was «1895» on 2026-12-07 23:00 UTC. The search form posts
with a CSRF token, but the list answers a plain GET: `?pageNo=N&pageSet=50`
gives 50 rows a page — page 2 began at row 1845, 38 pages in all. There is
no `robots.txt` (404, certain: no rules). One request a second.

THE WITNESS: the first row's number — the list's own count — against the
distinct recruitments read.

THE RECORD, FROM THE ROW: the recruitment id (`/recruitview.do?idx=<id>`),
title, address, the institution, the region, the contract type («정규직»,
«비정규직» …), the posting date and the deadline («26.12.23» → ISO), the
status as written. One recruitment may announce several job series at once
(the site says so); it is one row here. No contact is on the row; the
recruitment page is not fetched. Requests go through `_gated` (#1607).

Measured for #1468 (opened under #1376), 2026-12-07 22:55–23:05 UTC.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "job.alio.go.kr"
BASE = "https://job.alio.go.kr"
LIST = BASE + "/recruit.do"
PER_PAGE = 50
MAX_PAGES = 200
ROW_RE = re.compile(r'name="idxs" value="(\d+)"\s*/>\s*</label>\s*</td>\s*<td>(\d+)</td>(.*?)</tr>', re.S)
CELL_RE = re.compile(r"<td[^>]*>(.*?)</td>", re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-07 23:05 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[job_alio] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "ko,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def iso(d, short=False):
    if short:
        m = re.search(r"(\d{2})\.(\d{1,2})\.(\d{1,2})", d or "")
        return f"20{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}" if m else None
    m = re.search(r"(\d{4})\.(\d{1,2})\.(\d{1,2})", d or "")
    return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}" if m else None


def rows_of(body):
    out = []
    for idx, number, rest in ROW_RE.findall(body or ""):
        cells = CELL_RE.findall(rest)
        if len(cells) < 7:
            continue
        title = re.search(r"/recruitview\.do\?idx=\d+[^>]*>(.*?)</a>", cells[0], re.S)
        out.append({
            "source": "job_alio", "country": "KR", "ledger_id": f"job_alio:{idx}", "id": idx,
            "row": int(number),
            "url": f"{BASE}/recruitview.do?idx={idx}",
            "title": text(title.group(1)) if title else text(cells[0]),
            "employer": text(cells[1]),
            "place": text(cells[2]),
            "contract": text(cells[3]),
            "posted": iso(text(cells[4])),
            "deadline": iso(text(re.split(r"<br\s*/?>|</br>", cells[5])[0]), short=True),
            "status": text(cells[6]),
        })
    return out


def cmd_list(a):
    rows, seen, raw, page, stated, pages = [], set(), 0, 1, None, None
    while page <= MAX_PAGES:
        url = f"{LIST}?pageNo={page}&pageSet={PER_PAGE}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        found = rows_of(body)
        if page == 1:
            if not found:
                die(f"{url}: HTTP 200 and no recruitment row — the list changed shape.", EXIT_PARTIAL)
            stated = found[0]["row"]
            pages = -(-stated // PER_PAGE)
        if not found:
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
        if page >= pages:
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} row(s) over {page} page(s); **{len(rows)} distinct recruitment(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + " — the recruitments in progress.")
    if stated == len(rows):
        note(f"{len(rows)} read, the list numbers {stated} — equal.")
    else:
        note(f"{len(rows)} read, the list numbers {stated} — {abs(stated - len(rows))} "
             + ("short" if stated > len(rows) else "more than it numbers") + "; the list moves while it is walked.")


def main():
    p = argparse.ArgumentParser(description="JOB-ALIO — /recruit.do by GET, 50 a page, to the count its first row carries.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every recruitment in progress")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
