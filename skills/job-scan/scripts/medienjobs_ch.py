#!/usr/bin/env python3
"""medienjobs.ch and ictjobs.ch (Switzerland): media and ICT jobs, one operator. Issues #2202, #2203.

  medienjobs_ch.py list [--site medienjobs|ictjobs] [--query "redaktor"] [--max-ads N | --full]

**OFF BY DEFAULT, each board on its own line.** Both sites' terms forbid copying «durch Programme
(Bots)» in writing (point 5, `shared/boards/medienjobs-ch.md` and `ictjobs-ch.md`): the script stops
before any request until the user writes `boards.<board>.terms_acknowledged: true` for the site asked,
and one line does not open the other site. The adapter was written from one reading of a few pages,
under the owner's decision of 2026-12-14 (Q56).

THE ROUTE: `post-sitemap.xml`, a WordPress sitemap whose addresses are the adverts
(`/<category>/<slug>/`), then each advert's `JobPosting`. On 2026-12-14 it held 128 addresses on
medienjobs.ch and 181 on ictjobs.ch. **A slug may carry an underscore** («sachbearbeiter_in-…»,
2026-12-14): a pattern of letters, digits and hyphens lost one advert in 128. The run opens the newest `lastmod` first. The rules ask for no
delay, so `--full` reads a whole site in a few minutes.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re
import urllib.parse

import _adverts
import _refusal
import _sitemap
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

SITES = {"medienjobs": "medienjobs.ch", "ictjobs": "ictjobs.ch"}
BOARD = {"medienjobs": "medienjobs-ch", "ictjobs": "ictjobs-ch"}
MAX_ADS = 40

ENTRY = re.compile(r"<loc>(?:<!\[CDATA\[)?(https://(medienjobs|ictjobs)\.ch/[a-z0-9-]+/([A-Za-z0-9_%.-]+)/)(?:\]\]>)?</loc>\s*"
                   r"(?:<lastmod>(?:<!\[CDATA\[)?([^<\]]*)(?:\]\]>)?</lastmod>)?")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "medienjobs-ch", "host": "medienjobs.ch", "by": "terms", "clause": "point 5: bots",
           "says": "Das Kopieren von Inhalten zur direkten oder indirekten Wiederverwendung von Hand oder durch Programme "
                   "(Bots) ist ohne ausdrückliche Genehmigung nicht erlaubt.",
           "means": "copying content for direct or indirect reuse, by hand or by programs (bots), is not allowed without "
                    "express permission; the operator may invoice lost subscription fees and technical costs, no sum named",
           "at": "https://medienjobs.ch/service/agb/", "read": "2026-12-13",
           "boards": {"medienjobs.ch": "medienjobs-ch", "ictjobs.ch": "ictjobs-ch"},
           "words": {
           "ictjobs.ch": {"at": "https://ictjobs.ch/service/agb/",
                          "says": "Das Kopieren von Inhalten zur direkten oder indirekten Wiederverwendung von Hand oder durch "
                                  "Programme („Bots“) ist ohne ausdrückliche Genehmigung nicht erlaubt."}}}

READERS = {k: _adverts.Reader(BOARD[k], h, own=1.0) for k, h in SITES.items()}


def gate(url):
    """The guard, under the board of the address: only the user's line turns its written «no», then the rules file."""
    host = urllib.parse.urlsplit(url).netloc
    _refusal.stop(REFUSED, host)
    reader = next((r for r in READERS.values() if r.host == host), None)
    if reader is None:
        print(f"ERROR: {url}: neither medienjobs.ch nor ictjobs.ch -- never sent", file=sys.stderr)
        sys.exit(_adverts.EXIT_REFUSED)
    return _adverts.Reader.gate(reader, url)


for _r in READERS.values():
    _r.gate = gate                 # every request of either reader passes here first


def adverts(body, site):
    """`[(slug, address)]` of one site's adverts, the newest `lastmod` first, each once."""
    seen = {}
    for url, s, slug, mod in ENTRY.findall(_sitemap._text(body)):
        if s == site:
            seen.setdefault(slug, (mod or "", url))
    return [(i, u) for i, (m, u) in sorted(seen.items(), key=lambda x: x[1][0], reverse=True)]


def cmd_list(a, get=None, today=None):
    reader = READERS[a.site]
    _refusal.stop(REFUSED, reader.host)          # before any request, the sitemap's included
    get = get or reader.get
    sitemap = f"https://{reader.host}/post-sitemap.xml"
    code, body = get(sitemap)
    found = adverts(body, a.site) if code == 200 else []
    if not found:
        reader.die(f"{sitemap}: HTTP {code}, no advert address read ({_sitemap.count_says(body)}) "
                   "-- a misreading, not an empty board.")

    def row(p, ident, url):
        return {"source": reader.source, "ledger_id": f"{reader.source}:{ident}", "id": ident, "url": url,
                "title": _adverts.title_of(p), **_adverts.facts(p, "CH")}

    _adverts.walk(reader, found, row, queries=a.query, max_ads=None if a.full else a.max_ads, max_age=a.max_age,
                  limit=a.limit, get=get, today=today, ordered=True)


def main(argv=None):
    p = argparse.ArgumentParser(description="medienjobs.ch and ictjobs.ch (Switzerland).")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    s.add_argument("--site", choices=sorted(SITES), default="medienjobs",
                   help="medienjobs.ch (default, #2202) or ictjobs.ch (#2203)")
    _adverts.options(s, MAX_ADS, "the newest by the sitemap's date")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
