#!/usr/bin/env python3
"""Taiwan's national list of teaching posts in higher education (`tjn.moe.edu.tw`), kept by the Ministry of Education (#2291).

  tjnmoe.py list [--pages N] [--max-age DAYS]

`/EduJin/Opening/Index` gives 20 notices a page and states its total («第 1 - 20 筆，共 448 筆»). Each row holds the university or its
unit, the subject of the notice, the town, the day of the notice and the closing day: no notice is opened, and the contact a
notice prints is never read. Part-time, project and permanent posts are mixed; the title says which, in the university's words.
The list moves while it is read: a notice seen twice is counted once, and said.

The run rests 10 seconds after each answer. It stops at the first page that fails, and asks nothing more after a page that took
more than 90 seconds. Each page is emitted as soon as it is read, so a run that stops has given what it read; it then says that the
list is a part, with the number read and the number stated. It says the same when every page came and the count is still short.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re
import time

from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("tjn-moe", "tjn.moe.edu.tw", "zh-TW", own=10.0)
SIZE, MOST = 20, 200     # notices a page; pages at most, whatever total is stated
LIST = f"https://{S.host}/EduJin/Opening/Index"
# The page writes each notice twice: once for a wide screen, once for a telephone (`md-hide`). Only the first is read.
ROW = re.compile(r'(?s)<tr class="listColor">(?!\s*<td class="md-hide")(.*?)</tr>')
REST = 10.0      # seconds after each answer, not between two requests: the host was slow on 2026-12-11
SLOW = 90.0      # seconds: a page that took longer is the last one asked
TOTAL = re.compile(r"第\s*\d+\s*-\s*\d+\s*筆，共\s*(\d+)\s*筆")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "closes"), "sweep": ("list",)}


def a_day(s):
    d = day(s.replace("/", "-"))
    if d and d.year < 1000:  # a university typed the year of the Republic: 0115 is 2026 (449 rows read on 2026-12-11, two such)
        d = d.replace(year=d.year + 1911)
    return d.isoformat() if d else None


def row(block):
    """The record of one row, or None when it does not read."""
    cells = [flat(x) for x in re.findall(r"(?s)<td\b[^>]*>(.*?)</td>", block)]
    link = re.search(r'href="/EduJin/Opening/Detail\?num=(\d+)"', block)
    if len(cells) < 5 or not link or not cells[1] or not a_day(cells[3]):
        return None
    return declare({
        "source": "tjn-moe", "country": "TW", "ledger_id": f"tjn-moe:{link.group(1)}", "id": link.group(1),
        "url": f"https://{S.host}/EduJin/Opening/Detail?num={link.group(1)}", "title": scrub(cells[1]), "employer": scrub(cells[0]),
        "location": cells[2] or None, "posted": a_day(cells[3]), "closes": a_day(cells[4]),
    })


def cmd_list(a, get=None, today=None, sleep=time.sleep, clock=time.monotonic):
    get = get or S.get
    keep = Open(today or today_utc(), max_age=a.max_age)
    seen, again, missed, emitted, why, total, last, n = set(), 0, 0, 0, None, None, 0, 0
    while n == 0 or (n * SIZE < last and n < (a.pages or MOST)):
        if n:
            sleep(REST)
        n += 1
        since = clock()
        code, page = get(LIST if n == 1 else f"{LIST}?page={n}")
        took = clock() - since
        blocks = ROW.findall(page) if code == 200 else []
        m = TOTAL.search(flat(page)) if code == 200 else None
        if n == 1:
            if not m or (not blocks and int(m.group(1))):
                S.die(f"{LIST}: HTTP {code}, no row with a stated total — the page did not read; this is not an empty board.", EXIT_PARTIAL)
            total = int(m.group(1))
        elif not blocks:
            why = f"page {n} did not come (HTTP {code}), nothing was asked after it"
            break
        last = int(m.group(1)) if m else last      # the total moves while the list is read: the last one stated is compared
        for r in map(row, blocks):
            if r is None:
                missed += 1
            elif r["id"] in seen:
                again += 1
            else:
                seen.add(r["id"])
                if keep.keep(r["closes"], r["posted"]):
                    emit(r)
                    emitted += 1
        if took > SLOW and n * SIZE < last:
            why = f"page {n} took {took:.0f} seconds, nothing was asked after it"
            break
    S.note(f"{len(seen)} notice(s) read on {n} page(s); the ministry states {total} on the first page and {last} on the last one read: "
           f"**{emitted} emitted**; {again} seen twice, {missed} row(s) did not read.")
    S.note(keep.said())
    asked_for = bool(a.pages) and n == a.pages and n * SIZE < last and not why
    if asked_for:
        S.note(f"stopped after {n} page(s), as `--pages` asks: the newest notices, not the whole list.")
    if why or missed or (len(seen) < last and not asked_for):
        S.die(f"A PART of the list: {len(seen)} read of {last} stated; {why or 'every page asked came'}.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Taiwan's Ministry of Education: teaching posts in higher education.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every notice, 20 a page")
    s.add_argument("--pages", type=int, default=0, help="stop after N pages, the newest first (default: all; 23 on 2026-12-11, about 20 minutes)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 0:
        p.error("--pages: 0 for all, or a number")
    a.fn(a)


if __name__ == "__main__":
    main()
