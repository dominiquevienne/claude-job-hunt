#!/usr/bin/env python3
"""sozjobs.ch (Switzerland): social work and care jobs. Issue #2200.

  sozjobs_ch.py list [--query "sozialpaedagog" --query "jugendarbeit"] [--max-ads N | --full]

**The host asks for 100 s between two requests, and it is obeyed**: the 1 078 adverts of its
sitemap would take more than a day. So a run opens FIVE adverts, about ten minutes, and the run
line says that it is a sample. Give `--query` with the user's words: the sitemap is read once
and its addresses carry the titles.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _sitemap

HOST = "www.sozjobs.ch"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/jobOffer.xml"
ADVERT = re.compile(r"https://www\.sozjobs\.ch/job/[^/?#]+/(J\d+)")
MAX_ADS = 5

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("sozjobs-ch", HOST, own=1.0)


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
    p = argparse.ArgumentParser(description="sozjobs.ch (Switzerland): social work and care jobs.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "the host asks for 100 s between two requests")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
