#!/usr/bin/env python3
"""Government of Lesotho, «Jobs» (`www.gov.ls/jobs/`, Lesotho): the civil service's vacancy circulars. Issue #2496.

  gov_ls_jobs.py list [--query "health"] [--max-age 60] [--pages 10] [--limit N]

THE ROUTE is the portal's «Jobs» list, a WP Download Manager package list: `GET /jobs/` then
`/jobs/?cp=N`, ten entries a page, newest first. Each entry is a circular in PDF, from any ministry or
the judiciary («VACANT POSTS AT THE MINISTRY OF HEALTH - 18/12/2026»), with its own page
`/download/<slug>/`. Measured on 2026-12-19: three pages.

**One row is one circular**, not one post: the posts and their deadlines are inside the PDF, which is
never downloaded. The row carries the circular's title, its page, and the day it was published.

**The date** is read in the title when it carries one (`DD/MM/YYYY`). When it does not («JUDICIARY
VACANCIES -EXTERNAL CIRCULAR NO.6 OF 2026»), the circular's own page is opened once for its
`datePublished` -- only for an entry that is a vacancy.

**Not a vacancy, set aside:** an entry whose title names no vacancy, post, position, advert, recruitment
or internship, and any expression of interest (`EOI`, `REoI`). On 2026-12-19 that set aside a public
consultation («Public Invited to Shape … Policy», in mathematical bold letters, read through NFKC), the
application form «G.P. 103», a bare «CORRIGENDUM», and four consultancy calls. «DPS ADVERT» and
«CIRCULAR NO.2 OF 2026 PS's ADVERT» are posts, and kept.

**The walk stops** at the last page the pager names, at the first page where every vacancy was
published more than `--max-age` days ago, or after `--pages` pages. A circular has no deadline the
list can see: it is set aside once published more than `--max-age` days ago.

`robots.txt` answers 200 with an empty body (nothing refused, certain); the portal links no terms.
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

HOST = "www.gov.ls"
LIST = f"https://{HOST}/jobs/"
SOURCE = "gov-ls-jobs"
PAGES = 10
ENTRY = re.compile(r'<a style="font-weight: 700" href="https://www\.gov\.ls/download/([^"/?#]+)/">(.*?)</a>', re.S)
VACANCY = re.compile(r"VACAN|\bPOSTS?\b|\bPOSITIONS?\b|\bADVERT|RECRUIT|INTERNSHIP")
NOT_A_POST = re.compile(r"\bR?EOI\b")
SAID = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-LS")


def page_url(n):
    return LIST if n == 1 else f"{LIST}?cp={n}"


def last_page(page):
    """The highest page the pager names; 1 when it names none."""
    return max([int(x) for x in re.findall(r'href="https://www\.gov\.ls/jobs/\?cp=(\d+)"', page)] or [1])


def title_of(raw):
    """The entry's title as a reader sees it: tags dropped, entities read, mathematical letters made plain."""
    return unicodedata.normalize("NFKC", text(raw))


def is_vacancy(title):
    """A title that names a vacancy, a post, a position, an advert, a recruitment or an internship, and is not an
    expression of interest (`EOI`, `REoI`: a consultancy call)."""
    up = title.upper()
    return bool(VACANCY.search(up)) and not NOT_A_POST.search(up)


def said_in(title):
    """`18/12/2026` in the title as `2026-12-18`; `None` without a date that exists."""
    m = SAID.search(title)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def published(page):
    """The `datePublished` of a circular's own page, as `YYYY-MM-DD`; `None` without one."""
    m = re.search(r'"datePublished":"(\d{4}-\d{2}-\d{2})', page or "")
    return m.group(1) if m else None


def entries(page):
    """`[(slug, title)]` of the page; `None` when it is not the list (no entry, or a cut body)."""
    if "</html>" not in page:
        return None
    found = [(slug, title_of(raw)) for slug, raw in ENTRY.findall(page)]
    return found or None


def row(slug, title, posted):
    return {"source": SOURCE, "country": "LS", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"https://{HOST}/download/{slug}/", "title": title, "employer": "Government of Lesotho",
            "posted": posted, "closes": None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "entries", "other", "opened", "broken", "repeated", "old", "asked", "undated",
                       "emitted"), 0)
    stop, last = "the page cap", 1
    for p in range(1, a.pages + 1):
        url = page_url(p)
        code, page = get(url)
        found = entries(page) if code == 200 else None
        if not found:
            if p == 1:
                READER.die(f"{url}: HTTP {code}, no circular read -- a misreading, not an empty list.")
            n["broken"] += 1
            stop = f"page {p}, which did not read"
            break
        n["pages"] += 1
        last = max(last, last_page(page))
        fresh = 0
        for slug, title in found:
            n["entries"] += 1
            if not is_vacancy(title):
                n["other"] += 1
                continue
            if slug in seen:
                n["repeated"] += 1
                continue
            seen.add(slug)
            posted = said_in(title)
            if not posted:
                n["opened"] += 1
                c, own = get(f"https://{HOST}/download/{slug}/")
                posted = published(own) if c == 200 else None
            r = row(slug, title, posted)
            if not posted or (today - datetime.date.fromisoformat(posted)).days <= a.max_age:
                fresh += 1
            why = _adverts.verdict(r, today, a.max_age)
            if why:
                n[why] += 1
                continue
            if not _adverts.wanted(title, a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["undated"] += not posted
            n["emitted"] += 1
            _adverts.emit(r)
        if p >= last:
            stop = f"page {p}, the last the pager names"
            break
        if not fresh:
            stop = f"page {p}, where every vacancy was published more than {a.max_age} days ago"
            break
    READER.note(f"{n['pages']} page(s) of {LIST} read, {n['entries']} entries; set aside: {n['other']} that are not a "
                f"post (expressions of interest, forms, consultations), {n['old']} published more than {a.max_age} "
                f"days ago" + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['opened']} circular page(s) opened for a date the title lacks; stopped at {stop}; "
                  f"{n['broken']} page(s) that do not read; **{n['emitted']} circular(s) emitted**, {n['undated']} "
                  f"without a date. One row is one circular: the posts and deadlines are in its PDF, not downloaded.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Government of Lesotho (Lesotho): the civil service's vacancy circulars.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the list, a page at a time")
    s.add_argument("--query", action="append", default=[],
                   help="emit only circulars whose title carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="a circular published more than N days ago is set aside, and a page of such circulars "
                        "ends the walk (60)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of ten ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
