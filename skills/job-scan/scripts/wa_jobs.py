#!/usr/bin/env python3
"""WA Government Jobs (`search.jobs.wa.gov.au`): the job search of the WA Jobs and Workforce Hub, Western
Australia's public sector. Issue #2555.

  wa_jobs.py list [--query "nurse"] [--pages 40] [--limit N]

**OFF BY DEFAULT.** The hub (`jobs.wa.gov.au`) links the WA Government's terms of use, which forbid automation
and AI in writing (`shared/boards/wa-jobs.md`, `REFUSED`): the script stops before any request, and
`checked_run.py` answers «off», until the user writes `boards.wa-jobs.terms_acknowledged: true`. The adapter
was written from one reading under the owner's decision of 2026-12-14 (Q56): both `robots.txt`, the hub's root,
the terms, the search's root, its sitemap and the first page of its list.

THE ROUTE is the list without a query, `/jobs/search?page=<n>`, 20 jobs a page, the pager counting from 1.
The header states the whole count («Displaying 1 - 20 of 583 in total»); a pass reads to it. `robots.txt`
refuses `/jobs/search?query=`, so **`--query` is never sent to the site**: it keeps the jobs whose title,
department or occupation carry its words. `Crawl-delay: 5` binds the cadence (the reader honours it).

THE RECORD is the card: title, department, employment type(s), level, branch, the salary band, the place,
the occupation and the closing time («Closing at: Jan 1 2027 - 16:00 AWST»). **A card carries no posted
day**: a job is set aside only when its closing day has passed. The salary is a band of the site's filter
(«From $90,000», «Over $160,000»): its floor is emitted as `salary_min`, never a maximum. No job page is
opened; the address is `/jobs/<slug>`, and the slug is the id.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts
import _careerpages
import _refusal
from _careerpages import closing, page_url as _page_url, total_of  # noqa: F401  (the tests read them here)
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "search.jobs.wa.gov.au"
SOURCE = "wa_jobs"
LIST = f"https://{HOST}/jobs/search"
PAGES = 40
PER = 20
CARD = _careerpages.CARD
LINK = _careerpages.link(HOST)
BAND = re.compile(r"^(?:From|Over) \$([\d,]+)$")
YEARLY = 10000

REFUSED = {"board": "wa-jobs", "host": "search.jobs.wa.gov.au", "by": "terms", "clause": "Using the WA.gov.au website in the right way",
           "says": "no automation: not access or use the WA.gov.au website or Other Government Services using automated "
                   "means (whether or not including the use of bots or artificial intelligence)",
           "at": "https://www.wa.gov.au/terms-of-use", "read": "2026-12-20"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AU")


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def page_url(n):
    return _page_url(LIST, n)


def band(said):
    m = BAND.match(said or "")
    n = int(m.group(1).replace(",", "")) if m else 0
    return n if n >= YEARLY else None


def row_of(card):
    """One job, or `None` when the card lacks its address, title or closing day."""
    m = LINK.search(card)
    if not m:
        return None
    slug = m.group(1)
    title = _careerpages.title_of(m)
    facts = _careerpages.facts(card)

    def one(k):
        return (facts.get(k) or [None])[0]
    closes = closing(one(""))
    if not title or not closes:
        return None
    low = band(one("Salary range"))
    kinds = facts.get("Employment type") or []
    tags = [x for x in (one("Level"), one("Specified calling level"), one("Branch")) if x]
    return {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"https://{HOST}/jobs/{slug}", "title": title, "employer": one("Department"),
            "place": one("Location Description"), "region": "Western Australia", "posted": None, "closes": closes,
            "employment_type": ", ".join(dict.fromkeys(kinds)) or None, "field": one("Occupation"),
            "salary_min": low, "salary_max": None, "salary_currency": "AUD" if low else None,
            "salary_unit": "YEAR" if low else None, "tags": tags or None}


def cmd_list(a, get=None, today=None):
    _refusal.stop(REFUSED)          # before any request, the rules file's included
    _careerpages.walk(a, get or READER.get, today or datetime.date.today(), READER, LIST, PER, row_of, HOST)


def main(argv=None):
    p = argparse.ArgumentParser(description="WA Government Jobs (search.jobs.wa.gov.au), Australia: the jobs of the "
                                            "Western Australian public sector, read through the site's own list. "
                                            "OFF until boards.wa-jobs.terms_acknowledged: true.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of the list")
    s.add_argument("--query", action="append", default=[],
                   help="keep only jobs whose title, department or occupation carry these words (never sent to the "
                        "site, whose rules refuse its query); may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
