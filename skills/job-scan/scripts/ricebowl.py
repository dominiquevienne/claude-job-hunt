#!/usr/bin/env python3
"""Ricebowl (`www.ricebowl.my`): a Malaysian national board of the AJobThing group. Issue #2172.

  ricebowl.py list [--query "barista"] [--pages 10] [--max-age 60] [--limit N]

**OFF BY DEFAULT.** The site's terms forbid scraping in writing (`shared/boards/ricebowl.md`, `REFUSED`):
the script stops before any request, and `checked_run.py` answers «off», until the user writes
`boards.ricebowl.terms_acknowledged: true`. The adapter was written from one reading of four requests
(2026-12-20 09:04:08–09:04:41Z), under the owner's decision of 2026-12-14 (Q56).

THE ROUTE is the list `/jobsearch/all-jobs?page=N`, 30 cards a page. Each card is a
`<mkrb-job-card>` element whose attributes carry the whole row: `job-id`, `href`, `job-title`,
`company`, `salary` («MYR2,600 - MYR2,800 Per Month», «Up to MYR1,700 Monthly», «Undisclosed»),
`job-types` and `locations` (JSON lists of labels), `posted-at` (milliseconds). No advert page is opened.

**The list is not in date order**: promoted cards (`priority="true"`) come first and the rest is
not sorted by day either, and `robots.txt` refuses `sortBy=`. A run reads `--pages` pages and keeps the
cards posted in the window; it cannot stop early on age.

It shares adverts with its sister Maukerja: never add the two. The stated total («374,032 jobs
results») is not a count of adverts. `robots.txt` refuses `/` to ClaudeBot by name; Claude-User falls
under `*`, which leaves `/jobsearch/` open.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re

import _adverts
import _refusal
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "www.ricebowl.my"
SOURCE = "ricebowl"
LIST = f"https://{HOST}/jobsearch/all-jobs"
PAGES = 10
PER = 30
CARD = re.compile(r"<mkrb-job-card ([^>]*)>")
ATTR = re.compile(r'([a-z][a-z-]*)="([^"]*)"')
JOB_ID = re.compile(r"^[A-Za-z0-9]{6,20}$")
HREF = re.compile(r"^/job/([A-Za-z0-9]{6,20})-[a-z0-9-]*$")
MONEY = re.compile(r"MYR\s?([\d,]+)")
MONTHLY = re.compile(r"(?i)\b(?:per month|monthly)\b")

REFUSED = {"board": "ricebowl", "host": "www.ricebowl.my", "by": "terms", "clause": "2. Use of the Platform",
           "says": "Scrape, crawl, or systematically extract data from the Platform without our prior written consent",
           "at": "https://www.ricebowl.my/terms-condition", "read": "2026-12-20"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-MY")


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def labels(raw):
    try:
        got = json.loads(raw or "[]")
    except ValueError:
        return None
    if not isinstance(got, list):
        return None
    return [text(x.get("label") or "") for x in got if isinstance(x, dict) and text(x.get("label") or "")]


def pay(said):
    """`(min, max)` in MYR a month; `(None, None)` when undisclosed or not monthly."""
    if not MONTHLY.search(said or ""):
        return None, None
    got = [int(x.replace(",", "")) for x in MONEY.findall(said)]
    if not got:
        return None, None
    if len(got) == 1:
        return (None, got[0]) if re.match(r"(?i)\s*up to", said) else (got[0], None)
    return got[0], got[1]


def row_of(attrs):
    """One advert, or `None` when the card lacks a usable id, address, title or day."""
    a = {k: html.unescape(v) for k, v in ATTR.findall(attrs)}
    ident, href, title = a.get("job-id", ""), a.get("href", ""), text(a.get("job-title") or "")
    m = HREF.match(href)
    ms = a.get("posted-at", "")
    if not JOB_ID.match(ident) or not m or m.group(1) != ident or not title or not ms.isdigit():
        return None
    places, kinds = labels(a.get("locations")), labels(a.get("job-types"))
    if places is None or kinds is None:
        return None
    low, high = pay(a.get("salary"))
    posted = datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone(datetime.timedelta(hours=8))).date()
    return {"source": SOURCE, "country": "SG" if "Singapore" in places else "MY", "ledger_id": f"{SOURCE}:{ident}",
            "id": ident, "url": f"https://{HOST}{href}", "title": title, "employer": text(a.get("company") or "") or None,
            "place": ", ".join(places) or None, "posted": posted.isoformat(), "closes": None,
            "employment_type": ", ".join(kinds) or None, "salary_min": low, "salary_max": high,
            "salary_currency": "MYR" if low or high else None, "salary_unit": "MONTH" if low or high else None,
            "tags": ["promoted"] if a.get("priority") == "true" else None}


def cmd_list(a, get=None, today=None):
    _refusal.stop(REFUSED)          # before any request, the rules file's included
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    since = (today - datetime.timedelta(days=a.max_age)).isoformat()
    seen = set()
    n = dict.fromkeys(("pages", "cards", "broken", "old", "repeated", "asked", "emitted"), 0)
    stop = "the page cap"
    for p in range(1, a.pages + 1):
        code, body = get(page_url(p))
        cards = CARD.findall(body) if code == 200 else []
        if not cards:
            if p == 1:
                READER.die(f"{page_url(1)}: HTTP {code}, no job card read -- a misreading, not an empty board.")
            if code != 200:
                n["broken"] += 1
            stop = f"page {p}, " + (f"HTTP {code}" if code != 200 else "which holds no card: the end of the list")
            break
        n["pages"] += 1
        for c in cards:
            n["cards"] += 1
            r = row_of(c)
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if r["posted"] < since:
                n["old"] += 1
                continue
            if not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['place'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
    READER.note(f"{n['pages']} page(s) of {PER} read, {n['cards']} card(s); stopped at {stop}; set aside: "
                f"{n['old']} posted before {since}, {n['repeated']} met twice"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) or page(s) that do not read; **{n['emitted']} advert(s) emitted** -- "
                  f"the list is not in date order, so older pages may still hold adverts of the window.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ricebowl (www.ricebowl.my), Malaysia: the cards of its list. "
                                            "OFF until boards.ricebowl.terms_acknowledged: true.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the adverts of the list, in the window")
    s.add_argument("--query", action="append", default=[],
                   help="emit only adverts whose title, employer or place carries these words; may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE, help="keep adverts of the last N days (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
