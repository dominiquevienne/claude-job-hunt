#!/usr/bin/env python3
"""publicjobs.ch (Switzerland): public-sector, hospital, school and social jobs. Issue #2198.

  publicjobs_ch.py list [--query "pflege"] [--max-ads N | --full]

The board writes no pager: its list carries 24 adverts of 1 741 (2026-12-10). So the route is
the declared sitemap, then each advert's `JobPosting`, which states its dates.

**A page weighs about 600 kB**, so a run opens the 100 newest adverts unless told otherwise, and
says how many it left. `--query` reads the addresses, which carry the title, the canton and the
field. The sitemap's `lastmod` is not a publication date: 1 750 addresses share three days.

The page names the person to apply to, with e-mail and telephone: never emitted, declared.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _sitemap

HOST = "publicjobs.ch"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/sitemap.xml"
ADVERT = re.compile(r"https://publicjobs\.ch/(?:fr/)?jobs/[^/]+/[^/]+/(\d+)-[^/?#]+")
MAX_ADS = 100

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("publicjobs-ch", HOST, own=1.0)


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
    p = argparse.ArgumentParser(description="publicjobs.ch (Switzerland): public-sector, hospital, school and social jobs.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "a page weighs about 600 kB")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
