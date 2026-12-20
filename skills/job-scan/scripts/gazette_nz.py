#!/usr/bin/env python3
"""Education Gazette (`gazette.education.govt.nz`): the teaching and school vacancies of New Zealand, published by
the Ministry of Education. Issue #2566.

  gazette_nz.py list [--query "maths"] [--pages 40] [--limit N]

THE ROUTE is the site's own list, `/vacancies?q=<words>&page=<n>`, 20 rows a page, «Latest listed» first, the
pager counting from 1. The head states the whole count («610 open roles across Aotearoa»); a pass reads to it.
`robots.txt` refuses `/listings`, `/api` and the account paths, never `/vacancies`.

THE RECORD is the row: title, school, region, position type and subject (`tags`), contract («Full-time ·
Permanent»), the closing day and the listing day, and the reference, which is also the address
(`/vacancies/<ref>`). **The dates carry no year** («Closes Tue 19 Jan, 11pm», «Listed Fri 18 Dec»): the listing
day is taken as the latest such day not after today, the closing day as the first such day not before the
listing day, and a weekday that does not agree with the year found leaves the day unread. No pay is shown.
No vacancy page is opened.

THE TERMS (`/about-this-site/terms-and-conditions`, `/about-this-site/copyright`, 2026-12-20): no clause on
automation; the vacancy information is the advertisers' copyright, not under the site's Creative Commons licence.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re
import urllib.parse

import _adverts
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the reader's guard asks it)

HOST = "gazette.education.govt.nz"
SOURCE = "gazette_nz"
LIST = f"https://{HOST}/vacancies"
PAGES = 40
PER = 20
ROW = re.compile(r'<article class="KtJM9q_row[^"]*">(.*?)</article>', re.S)
LINK = re.compile(r'<a class="KtJM9q_link" data-reference="([A-Za-z0-9_-]{3,16})" href="/vacancies/\1">(.*?)</a>', re.S)
ORG = re.compile(r'<p class="KtJM9q_org"><strong>(.*?)</strong>(?:<span class="KtJM9q_region"> · (?:<!-- -->)?(.*?)</span>)?',
                 re.S)
DETAIL = re.compile(r'<span class="KtJM9q_detail">(.*?)</span>', re.S)
TAG = re.compile(r'<span class="BAK04G_tag[^"]*">(.*?)</span>', re.S)
CLOSES = re.compile(r'<p class="KtJM9q_closeDate">(?:<span class="KtJM9q_closesWord">Closes </span>)?(.*?)</p>', re.S)
LISTED = re.compile(r'<p class="KtJM9q_listed">Listed (?:<!-- -->)?(.*?)</p>', re.S)
DAY = re.compile(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b")
TOTAL = re.compile(r'<p class="ugKQ2W_intro">([\d,]+) open roles? across Aotearoa</p>')
WEEK = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
CONTRACT = re.compile(r"(?i)\b(full-time|part-time|permanent|fixed[- ]term|relief|casual)\b")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-NZ")


def page_url(n, words=None):
    q = {}
    if words:
        q["q"] = words
    if n > 1:
        q["page"] = n
    return LIST + ("?" + urllib.parse.urlencode(q) if q else "")


def total_of(body):
    m = TOTAL.search(body or "")
    return int(m.group(1).replace(",", "")) if m else None


def dated(said, year):
    """The day «Tue 19 Jan» in `year`, or `None` when it does not exist or its weekday disagrees."""
    m = DAY.match(said or "")
    if not m:
        return None
    try:
        d = datetime.date(year, MONTHS.index(m.group(3)) + 1, int(m.group(2)))
    except ValueError:
        return None
    return d if WEEK[d.weekday()] == m.group(1) else None


def listed_day(said, today):
    """The latest such day not after today, in this year or the last."""
    for y in (today.year, today.year - 1):
        d = dated(said, y)
        if d and d <= today:
            return d
    return None


def closing_day(said, since):
    """The first such day not before `since`, in its year or the next."""
    for y in (since.year, since.year + 1):
        d = dated(said, y)
        if d and d >= since:
            return d
    return None


def clean(v):
    return text(html.unescape(re.sub(r"<[^>]+>", " ", v or ""))) or None


def row_of(row, today):
    """One vacancy, or `None` when the row lacks its reference, title, listing or closing day."""
    m = LINK.search(row)
    if not m:
        return None
    ref, title = m.group(1), clean(m.group(2))
    o = ORG.search(row)
    listed = listed_day(clean(LISTED.search(row).group(1)) if LISTED.search(row) else None, today)
    c = CLOSES.search(row)
    closes = closing_day(clean(c.group(1)) if c else None, listed) if listed else None
    if not title or not listed or not closes:
        return None
    details = [x for x in (clean(d) for d in DETAIL.findall(row)) if x]
    tags = [x for x in (clean(t) for t in TAG.findall(row)) if x]
    kind = next((t for t in tags if CONTRACT.search(t)), None)
    return {"source": SOURCE, "country": "NZ", "ledger_id": f"{SOURCE}:{ref}", "id": ref, "url": f"{LIST}/{ref}",
            "title": title, "employer": clean(o.group(1)) if o else None,
            "place": clean(o.group(2)) if o and o.group(2) else None, "region": clean(o.group(2)) if o and o.group(2) else None,
            "posted": listed.isoformat(), "closes": closes.isoformat(), "employment_type": kind,
            "field": details[1] if len(details) > 1 else None,
            "tags": [x for x in details[:1] + details[2:] + [t for t in tags if t != kind] if x] or None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("passes", "pages", "rows", "broken", "unread", "closed", "repeated", "emitted"), 0)
    stated = []
    for words in (a.query or [None]):
        n["passes"] += 1
        stop, total = "the page cap", None
        for p in range(1, a.pages + 1):
            code, body = get(page_url(p, words))
            rows = ROW.findall(body) if code == 200 else []
            if p == 1:
                total = total_of(body) if code == 200 else None
                stated.append(total)
            if not rows:
                if code != 200 or total is None:
                    n["unread"] += 1
                    stop = f"page {p}, HTTP {code}" + (", no count stated" if code == 200 else "")
                else:
                    stop = "a page without a vacancy: the end of the list"
                break
            n["pages"] += 1
            for row in rows:
                n["rows"] += 1
                r = row_of(row, today)
                if r is None:
                    n["broken"] += 1
                    if n["broken"] <= 5:
                        ref = re.search(r'data-reference="([^"]*)"', row)
                        READER.note(f"page {p}: a row that does not read -- " + (ref.group(1) if ref else "no reference"))
                    continue
                if r["id"] in seen:
                    n["repeated"] += 1
                    continue
                seen.add(r["id"])
                if _adverts.verdict(r, today) == "closed":
                    n["closed"] += 1
                    continue
                if a.limit and n["emitted"] >= a.limit:
                    continue
                n["emitted"] += 1
                _adverts.emit(r)
            if total is not None and p * PER >= total:
                stop = "the stated count"
                break
        READER.note(f"pass {n['passes']}" + (f" ({words!r})" if words else "") + f": stopped at {stop}")
    if not n["pages"] and not any(t == 0 for t in stated):
        READER.die(f"{LIST}: no page of the list read -- a misreading, not an empty board.")
    READER.note(f"{n['pages']} page(s) of {PER} read over {n['passes']} pass(es), {n['rows']} row(s); the site states "
                f"{', '.join(str(t) for t in stated)}; set aside: {n['closed']} closed, {n['repeated']} met twice; "
                f"{n['broken']} row(s) that do not read, {n['unread']} page(s) unread; **{n['emitted']} vacancy(ies) emitted**.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Education Gazette (gazette.education.govt.nz), New Zealand: the school "
                                            "and early-learning vacancies, read through the site's own list.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the vacancies of the list, latest first")
    s.add_argument("--query", action="append", default=[],
                   help="search words, sent as the site's own search does (q); one pass per --query")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} a pass ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
