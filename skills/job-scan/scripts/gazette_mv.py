#!/usr/bin/env python3
"""Gazette of the Government of the Maldives (`gazette.gov.mv`, ދިވެހިސަރުކާރުގެ ގެޒެޓް): the job
notices every government office publishes itself since 2017-01-15. Issue #2487.

  gazette_mv.py list [--query "ޓީޗަރ"] [--max-age 60] [--pages 30] [--limit N]

THE ROUTE is the gazette's own list of the type «ވަޒީފާގެ ފުރުޞަތު» (job opportunity),
`GET /iulaan?type=vazeefaa&page=N`: ten notices a page, newest first, each with the issuing office
(its slug in `office=`), the title, the notice's id `/iulaan/<n>`, «ތާރީޚު» (the date it was
published) and, most of the time, «ސުންގަޑި» (the deadline) -- «Date:» and «Deadline:», with English
month names, on a notice written in English (12 of 300 on 2026-12-19). Measured on 2026-12-19: 13 803 pages;
page 400 was about three months old and page 1 500 about eleven.

**Nothing but the list is read**: the notice's own page is not opened. The dates are written in
Dhivehi (`18 ޑިސެންބަރު 2026`) or in English (`14 September 2026`); four Dhivehi month names were
seen on 2026-12-19 (January, September, October, December), the others are taken from their usual
spelling, and a month this script does not know leaves the date empty without breaking the row.

**A notice to the people who applied is not a post** («… ވަޒީފާއަށް ކުރިމަތިލި ފަރާތްތަކަށް»,
«… ސްކްރީނިންގ މަރުޙަލާގެ …»): it is set aside (`NOTICE`, 4 of 30 rows sampled and 22 of 300 read on 2026-12-19). A notice
without a deadline is kept, and set aside once published more than `--max-age` days ago.

**The walk stops** at the first page whose every notice was published more than `--max-age` days
ago, or after `--pages` pages; on 2026-12-19, 30 pages held the notices published from 12-08 to 12-18. A notice past
its deadline is never emitted. The rules are `Disallow:` empty for `*` (open, certain); no terms
were found (`/about` read on 2026-12-19).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts
from _adverts import fold, text

HOST = "gazette.gov.mv"
LIST = f"https://{HOST}/iulaan?type=vazeefaa"
SOURCE = "gazette-mv"
PAGES = 30
ITEM = 'bordered items'

# Seen on 2026-12-19: ޖަނަވަރީ, ސެޕްޓެންބަރު, އޮކްޓޫބަރު, ޑިސެންބަރު. Compared folded (the vowel
# signs dropped), so a spelling that differs only by its vowels still reads.
MONTHS = {fold(k): v for k, v in {
    "ޖަނަވަރީ": 1, "ފެބުރުއަރީ": 2, "ފެބްރުއަރީ": 2, "މާރިޗު": 3, "މާޗް": 3, "އޭޕްރީލް": 4, "އެޕްރީލް": 4,
    "މޭ": 5, "މެއި": 5, "ޖޫން": 6, "ޖުލައި": 7, "އޮގަސްޓު": 8, "އޮގަސްޓް": 8,
    "ސެޕްޓެންބަރު": 9, "ސެޕްޓެމްބަރު": 9, "އޮކްޓޫބަރު": 10, "އޮކްޓޯބަރު": 10,
    "ނޮވެންބަރު": 11, "ނޮވެމްބަރު": 11, "ޑިސެންބަރު": 12, "ޑިސެމްބަރު": 12,
    **{m: i for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                   "september", "october", "november", "december"), 1)}}.items()}

# A notice to the applicants, not a post: «ކުރިމަތިލި / ކުރިމަތިލީ» (who applied), «މަރުޙަލާ» (a stage).
NOTICE = tuple(fold(w) for w in ("ކުރިމަތިލި", "މަރުޙަލާ"))

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="dv-MV")


def page_url(n):
    return LIST if n == 1 else f"{LIST}&page={n}"


def iso(said):
    """`2026-12-18` from «18 ޑިސެންބަރު 2026»; `None` when the month or the day does not read."""
    m = re.match(r"\s*(\d{1,2})\s+(\S+)\s+(\d{4})", said or "")
    month = MONTHS.get(fold(m.group(2))) if m else None
    if not month:
        return None
    try:
        return datetime.date(int(m.group(3)), month, int(m.group(1))).isoformat()
    except ValueError:
        return None


def items_of(page):
    """The notices of the page, each one's markup up to the next; `None` when there is no list."""
    if ITEM not in page or "</html>" not in page:
        return None
    return page.split(ITEM)[1:]


def row_of(item):
    """One notice, or `None` when it names no id or no title. `posted` may be `None` (month unknown)."""
    link = re.search(r'class="iulaan-title" href="https://gazette\.gov\.mv/iulaan/(\d+)"[^>]*>(.*?)</a>', item, re.S)
    title = text(link.group(2)) if link else ""
    if not title:
        return None
    office = re.search(r"href='/iulaan\?office=([\w-]+)'>(.*?)</a>", item, re.S)
    said = re.search(r"(?:ތާރީޚު|Date):\s*([^<]*?)\s*<", item)
    until = re.search(r"(?:ސުންގަޑި|Deadline):\s*([^<]*?)\s*<", item)
    ident = link.group(1)
    return {"source": SOURCE, "country": "MV", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
            "url": f"https://{HOST}/iulaan/{ident}", "title": title,
            "employer": text(office.group(2)) or None if office else None,
            "employer_slug": office.group(1) if office else None,
            "posted": iso(said.group(1)) if said else None,
            "closes": iso(until.group(1)) if until else None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "rows", "broken", "repeated", "notice", "closed", "old", "asked", "undated",
                       "training", "emitted"), 0)
    stop = "the page cap"
    for p in range(1, a.pages + 1):
        url = page_url(p)
        code, page = get(url)
        items = items_of(page) if code == 200 else None
        if not items:
            if p == 1:
                READER.die(f"{url}: HTTP {code}, no notice read -- a misreading, not an empty gazette.")
            n["broken"] += 1
            stop = f"page {p}, which did not read"
            break
        n["pages"] += 1
        fresh = 0
        for item in items:
            n["rows"] += 1
            r = row_of(item)
            if r is None:
                n["broken"] += 1
                continue
            if not r["posted"] or (today - datetime.date.fromisoformat(r["posted"])).days <= a.max_age:
                fresh += 1
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if any(w in fold(r["title"]) for w in NOTICE):
                n["notice"] += 1
                continue
            why = _adverts.verdict(r, today, a.max_age)
            if why:
                n[why] += 1
                continue
            if not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['employer_slug'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["undated"] += not r["posted"]
            n["training"] += _adverts.finish(dict(r))["training"]
            n["emitted"] += 1
            _adverts.emit(r)
        if not fresh:
            stop = f"page {p}, where every notice was published more than {a.max_age} days ago"
            break
    READER.note(f"{n['pages']} page(s) of {LIST} read, {n['rows']} notice(s), {len(seen)} distinct; stopped at {stop}; "
                f"set aside: {n['notice']} notices to the applicants (not a post), {n['closed']} past their deadline, "
                f"{n['old']} without one and published more than {a.max_age} days ago"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} notice(s) or page(s) that do not read; **{n['emitted']} emitted**, "
                  f"{n['undated']} whose date did not read, {n['training']} apprenticeships or internships "
                  f"(`training`). No notice page was opened.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Maldives: the job notices of the government gazette, from its own list.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the list, newest first, a page at a time")
    s.add_argument("--query", action="append", default=[],
                   help="emit only notices whose title or office carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="without a deadline, a notice published more than N days ago is set aside, and a page of "
                        "such notices ends the walk (60)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of ten ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
