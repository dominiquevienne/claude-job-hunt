#!/usr/bin/env python3
"""Universiti Brunei Darussalam, «Career Opportunities» (`ubd.edu.bn`, Brunei): the national university's academic
and non-academic posts. Issue #2678.

  ubd_bn.py list [--query "research"] [--max-ads N | --full]

The list page (`/about/career-opportunities/`) is filled by a script. The site's own sitemap index (declared in its
`robots.txt`) names `jb-job-sitemap.xml`, which holds the `/job/<slug>/` addresses: 7 on 2026-12-21. Each advert
page carries a `JobPosting` with its title, `datePosted` and `validThrough`, read by the shared `_adverts` reader.
One past its `validThrough` is set aside.

- **The key** is the WordPress post id the posting states (`identifier`: `…?post_type=jb-job&p=26888`), so an
  advert keeps its key when its address changes; the slug is used only when no id is stated.
- **The newest first**, by the sitemap's `lastmod`: the slugs carry no number to sort by.
- **The faculty or unit** the posting names as its `jobLocation.address` («Sultan Hassanal Bolkiah Institute of
  Education (SHBIE)») is a unit of the university, not a place: it goes to `tags`, and the place stays empty.
  When it names the university itself, it says nothing more than the employer and is dropped.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _sitemap

HOST = "ubd.edu.bn"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/jb-job-sitemap.xml"
ADVERT = re.compile(r"https://ubd\.edu\.bn/job/([a-z0-9-]+)/?")
ENTRY = re.compile(r"<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?", re.S)
POST_ID = re.compile(r"[?&](?:amp;)?(?:#038;)?p=(\d+)")
MAX_ADS = 60

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("ubd-bn", HOST, own=1.0, lang="en-BN")


def adverts(body):
    """`[(slug, url)]` of the sitemap's adverts, each once, the most recently modified first."""
    seen = {}
    for url, mod in ENTRY.findall(_sitemap._text(body)):
        m = ADVERT.fullmatch(url)
        if m and m.group(1) not in seen:
            seen[m.group(1)] = (mod or "", url)
    return [(slug, url) for slug, (_mod, url) in sorted(seen.items(), key=lambda kv: kv[1][0], reverse=True)]


def post_id(p):
    ident = p.get("identifier")
    value = ident.get("value") if isinstance(ident, dict) else ident
    m = POST_ID.search(str(value or ""))
    return m.group(1) if m else None


def row(p, slug, url):
    ident = post_id(p) or slug
    unit = p.get("jobLocation")
    unit = unit.get("address") if isinstance(unit, dict) else None
    unit = _adverts.text(unit) if isinstance(unit, str) else None
    out = {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
           "title": _adverts.title_of(p), **_adverts.facts(p, "BN")}
    out["tags"] = [unit] if unit and unit != out["employer"] else None     # «Universiti Brunei Darussalam» again: no unit
    return out


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no advert address read -- a misreading, not an empty board.")
    _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads,
                  max_age=a.max_age, limit=a.limit, get=get, today=today, ordered=True)


def main(argv=None):
    p = argparse.ArgumentParser(description="Universiti Brunei Darussalam (ubd.edu.bn): the university's posts.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then each advert")
    _adverts.options(s, MAX_ADS, "the sitemap held 7 on 2026-12-21")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
