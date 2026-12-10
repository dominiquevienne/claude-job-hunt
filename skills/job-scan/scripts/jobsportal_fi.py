#!/usr/bin/env python3
"""Jobs Portal (`www.jobsportal.fi`, Finland): jobs in Finland for English speakers, many of them remote. Issue #2132.

  jobsportal_fi.py list [--query "engineer" --query "cleaner"] [--max-ads N | --full] [--max-age 60]

THE RULES, read 2026-12-10: the pager and every filter are refused (`/*?page=`, `/*?q=`...), the adverts and the declared sitemap
are not. The sitemap lists them all, so no refused address is needed. The site links no terms of use. 2 s between requests is ours.

THE ROUTE: the sitemap, then the newest adverts one by one, each with a `JobPosting`. An address carries the advert's title, and
the sitemap's `lastmod` is the advert's posting date (12 of 12 compared): those older than `--max-age` are not opened.

**`validThrough` is computed by the site, not written by the employer**: the posting date plus 45 days, or the day of the visit
plus 30, even on an advert of three months ago (12 of 12). Such a date is never emitted; any other is kept. An advert without a
date of its own is judged by its age.

**Many adverts are copied from remote-job boards** and the site says some «may have location restrictions not caught by our
filters». The country it states is Finland on all of them, «Remote (Europe)» included: `country` is left empty on a remote
advert, and `kind` says `Remote`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts

HOST = "www.jobsportal.fi"
SITEMAP = f"https://{HOST}/sitemap.xml"
ENTRY = re.compile(r"<url>(.*?)</url>", re.S)
ADVERT = re.compile(r"<loc>\s*(https://www\.jobsportal\.fi/jobs/(\d+)-[^<\s?]*)\s*</loc>")
STAMP = re.compile(r"<lastmod>\s*([^<]+)")
MAX_ADS = 60
FROM_POSTING, FROM_VISIT = 45, 30

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("jobsportal_fi", HOST, own=2.0, lang="en")


def adverts(body):
    """`[(id, url, day)]` of the sitemap's adverts, each once."""
    out = {}
    for entry in ENTRY.findall(body):
        m, when = ADVERT.search(entry), STAMP.search(entry)
        if m:
            out.setdefault(m.group(2), (m.group(2), m.group(1), _adverts.day(when.group(1)) if when else None))
    return list(out.values())


def row(p, ident, url, today):
    r = {**_adverts.facts(p, "FI"), "source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
         "title": _adverts.title_of(p)}
    posted, closes = _adverts.day(r["posted"]), _adverts.day(r["closes"])
    # One day of slack: the site counts the day of the visit on its own clock.
    if closes and (abs((closes - today).days - FROM_VISIT) <= 1 or posted and (closes - posted).days == FROM_POSTING):
        r["closes"] = None
    if p.get("jobLocationType") == "TELECOMMUTE":
        r.update(kind="Remote", country=None)
    return r


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read -- a misreading, not an empty board.")
    fresh = [(i, u) for i, u, d in found if not d or (today - d).days <= a.max_age]
    READER.note(f"{len(found)} advert(s) listed, {len(found) - len(fresh)} of them posted more than {a.max_age} days ago and not opened. "
                "The closing dates the site computes are not emitted.")
    _adverts.walk(READER, fresh, lambda p, i, u: row(p, i, u, today), queries=a.query, max_ads=None if a.full else a.max_ads,
                  max_age=a.max_age, limit=a.limit, get=get, today=today)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs Portal: jobs in Finland for English speakers.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "each advert costs one request, 2 s apart")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
