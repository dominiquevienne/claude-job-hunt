#!/usr/bin/env python3
"""zentraljob.ch (Switzerland): the general board of Central Switzerland. Issue #2199.

  zentraljob.py list [--query "elektro"] [--max-ads N | --full]

**An advert can be listed and gone**: on 2026-12-10 the ten adverts of the list page were absent
from the sitemap, the two opened answered 410, and one address of the sitemap did too. So every
advert is opened before it is emitted, and those that answer 404 or 410 are counted.

Most adverts state no closing date: those are kept 60 days from their posting. The sitemap's
`lastmod` is not a date: 1 536 addresses of 1 880 carried the day it was read.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _sitemap

HOST = "www.zentraljob.ch"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/sitemap-vacancies.xml"
ADVERT = re.compile(r"https://www\.zentraljob\.ch/job/[^/?#]+/(\d+)")
MAX_ADS = 150

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("zentraljob", HOST, own=1.0)


def adverts(body):
    """`[(id, url)]` of the sitemap's adverts, each once."""
    out = {}
    for u in _sitemap.locs(body):
        m = ADVERT.fullmatch(u)
        if m:
            out.setdefault(m.group(1), u)
    return list(out.items())


def row(p, ident, url):
    return {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
            "title": _adverts.title_of(p), **_adverts.facts(p, "CH")}


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read -- a misreading, not an empty board.")
    _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads,
                  max_age=a.max_age, limit=a.limit, get=get, today=today)


def main(argv=None):
    p = argparse.ArgumentParser(description="zentraljob.ch (Switzerland): the general board of Central Switzerland.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "a page weighs about 170 kB")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
