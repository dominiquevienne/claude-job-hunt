#!/usr/bin/env python3
"""Dealls (`dealls.com`, Indonesia): a board that also sells mentoring. Issue #2171.

  dealls.py list [--query marketing] [--max-ads N | --full]

THE ROUTE: `sitemap-dynamic.xml`, then the `JobPosting` of each advert. The English addresses
(`/en/loker/`) are the same adverts: only `/loker/<title>~<employer>` is read.

**THE SITEMAP IS WRITTEN OLDEST FIRST**, with no date: its first advert was posted in April 2022,
its last on 2026-12-09. So it is read from its end.

**NO CLOSING DATE**, and adverts stay for years: one posted more than 60 days ago is set aside.
A closed one still in the sitemap says «Lowongan ini sudah ditutup» and has lost its `JobPosting`: it is counted as closed.
The sitemap is not complete: none of the 18 adverts of the home page was in it on 2026-12-10.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _sitemap

HOST = "dealls.com"
SITEMAP = f"https://{HOST}/sitemap-dynamic.xml"
ADVERT = re.compile(r"<loc>(https://dealls\.com/loker/([^/<~]+~[^/<]+))</loc>")
MAX_ADS = 100

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("dealls", HOST, own=1.5, lang="id-ID")


def adverts(body):
    """`[(id, address)]`, the last written first: the sitemap runs oldest first."""
    return list(dict.fromkeys((i, u) for u, i in reversed(ADVERT.findall(body))))


def row(p, ident, url):
    return {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
            "title": _adverts.title_of(p), **_adverts.facts(p, "ID")}


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read ({_sitemap.count_says(body)}) -- a misreading, "
                   "not an empty board.")
    _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads, max_age=a.max_age,
                  limit=a.limit, get=get, today=today, ordered=True,
                  closed_text="Lowongan ini sudah ditutup")


def main(argv=None):
    p = argparse.ArgumentParser(description="Dealls (Indonesia).")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "a page weighs about 190 kB")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
