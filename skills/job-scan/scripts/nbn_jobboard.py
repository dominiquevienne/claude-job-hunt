#!/usr/bin/env python3
"""Nefesh B'Nefesh Job Board (`www.nbn.org.il/jobboard/`, Israel): English-language jobs across
Israel, «Over 1,000 jobs from over 280 companies». Issue #2502.

  nbn_jobboard.py list [--query "nurse"] [--max-age 60] [--pages 40] [--limit N]

THE ROUTE is the board's own job feed (WP Job Manager): `GET /jobboard/?feed=job_feed`, then
`&paged=N`, ten jobs a page, newest first. Each `<item>` carries the title, `/jobboard/job/<slug>/`,
`pubDate`, and the plugin's own fields `job_listing:company`, `job_listing:location` and
`job_listing:job_type` (any may be missing: 9 of 10 had a company and a location on 2026-12-19).
Measured on 2026-12-19: page 1 held 12-17, page 2 held 12-16 to 12-15 -- about seven jobs a day.
No job page is opened, and the description in the feed is never emitted. A job published with an
empty `<title>` (one of 319 on 2026-12-19, `/jobboard/job/100040436/`) is counted apart, not as a
misreading.

**The walk stops** at the first page whose every job was published more than `--max-age` days
ago, at a page with no item (the end of the feed), or after `--pages`. The feed states no closing
date: a job is set aside once published more than `--max-age` days ago.

`robots.txt` refuses only old news archives to `*`, and names `ClaudeBot` with `Allow: /`; the
site's one legal text (its privacy policy, which «Legal disclaimer» also leads to) says nothing of
automated access.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import email.utils
import re

import _adverts
from _adverts import text

HOST = "www.nbn.org.il"
FEED = f"https://{HOST}/jobboard/?feed=job_feed"
SOURCE = "nbn-jobboard"
PAGES = 40
ITEM = re.compile(r"<item>(.*?)</item>", re.S)
LINK = re.compile(r"<link>\s*https://www\.nbn\.org\.il/jobboard/job/([^/<?#]+)/\s*</link>")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-IL")


def page_url(n):
    return FEED if n == 1 else f"{FEED}&paged={n}"


def field(item, tag):
    """The text of `<tag>` in the item, CDATA unwrapped; `None` when absent or empty."""
    m = re.search(rf"<{re.escape(tag)}>(.*?)</{re.escape(tag)}>", item, re.S)
    if not m:
        return None
    raw = re.sub(r"^\s*<!\[CDATA\[(.*)\]\]>\s*$", r"\1", m.group(1), flags=re.S)
    return text(raw) or None


def day_of(said):
    """`Thu, 17 Dec 2026 19:44:23 +0000` as `2026-12-17`; `None` when it does not parse."""
    try:
        return email.utils.parsedate_to_datetime(said).date().isoformat()
    except (TypeError, ValueError, IndexError):
        return None


def items(feed):
    """The feed's items; `None` when the body is not a whole RSS document."""
    if "</rss>" not in feed or "<channel>" not in feed:
        return None
    return ITEM.findall(feed)


def row_of(item):
    """One job, or `None` when the item names no `/jobboard/job/` address or no title."""
    link, title = LINK.search(item), field(item, "title")
    if not link or not title:
        return None
    slug = link.group(1)
    return {"source": SOURCE, "country": "IL", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"https://{HOST}/jobboard/job/{slug}/", "title": title,
            "employer": field(item, "job_listing:company"), "place": field(item, "job_listing:location"),
            "employment_type": field(item, "job_listing:job_type"), "posted": day_of(field(item, "pubDate")),
            "closes": None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "items", "untitled", "broken", "repeated", "old", "asked", "undated", "emitted"), 0)
    stop = "the page cap"
    for p in range(1, a.pages + 1):
        url = page_url(p)
        code, feed = get(url)
        found = items(feed) if code == 200 else None
        if found is None or (p == 1 and not found):
            if p == 1:
                READER.die(f"{url}: HTTP {code}, no job read -- a misreading, not an empty board.")
            n["broken"] += 1
            stop = f"page {p}, which did not read"
            break
        if not found:
            stop = f"page {p}, which holds no job: the end of the feed"
            break
        n["pages"] += 1
        fresh = 0
        for item in found:
            n["items"] += 1
            r = row_of(item)
            if r is None:
                if LINK.search(item):
                    n["untitled"] += 1
                    continue
                n["broken"] += 1
                said = re.search(r"<link>\s*(.*?)\s*</link>", item, re.S)
                READER.note(f"page {p}: an item that does not read as a job, <link> {said.group(1)[:120] if said else 'absent'!r}")
                continue
            if not r["posted"] or (today - datetime.date.fromisoformat(r["posted"])).days <= a.max_age:
                fresh += 1
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            why = _adverts.verdict(r, today, a.max_age)
            if why:
                n[why] += 1
                continue
            if not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['place'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["undated"] += not r["posted"]
            n["emitted"] += 1
            _adverts.emit(r)
        if not fresh:
            stop = f"page {p}, where every job was published more than {a.max_age} days ago"
            break
    READER.note(f"{n['pages']} page(s) of {FEED} read, {n['items']} job(s), {len(seen)} distinct; stopped at {stop}; "
                f"set aside: {n['old']} published more than {a.max_age} days ago, {n['untitled']} published with an empty title"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} job(s) or page(s) that do not read; **{n['emitted']} emitted**, "
                  f"{n['undated']} without a date. No job page was opened.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Nefesh B'Nefesh Job Board (Israel): the board's job feed, newest first.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the feed, a page at a time")
    s.add_argument("--query", action="append", default=[],
                   help="emit only jobs whose title, company or place carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="a job published more than N days ago is set aside, and a page of such jobs ends the walk (60)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of ten ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
