#!/usr/bin/env python3
"""Collegenp, job vacancies (`www.collegenp.com/vacancy`, Nepal): the vacancy notices of Nepal's municipalities,
schools, hospitals, provincial public service commissions, army and police, republished by an education portal.
Issue #2648.

  collegenp.py list [--query "staff nurse"] [--pages 10] [--max-age 60] [--limit N]

**OFF BY DEFAULT.** The site's terms forbid «abusive automated requests, or harmful scraping» in writing
(`shared/boards/collegenp.md`, `REFUSED`): the script stops before any request, and `checked_run.py` answers
«off», until the user writes `boards.collegenp.terms_acknowledged: true`. The adapter was written from one
reading of a few pages, under the owner's decision of 2026-12-14 (Q56): the rules, the root, the terms, the
disclaimer and the list's first two pages.

THE ROUTE is the list, newest first: `/vacancy`, then `/vacancy?page=N` (309 pages on 2026-12-21). Page 1 opens
with five «lead» cards (`nl-card`) above its list; every page then holds list items (`news-list-item`), 40 a
page. The sidebar «Most read» repeats older notices and is not read. The walk stops at the page cap, at a page
with no notice, or at a page whose every notice was posted more than `--max-age` days ago.

A NOTICE gives its title, the day it was posted, and, when the site states one, the application deadline
(«Application deadline: Friday, Jan 1, 2027»), whose weekday must agree with its date. A notice whose deadline
has passed (Nepal time) is set aside; one without a deadline is set aside once older than `--max-age`. The
employer is in the title only, so none is emitted. No notice page is opened.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts
import _refusal
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "www.collegenp.com"
SOURCE = "collegenp"
LIST = f"https://{HOST}/vacancy"
PAGES = 10
MAX_AGE = 60
NEPAL = datetime.timezone(datetime.timedelta(hours=5, minutes=45))
SLUG = r"([a-z0-9][a-z0-9-]{0,200})"
ITEM = re.compile(r'(?s)<a class="news-list-item media" href="https://www\.collegenp\.com/vacancy/' + SLUG +
                  r'"[^>]*>(.*?)</a>')
LEAD = re.compile(r'(?s)<article class="nl-card[^"]*">(.*?)</article>')
LEAD_TITLE = re.compile(r'(?s)<h3 class="nl-card-title"><a href="https://www\.collegenp\.com/vacancy/' + SLUG +
                        r'">(.*?)</a></h3>')
ITEM_TITLE = re.compile(r'(?s)<h5 class="mt-0">(.*?)</h5>')
ITEM_DAY = re.compile(r'<span class="address"><i class="fa fa-clock-o"></i>(\d{4}-\d{2}-\d{2})</span>')
LEAD_DAY = re.compile(r'<time datetime="(\d{4}-\d{2}-\d{2})T')
DEADLINE = re.compile(r'title="Application deadline: (Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), '
                      r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{1,2}), (\d{4})"')
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

REFUSED = {"board": "collegenp", "host": "www.collegenp.com", "by": "terms", "clause": "You must not",
           "says": "interfere with the Website’s security or operation (including introducing malware, abusive "
                   "automated requests, or harmful scraping)",
           "at": "https://www.collegenp.com/terms-and-conditions", "read": "2026-12-21"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-NP")


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def iso(s):
    try:
        return datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def deadline(block):
    """The deadline the notice states, or `None` (none stated, or a weekday that does not agree)."""
    m = DEADLINE.search(block)
    if not m:
        return None
    try:
        d = datetime.date(int(m.group(4)), MONTHS.index(m.group(2)) + 1, int(m.group(3)))
    except ValueError:
        return None
    return d if DAYS[d.weekday()] == m.group(1) else None


def row(slug, title, posted, block):
    title = text(title)
    if not title:
        return None
    closes = deadline(block)
    return {"source": SOURCE, "country": "NP", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"{LIST}/{slug}", "title": title, "posted": posted.isoformat() if posted else None,
            "closes": closes.isoformat() if closes else None}


def notices(body):
    """`[row]` of the page's notices, lead cards first; one that does not read is `None`, so it is counted."""
    out = []
    for block in LEAD.findall(body):
        m = LEAD_TITLE.search(block)
        day = LEAD_DAY.search(block)
        out.append(row(m.group(1), m.group(2), iso(day.group(1)) if day else None, block) if m else None)
    for slug, block in ITEM.findall(body):
        t, day = ITEM_TITLE.search(block), ITEM_DAY.search(block)
        out.append(row(slug, t.group(1), iso(day.group(1)) if day else None, block) if t else None)
    return out


def cmd_list(a, get=None, today=None):
    _refusal.stop(REFUSED)          # before any request, the rules file's included
    get = get or READER.get
    today = today or datetime.datetime.now(NEPAL).date()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    oldest = today - datetime.timedelta(days=a.max_age)
    seen = set()
    n = dict.fromkeys(("pages", "notices", "broken", "repeated", "closed", "old", "asked", "emitted"), 0)
    stop = "the page cap"
    for p in range(1, a.pages + 1):
        code, body = get(page_url(p))
        found = notices(body) if code == 200 else []
        if p == 1 and not found:
            READER.die(f"{LIST}: HTTP {code}, no notice read -- a misreading, not an empty board.")
        if code != 200:
            n["broken"] += 1
            stop = f"page {p}, HTTP {code}"
            break
        if not found:
            stop = f"page {p}, which holds no notice: the end of the list"
            break
        n["pages"] += 1
        recent = False
        for r in found:
            n["notices"] += 1
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            posted = iso(r["posted"])
            recent = recent or (posted is not None and posted >= oldest)
            if r["closes"] is not None:
                if r["closes"] < today.isoformat():
                    n["closed"] += 1
                    continue
            elif posted is None or posted < oldest:
                n["old"] += 1
                continue
            if not _adverts.wanted(r["title"], a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if not recent:
            stop = f"page {p}, whose every notice was posted before {oldest.isoformat()}"
            break
    READER.note(f"{n['pages']} page(s) read, {n['notices']} notice(s); stopped at {stop}; set aside: "
                f"{n['closed']} past their deadline, {n['old']} without one and older than {a.max_age} days, "
                f"{n['repeated']} met twice" + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} notice(s) or page(s) that do not read; **{n['emitted']} notice(s) emitted**.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Collegenp (www.collegenp.com/vacancy), Nepal's vacancy notices, newest "
                                            "first. OFF until boards.collegenp.terms_acknowledged: true.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the open vacancy notices")
    s.add_argument("--query", action="append", default=[],
                   help="emit only notices whose title carries these words; may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages ({PAGES})")
    s.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"a notice without a deadline is set aside once posted more than N days ago ({MAX_AGE})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
