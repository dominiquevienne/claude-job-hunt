#!/usr/bin/env python3
"""Connect Nonprofit Jobs (`connectjobs.ca`, Canada): the board of the Ontario Nonprofit Network. Issue #2224.

  connectjobs_ca.py list [--query "policy"] [--max-ads N | --full]

THE ROUTE: `job_listing-sitemap.xml`, then the `JobPosting` of each advert. The list page is filled by script.
Its `robots.txt` is Cloudflare's managed text: `ClaudeBot` is refused, `Claude-User` is not named, and the
signal `use=reference` is kept to: facts and the link, never the advert's text. No terms of use were found.

**`validThrough` is the day the listing leaves the site, not the closing date**: an advert whose page says
«Closes: Jan 10, 2027» carries 2027-03-07, another says «Until Filled» and carries 2027-01-26 (2026-12-10).
So `closes` is the page's own «Closes:» line or None, and a `validThrough` in the past still means closed.

The place is a region, as one string («All Ontario»): it leaves as `region`. The town, the pay and the
way to work are in the text of the advert, which is not emitted: open the link.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts
import _sitemap

HOST = "connectjobs.ca"
SITEMAP = f"https://{HOST}/job_listing-sitemap.xml"
ADVERT = re.compile(r"<loc>\s*(https://connectjobs\.ca/job/([^/<]+)/)\s*</loc>")
CLOSES = re.compile(r"Closes:\s*(?:<[^>]+>\s*)*([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4})")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MAX_ADS = 100

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("connectjobs_ca", HOST, own=2.0, lang="en-CA")


def adverts(body):
    """`[(id, address)]`, the last changed first: the sitemap is written oldest first."""
    return list(dict.fromkeys((i, u) for u, i in ADVERT.findall(body)))[::-1]


def closing(page):
    """The closing date the page writes, or None."""
    m = CLOSES.search(page or "")
    try:
        return datetime.date(int(m.group(3)), MONTHS.index(m.group(1)) + 1, int(m.group(2))).isoformat() if m else None
    except ValueError:
        return None


def row(p, ident, url, page, today):
    r = {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
         "title": _adverts.title_of(p), **_adverts.facts(p, "CA")}
    place = (p.get("jobLocation") or {}).get("address") if isinstance(p.get("jobLocation"), dict) else None
    if isinstance(place, str):
        r["region"] = _adverts.text(place) or None
    left = r["closes"] and r["closes"] < today.isoformat()
    r["closes"] = r["closes"] if left else closing(page)
    return r


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read ({_sitemap.count_says(body)}) -- a misreading, "
                   "not an empty board.")
    last = {}

    def keep(url):
        last["page"] = ""
        code, last["page"] = get(url)
        return code, last["page"]

    _adverts.walk(READER, found, lambda p, i, u: row(p, i, u, last["page"], today), queries=a.query,
                  max_ads=None if a.full else a.max_ads, max_age=a.max_age, limit=a.limit, get=keep, today=today, ordered=True)


def main(argv=None):
    p = argparse.ArgumentParser(description="Connect Nonprofit Jobs (Ontario, Canada).")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the adverts one by one")
    _adverts.options(s, MAX_ADS, "the board held 11 adverts on 2026-12-10")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
