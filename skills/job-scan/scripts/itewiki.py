#!/usr/bin/env python3
"""ite wiki, työpaikat (`www.itewiki.fi`, Finland): IT jobs in a directory of IT companies. Issue #2131.

  itewiki.py list [--query "developer" --query "kehittaja"] [--max-ads N | --full]

THE ROUTE: the declared `write/sitemaps/jobs.xml`, then the `JobPosting` of each advert under
`/rekryilmoitus/`. The rules refuse the lists (`/list/`, `/job/`, `/search/`, `/haku/`) to
everyone, and no list is ever asked for; the advert pages and the sitemap are permitted, and the
site declares the sitemap itself.

**The sitemap is not a list of open jobs.** It held 2 503 addresses on 2026-12-18, from 2026-12-14
back to 2017, with no `lastmod`, the newest first. A run opens the first `MAX_ADS`, keeps the
open ones (a `validThrough` not past, or a `datePosted` within `--max-age` days), and its last
line says how many it did not open.

**The town is not in the `JobPosting`** (`addressCountry` only). The page states it in its
«Sijainti» row, and the row carries it as `place`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
import re

import _adverts
import _sitemap

HOST = "www.itewiki.fi"
SITEMAP = f"https://{HOST}/write/sitemaps/jobs.xml"
ADVERT = re.compile(r"https://www\.itewiki\.fi/rekryilmoitus/([A-Za-z0-9_%.-]+)")
# The advert's own table, not the sidebar's other adverts (`<b>Sijainti:</b>` in a `<p>`).
TOWN = re.compile(r"<td>\s*Sijainti:\s*</td>\s*<td>\s*([^<]*?)\s*</td>")
MAX_ADS = 30

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("itewiki", HOST, own=1.0, lang="fi-FI")


def adverts(body):
    """`[(slug, address)]` of the sitemap's adverts, in the sitemap's order (the newest first), each once."""
    out = {}
    for u in _sitemap.locs(body):
        m = ADVERT.fullmatch(u.strip())
        if m:
            out.setdefault(m.group(1), u.strip())
    return list(out.items())


def town_of(page):
    """The town of the page's own «Sijainti» row, or `None`."""
    m = TOWN.search(page or "")
    return html.unescape(m.group(1)).strip() or None if m else None


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read ({_sitemap.count_says(body)}) "
                   "-- a misreading, not an empty board.")
    last = {}

    def fetch(url):
        last["page"] = None
        c, page = get(url)
        last["page"] = page
        return c, page

    def row(p, ident, url):
        out = {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
               "title": _adverts.title_of(p), **_adverts.facts(p, "FI")}
        out["place"] = out["place"] or town_of(last.get("page"))
        return out

    _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads,
                  max_age=a.max_age, limit=a.limit, get=fetch, today=today, ordered=True)


def main(argv=None):
    p = argparse.ArgumentParser(description="ite wiki (Finland): IT jobs.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "the sitemap reaches back to 2017, the newest first")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
