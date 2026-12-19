#!/usr/bin/env python3
"""나라일터 Narailteo (`www.gojobs.go.kr`, South Korea): the government's portal of public posts,
central and local. Issue #1469.

  gojobs.py list [--query "공무직"] [--max-age 60] [--pages 30] [--limit N]

THE ROUTE is the portal's own list, `GET /apmList.do?pageIndex=N`: ten rows a page, newest posted
first, each with its number, title, organisation, «공고게시일» (posted), «접수마감일» (closing) and
«조회» (views). Measured on 2026-12-19: the page is served whole (183 757 B, ending in `</html>`)
where on 2026-12-08 it was cut in the middle of a tag, and `?pageIndex=2` answers by a plain GET
with rows 11 to 20. Its pager reaches page 20 360, old postings included.

**Nothing but the list is read.** An advert is opened by a form POST (`fn_apmView` in
`/jsp/apm/apmListNew.js`: `apmView.do` with `searchJobsecode` and `empmnsn`), and «조회» counts
the visits: our reading would add to it. The address emitted is
`apmView.do?searchJobsecode=020&empmnsn=<id>`, the same two fields as a query string; **it has not
been opened by this project**, so whether the host answers it by GET is not established.

**The walk stops** at the first page whose every row was posted more than `--max-age` days ago, or
after `--pages` pages. A row past its closing date is never emitted, nor a results notice (`NOTICE`: «합격자», the people
who passed; «결과 안내»), which the list carries among the posts; a row still open is, whatever
its age (`_adverts.verdict`). The key is the `empmnsn` of
`fn_apmView('020', '<id>')`.

**The views are not emitted.** The rules name Googlebot only and have no `*` group (open, certain);
no terms were found (read on 2026-12-11, `shared/boards/gojobs.md`).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re
import unicodedata

import _adverts
from _adverts import text

HOST = "www.gojobs.go.kr"
LIST = f"https://{HOST}/apmList.do"
SOURCE = "gojobs"
PAGES = 30
# A results notice, not a post: «서류합격자 및 면접시험 일정 공고», «최종합격자 공고», «면접시험 결과 안내» —
# 63 of the 271 open rows of 2026-12-19 (62 carry «합격자», the people who passed; 1 «결과 안내»).
NOTICE = ("합격자", "결과 안내")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="ko-KR")

ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
VIEW = re.compile(r"fn_apmView\('(\d+)',\s*'(\d+)'\)")
DAY = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


def wanted(said, queries):
    """True when `said` carries every word of one of the queries, or when none is given.

    `_adverts.wanted` folds to `[a-z0-9]` and so erases Hangul: a Korean query became empty and
    matched nothing. Here words are compared case-folded under NFKC, whatever their script.
    """
    if not queries:
        return True
    norm = lambda s: unicodedata.normalize("NFKC", s or "").casefold()  # noqa: E731
    said = norm(said)
    return any(all(w in said for w in norm(q).split()) for q in queries if norm(q).split())


def page_url(n):
    return LIST if n == 1 else f"{LIST}?pageIndex={n}"


def iso(cell):
    """`2026-12-19` from a cell that holds it (the site leaves a stray `</b>`); `None` otherwise."""
    m = DAY.search(text(cell))
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def rows_of(page):
    """The `<tr>` of the result table's `<tbody>`; `None` when the page has no such table."""
    m = re.search(r"<tbody[^>]*>(.*?)</tbody>", page, re.S)
    return ROW.findall(m.group(1)) if m else None


def row_of(tr):
    """One row of the list, or `None` when it carries no advert key, no title or no posted date."""
    cells = CELL.findall(tr)
    view = VIEW.search(tr)
    if len(cells) < 5 or not view:
        return None
    link = re.search(r"<a [^>]*>(.*?)</a>", cells[1], re.S)
    title = text(link.group(1)) if link else ""
    posted = iso(cells[3])
    if not title or not posted:
        return None
    level = re.search(r'<img [^>]*alt="([^"]+)"', cells[1])
    code, ident = view.group(1), view.group(2)
    return {"source": SOURCE, "country": "KR", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
            "url": f"https://{HOST}/apmView.do?searchJobsecode={code}&empmnsn={ident}",
            "title": title, "employer": text(cells[2]) or None,
            "field": level.group(1) if level else None,
            "posted": posted, "closes": iso(cells[4])}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    seen = set()
    n = dict.fromkeys(("pages", "rows", "broken", "repeated", "notice", "closed", "old", "asked", "training", "emitted"), 0)
    stop = "the page cap"
    for p in range(1, a.pages + 1):
        url = page_url(p)
        code, page = get(url)
        trs = rows_of(page) if code == 200 and "</html>" in page else None
        if not trs:
            if p == 1:
                READER.die(f"{url}: HTTP {code}, no complete result table read -- a misreading or the cut page of "
                           f"2026-12-08, not an empty board.")
            n["broken"] += 1
            stop = f"page {p}, which did not read"
            break
        n["pages"] += 1
        fresh = 0
        for tr in trs:
            n["rows"] += 1
            r = row_of(tr)
            if r is None:
                n["broken"] += 1
                continue
            if (today - datetime.date.fromisoformat(r["posted"])).days <= a.max_age:
                fresh += 1
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if any(w in r["title"] for w in NOTICE):
                n["notice"] += 1
                continue
            why = _adverts.verdict(r, today, a.max_age)
            if why:
                n[why] += 1
                continue
            if not wanted(f"{r['title']} {r['employer'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["training"] += _adverts.finish(dict(r))["training"]
            n["emitted"] += 1
            _adverts.emit(r)
        if not fresh:
            stop = f"page {p}, where every row was posted more than {a.max_age} days ago"
            break
    READER.note(f"{n['pages']} page(s) of {LIST} read, {n['rows']} row(s), {len(seen)} distinct; stopped at {stop}; "
                f"set aside: {n['notice']} results notices (who passed, not a post), {n['closed']} past their closing date, {n['old']} without one and posted more than "
                f"{a.max_age} days ago"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} row(s) or page(s) that do not read; **{n['emitted']} emitted**, "
                  f"{n['training']} of them apprenticeships or internships (`training`). No advert page was opened.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="나라일터 Narailteo (South Korea): public posts, from the portal's own list.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the list, newest first, a page at a time")
    s.add_argument("--query", action="append", default=[],
                   help="emit only rows whose title or organisation carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="a row posted more than N days ago is set aside, and a page of such rows ends the walk (60)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of ten ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
