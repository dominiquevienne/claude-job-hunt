#!/usr/bin/env python3
"""HSE jobs (`about.hse.ie/jobs/job-search/`, Ireland): the Health Service Executive's job search, the State's
largest employer, which also carries the adverts of the bodies it funds. Issue #2655.

  hse_ie.py list [--query "nurse"] [--pages 25] [--limit N]

THE ROUTE is the list itself, newest first: `/jobs/job-search/?page=N` from 1, ten a page, under a line
«Showing 1 to 10 of 180 results» (2026-12-21) whose total ends the walk. The walk also stops at the page cap
or at a page with no item.

AN ITEM gives its title (which carries the competition's reference), «Category: …», «County: …» and «Date
posted» (`<time dateTime>`). No employer is emitted: an advert may be placed on behalf of a body the HSE
funds («This job is not with the HSE»), which only the advert page says. The list holds open competitions only; it states no closing date, which the advert
page does, so none is emitted. No advert page is opened: it also names the recruiters and their addresses.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
from _adverts import text

HOST = "about.hse.ie"
SOURCE = "hse-ie"
LIST = f"https://{HOST}/jobs/job-search/"
PAGES = 25
SLUG = r"([a-z0-9À-ɏ][a-z0-9À-ɏ-]{0,300})"
ITEM = re.compile(r'(?s)<li class="hse-listing__item[^"]*" data-testid="hse-listing__item">(.*?)</article></li>')
LINK = re.compile(r'data-testid="hse-listing__link" href="/jobs/job-search/' + SLUG + r'/">(.*?)</a>')
CATEGORY = re.compile(r'<p class="[^"]*">Category: ([^<]{1,120})</p>')
COUNTY = re.compile(r'<p class="[^"]*">County: ([^<]{1,300})</p>')
POSTED = re.compile(r'data-testid="hse-publication-date-updated">.{0,80}?<time dateTime="(\d{4}-\d{2}-\d{2})T')
TOTAL = re.compile(r'Showing (\d{1,6}) to (\d{1,6}) of (\d{1,6}) results')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-IE")


def page_url(n):
    return f"{LIST}?page={n}"


def items(page):
    """`[row]` of one page; an item that does not read is `None`, so it is counted."""
    out = []
    for block in ITEM.findall(page):
        m = LINK.search(block)
        title = text(m.group(2)) if m else ""
        if not m or not title:
            out.append(None)
            continue
        slug = m.group(1)
        cat, county, posted = CATEGORY.search(block), COUNTY.search(block), POSTED.search(block)
        out.append({"source": SOURCE, "country": "IE", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
                    "url": f"{LIST}{slug}/", "title": title, "employer": None,
                    "place": text(county.group(1)) if county else None,
                    "tags": [text(cat.group(1))] if cat else None,
                    "posted": iso(posted.group(1) if posted else None)})
    return out


def iso(s):
    d = _adverts.day(s)
    return d.isoformat() if d else None


def total(page):
    m = TOTAL.search(page)
    return int(m.group(3)) if m else None


def cmd_list(a, get=None):
    get = get or READER.get
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    n = dict.fromkeys(("pages", "read", "broken", "repeated", "asked", "emitted"), 0)
    seen, stated, stop = set(), None, "the page cap"
    for p in range(1, a.pages + 1):
        code, page = get(page_url(p))
        found = items(page) if code == 200 else []
        if p == 1:
            stated = total(page) if code == 200 else None
            if not found or stated is None:
                READER.die(f"{page_url(1)}: HTTP {code}, no item or no total read -- a misreading, not an empty board.")
        if code != 200:
            n["broken"] += 1
            stop = f"page {p}, HTTP {code}"
            break
        if not found:
            stop = f"page {p}, which holds no item"
            break
        n["pages"] += 1
        for r in found:
            n["read"] += 1
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if not _adverts.wanted(" ".join(filter(None, (r["title"], r["place"], *(r["tags"] or ())))), a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if n["read"] >= stated:
            stop = f"the stated total, {stated}"
            break
    READER.note(f"{n['pages']} page(s) read, {n['read']} item(s) of the {stated} the board states; stopped at {stop}; "
                f"{n['repeated']} met twice" + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} item(s) or page(s) that do not read; **{n['emitted']} job(s) emitted**.")
    if n["broken"] or (n["read"] < stated and not stop.startswith("the page cap")):
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="HSE jobs (about.hse.ie), Ireland's health service, newest first.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the open competitions")
    s.add_argument("--query", action="append", default=[],
                   help="emit only jobs whose title, county or category carries these words; may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of ten ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
