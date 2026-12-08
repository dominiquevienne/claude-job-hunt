#!/usr/bin/env python3
"""고용24 Work24 (`www.work24.go.kr`) — the Korean Ministry of Employment and Labor's portal, read by keyword through its own detailed search.

  work24.py list --keyword K [--max-pages N] [--limit N]

READABLE BY QUERY, NOT WHOLE

The front states «채용공고 수 130,428 건» (2026-12-07); the detailed search
`/wk/a/b/1200/retriveDtlEmpSrchList.do` answers a plain GET, 10 rows a page
by default — without a keyword it lists the whole board («검색건수 129,978
건», some 13 000 pages). The adapter reads it by keyword: `srcKeyword=K`,
`resultCnt=50`, `pageIndex=N`, newest first — «python» gave «검색건수 488 건»
over 10 pages of 50 (2026-12-07 22:50 UTC). A run is a keyword's view of
Work24, not the board, and says so.

THE RULES: an orphan `Allow: /` before any group, then `*` refusing
`/cm/common/`, `/sa/`, `/ei/` and the unified search post route; the
detailed search and the vacancy page are open. One request a second.

THE WITNESS: the search's own «검색건수 N 건» against the distinct rows
read; what lies beyond `--max-pages` is said, not read.

A PORTAL OF PORTALS: each row names the board it came from («정보제공처
잡코리아» — JobKorea, «클린아이» — the public-institution feed, Work24's
own). The id is the source code with its number (`CJK:52060225`); the
provider is kept, so a posting already read on JobKorea can be recognised.

THE RECORD, FROM THE ROW: id, title, address of the vacancy page, employer,
provider, pay, experience and education, schedule, place, the deadline
read from the row's own script (`2099-…` — «상시», rolling, or «채용시까지»,
until filled — gives `deadline` null and `until_filled` true; the close
type is kept as written) and the registration date. No contact is on the row; the vacancy page is not
fetched. Requests go through `_gated` (#1607).

Measured for #1466 (opened under #1376), 2026-12-07 22:45–23:00 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import math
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

HOST = "www.work24.go.kr"
BASE = "https://www.work24.go.kr"
SEARCH = BASE + "/wk/a/b/1200/retriveDtlEmpSrchList.do"
PER_PAGE = 50
MAX_PAGES = 20
ROW_RE = re.compile(r'<tr id="list\d+">(.*?)</tr>', re.S)
LINK_RE = re.compile(r'href="(/wk/a/b/1500/empDetailAuthView\.do\?wantedAuthNo=([A-Za-z0-9]+)&(?:amp;)?infoTypeCd=([A-Z0-9]+)[^"]*)"[^>]*>(.*?)</a>', re.S)
TOTAL_RE = re.compile(r"검색건수\s*([\d,]+)\s*건")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# «python» run of 2026-12-07 22:55 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "provider"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[work24] {msg}", file=sys.stderr)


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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", markup or "", flags=re.S))).replace("\xa0", " ")).strip() or None


def spans(block):
    return [t for t in (text(s) for s in re.findall(r'<span class="item[^"]*">(.*?)</span>', block or "", re.S)) if t]


def rows_of(body):
    out = []
    for r in ROW_RE.findall(body or ""):
        link = LINK_RE.search(r)
        if not link:
            continue
        path, number, source, title = link.groups()
        emp = re.search(r'<label>\s*<span>(.*?)<span class="label_box', r, re.S)
        provider = re.search(r'alt="정보제공처\s*([^"]*)"', r)
        pay = re.search(r'<li class="dollar">(.*?)</li>', r, re.S)
        member = re.search(r'<li class="member">(.*?)</li>', r, re.S)
        time_ = re.search(r'<li class="time">(.*?)</li>', r, re.S)
        site = re.search(r'<li class="site">(.*?)</li>', r, re.S)
        # the deadline is the row's own script variable: rows «상시» (rolling) and «채용시까지» (until
        # filled) carry `2099-…` there and print no «마감일» line at all (22 of 50 on 2026-12-07)
        close = re.search(r"var date\s*=\s*'(\d{4}-\d{2}-\d{2})'", r)
        close_type = re.search(r"var closeTpNm\s*=\s*'([^']*)'", r)
        reg = re.search(r"등록일\s*:\s*(\d{4}-\d{2}-\d{2})", r)
        until_filled = bool(close and close.group(1).startswith("2099"))
        out.append({
            "source": "work24", "country": "KR", "ledger_id": f"work24:{source}:{number}", "id": f"{source}:{number}",
            "url": BASE + htmlmod.unescape(path),
            "title": text(title),
            "employer": text(re.sub(r"<input[^>]*>", "", emp.group(1))) if emp else None,
            "provider": text(provider.group(1)) if provider else None,
            "pay": text(pay.group(1)) if pay else None,
            "requirements": spans(member.group(1)) if member else [],
            "schedule": spans(time_.group(1)) if time_ else [],
            "place": text(site.group(1)) if site else None,
            "deadline": None if until_filled or not close else close.group(1),
            "until_filled": until_filled,
            "close_type": (close_type.group(1).strip() or None) if close_type else None,
            "posted": reg.group(1) if reg else None,
        })
    return out


def search_url(keyword, page):
    q = {"srcKeyword": keyword, "resultCnt": PER_PAGE, "pageIndex": page, "sortField": "DATE", "sortOrderBy": "DESC"}
    return SEARCH + "?" + urllib.parse.urlencode(q)


def th(n):
    return f"{n:,}".replace(",", " ")


def cmd_list(a):
    if not (a.keyword or "").strip():
        die("--keyword is required: without one the search lists the whole board (some 130 000 vacancies) — Work24 is read by query, never whole.")
    rows, seen, stated, page, pages = [], set(), None, 1, None
    while True:
        url = search_url(a.keyword, page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            m = TOTAL_RE.search(text(body) or "")
            stated = int(m.group(1).replace(",", "")) if m else None
            pages = min(math.ceil((stated or 0) / PER_PAGE), a.max_pages)
        found = rows_of(body)
        new = 0
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
            new += 1
        if not found or not new or page >= (pages or 1):
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"a keyword's view of Work24, not the board: «{a.keyword}» — {page} page(s) read, "
         f"**{th(len(rows))} distinct vacanc(ies) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is None:
        note("the search states no «검색건수 N 건» this run — no witness.")
    elif stated == len(rows):
        note(f"{th(len(rows))} read, the search states {th(stated)} — equal.")
    elif stated > len(rows) and page >= a.max_pages:
        note(f"{th(len(rows))} read of the {th(stated)} the search states — {th(stated - len(rows))} beyond --max-pages {a.max_pages}, not read.")
    else:
        note(f"{th(len(rows))} read, the search states {th(stated)} — {th(abs(stated - len(rows)))} "
             + ("short" if stated > len(rows) else "more than it states") + "; the list moves while it is walked.")


def main():
    p = argparse.ArgumentParser(description="Work24 — its own detailed search by keyword, «검색건수 N 건» as witness. Readable by query, never whole.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the vacancies one keyword search returns")
    s.add_argument("--keyword", required=True)
    s.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
