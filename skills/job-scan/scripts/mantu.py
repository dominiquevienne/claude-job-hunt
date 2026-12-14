#!/usr/bin/env python3
"""Mantu (`careers.mantu.com`, worldwide): the careers site of one group, Amaris and its other brands. Issue #2349.

  mantu.py list [--query "developer"] [--max-ads N | --full]

**OFF BY DEFAULT.** The site's terms forbid «Crawling or scraping data» in writing (`shared/boards/mantu.md`,
`REFUSED`): the script stops before any request, and `checked_run.py` answers «off», until the user writes
`boards.mantu.terms_acknowledged: true`. The adapter was written from one reading of five pages on 2026-12-14,
under the owner's decision of that day (Q56).

THE ROUTE: `sitemap.xml`, the one `robots.txt` declares, then the `JobPosting` of each advert. The search
(`/jobs?…`, `/jobs/results`) is refused by `robots.txt` and is never asked. The sitemap gives no `lastmod`, so
the newest adverts are taken by their id: on 2026-12-14, ids 46068 and 46092 were posted that day and 45221 on
2026-12-01. A run opens the newest `MAX_ADS` and its last line says how many it did not open.

The employer is the brand that hires (Amaris, Mantu, …), as the `JobPosting` names it. The country is the
`JobPosting`'s ISO code, advert by advert. The advert's text is not emitted (`_adverts`).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _refusal
import _sitemap
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "careers.mantu.com"
SITEMAP = f"https://{HOST}/sitemap.xml"
ENTRY = re.compile(r"<loc>\s*(https://careers\.mantu\.com/brands/([a-z0-9-]+)/jobs/[a-z0-9-]*?-([0-9]+))\s*</loc>")
MAX_ADS = 30

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("mantu", HOST, own=2.0, lang="en")

REFUSED = {"board": "mantu", "host": "careers.mantu.com", "by": "terms", "clause": "«Obligations of the user»",
           "says": "Crawling or scraping data",
           "note": "the terms set no sum, but the same section says that the user «will cover all our losses and costs "
                   "resulting from the breach of this clause»",
           "at": "https://careers.mantu.com/terms-of-service", "read": "2026-12-11"}


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def adverts(body):
    """`[(id, address)]` of the adverts, each once; the walk puts the highest id first."""
    seen = {}
    for url, _brand, ident in ENTRY.findall(_sitemap._text(body)):
        seen.setdefault(ident, url)
    return list(seen.items())


def cmd_list(a, get=None, today=None):
    _refusal.stop(REFUSED)          # before any request, the sitemap's included
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read ({_sitemap.count_says(body)}) "
                   "-- a misreading, not an empty board.")

    def row(p, ident, url):
        return {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
                "title": _adverts.title_of(p), **_adverts.facts(p, None)}

    _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads,
                  max_age=a.max_age, limit=a.limit, get=get, today=today)


def main(argv=None):
    p = argparse.ArgumentParser(description="Mantu (worldwide): the posts of Amaris and the group's other brands.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "2 s between two requests, our own pace: the rules set none")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
