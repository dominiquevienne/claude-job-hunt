#!/usr/bin/env python3
"""Incruit (`job.incruit.com`, searched on `search.incruit.com`) — Korea's first online job portal (1998), read by keyword through its own search, in EUC-KR.

  incruit.py list --keyword K [--max-pages N] [--limit N]

READABLE BY QUERY, NOT WHOLE — AND THE SEARCH STATES NO COUNT

The front's search form GETs `search.incruit.com` with `kw`; the job
results live at `/list/search.asp?col=job&kw=K`, 30 rows a page, paged by
`startno` (0, 30, 60 …), with `SortCd=reg` for newest first. **No total is
stated** anywhere on the page (2026-12-07 23:05 UTC): the pager links a few
pages ahead and «다음페이지». So the walk goes page after page until a page
brings no new posting, under `--max-pages` (10 by default), and a run says
both what it read and that no count was there to compare. A run is a
keyword's view of Incruit, not the board.

THE RULES: on `search.incruit.com` (499 bytes) `ClaudeBot` and five other AI
agents are refused by name with `Disallow: /`; `Claude-User` is not named, so
`*` decides — `/list/search.asp` is open (a named refusal of ClaudeBot does
not bind Claude-User, decision of 2026-09-07). The body is EUC-KR, declared;
`_decode` honours it. One request a second.

THE RECORD, FROM THE ROW (`ul.c_row`): the posting number
(`jobpost.asp?job=<n>`), title, the posting's address on `job.incruit.com`,
employer, the four facts of `cl_md` (place, experience, education, contract
type) as written, the categories, the deadline as written («~12.15 (화)»,
«상시»). No contact is on the row; the posting page is not fetched. Requests
go through `_gated` (#1607).

Measured for #1474 (opened under #1376), 2026-12-07 23:00–23:10 UTC.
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

HOST = "search.incruit.com"
SEARCH = "https://search.incruit.com/list/search.asp"
POST = "https://job.incruit.com/jobdb_info/jobpost.asp?job={n}"
PER_PAGE = 30
MAX_PAGES = 10
ROW_SPLIT = re.compile(r'<ul class="c_row" jobno="(\d+)">')

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# «python» run of 2026-12-07 23:10 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[incruit] {msg}", file=sys.stderr)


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


def spans(block):
    return [t.rstrip(",").strip() for t in (text(s) for s in re.findall(r"<span[^>]*>(.*?)</span>", block or "", re.S)) if t]


def rows_of(body):
    out = []
    parts = ROW_SPLIT.split(body or "")
    for n, block in zip(parts[1::2], parts[2::2]):
        title = re.search(r'jobpost\.asp\?job=' + n + r'[^"]*"[^>]*>(.*?)</a>', block, re.S)
        if not title:
            continue
        emp = re.search(r'class="cpname"[^>]*>(.*?)</a>', block, re.S)
        md = re.search(r'<div class="cl_md">(.*?)</div>', block, re.S)
        mid_btm = re.search(r'<div class="cell_mid">.*?<div class="cl_btm">(.*?)</div>', block, re.S)
        last = re.search(r'<div class="cell_last">\s*<div class="cl_btm">(.*?)</div>', block, re.S)
        facts = spans(md.group(1)) if md else []
        when = spans(last.group(1)) if last else []
        out.append({
            "source": "incruit", "country": "KR", "ledger_id": f"incruit:{n}", "id": n,
            "url": POST.format(n=n),
            "title": text(title.group(1)),
            "employer": text(emp.group(1)) if emp else None,
            "place": facts[0] if len(facts) > 0 else None,
            "facts": facts,
            "categories": spans(mid_btm.group(1)) if mid_btm else [],
            "deadline": when[0] if when else None,
        })
    return out


def search_url(keyword, page):
    q = {"col": "job", "kw": keyword, "SortCd": "reg", "startno": (page - 1) * PER_PAGE}
    return SEARCH + "?" + urllib.parse.urlencode(q)


def cmd_list(a):
    if not (a.keyword or "").strip():
        die("--keyword is required — Incruit is read by query, never whole.")
    rows, seen, page, stop = [], set(), 1, None
    while True:
        url = search_url(a.keyword, page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        found = rows_of(body)
        new = 0
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
            new += 1
        if not found:
            stop = "a page without posting"
            break
        if not new:
            stop = "a page that brought nothing new"
            break
        if page >= a.max_pages:
            stop = f"--max-pages {a.max_pages}"
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"a keyword's view of Incruit, not the board: «{a.keyword}» — {page} page(s) read, "
         f"**{len(rows)} distinct posting(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    note(f"the search states no count — nothing to compare; the walk stopped at {stop}"
         + (", more may lie beyond." if stop.startswith("--max-pages") else "."))


def main():
    p = argparse.ArgumentParser(description="Incruit — its own job search by keyword, newest first, EUC-KR honoured; no count is stated. Readable by query, never whole.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the postings one keyword search returns")
    s.add_argument("--keyword", required=True)
    s.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
