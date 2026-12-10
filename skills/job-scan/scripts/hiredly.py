#!/usr/bin/env python3
"""Hiredly (`my.hiredly.com`, Malaysia): a private board. Issue #2173.

  hiredly.py list [--query "human resource"] [--max-ads N | --full]

THE ROUTE: `sitemap-jobs.xml`, then the `JobPosting` of each advert, which gives the posting and
closing dates, the pay and the town. The list page is empty in the HTML.

**The sitemap keeps closed adverts** and its `lastmod` is the time it was made: the closing date on
the page decides. Seven adverts read across it on 2026-12-10 ran roughly from the newest to the
oldest, so it is read in its own order.

`jobLocationType` holds a town there, not «TELECOMMUTE»: it is not read.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _sitemap

HOST = "my.hiredly.com"
SITEMAP = f"https://{HOST}/sitemap-jobs.xml"
ADVERT = re.compile(r"<loc>(https://my\.hiredly\.com/jobs/jobs-malaysia-([^/<]+))</loc>")
MAX_ADS = 100

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("hiredly", HOST, own=1.5, lang="en-GB")


def adverts(body):
    """`[(id, address)]`, in the order of the sitemap."""
    return list(dict.fromkeys((i, u) for u, i in ADVERT.findall(body)))


def row(p, ident, url):
    return {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
            "title": _adverts.title_of(p), **_adverts.facts(p, "MY")}


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read ({_sitemap.count_says(body)}) -- a misreading, "
                   "not an empty board.")
    _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads, max_age=a.max_age,
                  limit=a.limit, get=get, today=today, ordered=True)


def main(argv=None):
    p = argparse.ArgumentParser(description="Hiredly (Malaysia).")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "a page weighs about 110 kB")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
