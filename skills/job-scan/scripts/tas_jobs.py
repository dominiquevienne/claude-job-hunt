#!/usr/bin/env python3
"""Tasmanian State Service Careers (`careers.jobs.tas.gov.au`): the jobs of Tasmania's public service. Issue #2562.

  tas_jobs.py list [--query "nurse"] [--pages 20] [--limit N]

THE SITE: `www.jobs.tas.gov.au` sends its search to PageUp «career pages», served on the government's own
host `careers.jobs.tas.gov.au` (and on `dpac-external.careerpages.rec-marketing.dc2.pageuppeople.com`, the
same application). Its rules refuse `/jobs/search?query=` and set `Crawl-delay: 5`.

THE ROUTE is the list without a query, `/jobs/search?page=<n>`, 30 jobs a page, to the stated count
(«Displaying 1 - 30 of 158 in total» on 2026-12-20) -- read by `_careerpages.py`, which WA shares. `--query`
is never sent: it keeps the jobs whose title, agency or category carry its words.

THE RECORD is the card: title, agency, employment type, location(s), categories, the award and level («Pay
scale»), the closing time («Closing at: 6 Jan 2027 - 11:55pm AEDT») and the salary, emitted only as a yearly
range («$131,122 to $138,984 per annum», «… pro rata, per annum»). **A card carries no posted day**: a job is
set aside only when its closing day has passed. The site's band («$120k - $149k») is not emitted. No job page
is opened; the address is `/jobs/<slug>`, and the slug is the id.

THE TERMS (`www.tas.gov.au/codi`, the site's footer, read in a tab on 2026-12-20): a licence to reproduce «for
non-commercial purposes only»; no clause on automation.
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
from _careerpages import closing, page_url as _page_url, total_of  # noqa: F401  (the tests read them here)
from _robots import allowed as robots_allowed  # noqa: F401  (the reader's guard asks it)

HOST = "careers.jobs.tas.gov.au"
SOURCE = "tas_jobs"
LIST = f"https://{HOST}/jobs/search"
PAGES = 20
PER = 30
CARD = _careerpages.CARD
LINK = _careerpages.link(HOST)
MONEY = re.compile(r"^\$([\d,]+) to \$([\d,]+)(?: pro rata,)? per annum$")
YEARLY = 10000

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AU")


def page_url(n):
    return _page_url(LIST, n)


def pay(said):
    """`(min, max)` in dollars a year, or `(None, None)`."""
    m = MONEY.match(said or "")
    if not m:
        return None, None
    low, high = (int(x.replace(",", "")) for x in m.groups())
    return (low, high) if YEARLY <= low <= high else (None, None)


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
    low, high = pay(one("Salary"))
    places = list(dict.fromkeys(facts.get("Location") or []))
    cats = list(dict.fromkeys(facts.get("Category") or []))
    tags = [x for x in [one("Pay scale")] + cats[1:] if x]
    return {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"https://{HOST}/jobs/{slug}", "title": title, "employer": one("Agencies"),
            "place": ", ".join(places) or None, "region": "Tasmania", "posted": None, "closes": closes,
            "employment_type": one("Employment type"), "field": cats[0] if cats else None,
            "salary_min": low, "salary_max": high, "salary_currency": "AUD" if low else None,
            "salary_unit": "YEAR" if low else None, "tags": tags or None}


def cmd_list(a, get=None, today=None):
    _careerpages.walk(a, get or READER.get, today or datetime.date.today(), READER, LIST, PER, row_of, HOST)


def main(argv=None):
    p = argparse.ArgumentParser(description="Tasmanian State Service Careers (careers.jobs.tas.gov.au), Australia: "
                                            "the jobs of Tasmania's public service, read through the site's own list.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of the list")
    s.add_argument("--query", action="append", default=[],
                   help="keep only jobs whose title, agency or category carry these words (never sent to the site, "
                        "whose rules refuse its query); may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
