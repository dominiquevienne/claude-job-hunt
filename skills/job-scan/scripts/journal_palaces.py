#!/usr/bin/env python3
"""Le Journal des Palaces (`www.journaldespalaces.com`, France): luxury-hotel jobs. Issue #2182.

  journal_palaces.py list [--max-age 60] [--limit N]

THE ROUTE is the board's own RSS feed, written on its career pages: `/carriere/feed/rss.xml`. One
request gave 2 086 distinct offers on 2026-12-10, while the career page stated 2 167 and its
list by date showed 99. Each item carries the title, contract, employer, town, country, address
and posting date. No offer page is opened, and the feed carries no contact.

NO CLOSING DATE is in the feed, and the one on the offer page is not credible (2028 on an offer of
December 2026). An offer posted more than `--max-age` days ago is counted and not emitted.

THE WITNESS is the total the career page states, read in a second request.

`robots.txt` refuses `ClaudeBot` by name and leaves `Claude-User`, under which we ask, to `*`.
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

HOST = "www.journaldespalaces.com"
FEED = f"https://{HOST}/carriere/feed/rss.xml"
PAGE = f"https://{HOST}/carriere/rechercher-des-offres-hotels.html"
SOURCE = "journal-des-palaces"

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="fr-FR")


def item(body):
    """One offer of the feed, or `None` when it names no offer address or no title."""
    def tag(name):
        m = re.search(rf"<{name}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{name}>", body, re.S)
        return text(m.group(1)) or None if m else None

    url = tag("link") or ""
    m = re.fullmatch(r"https://www\.journaldespalaces\.com/carriere/offre-(\d+)-[^?#]*\.html", url)
    title, employer = tag("title"), tag("society")
    if not m or not title:
        return None
    lead = f"{employer} recrute "                       # «<employer> recrute <title>»
    title = title[len(lead):] if employer and title.startswith(lead) else title
    try:
        posted = email.utils.parsedate_to_datetime(tag("pubDate") or "").date().isoformat()
    except (TypeError, ValueError):
        posted = None
    kind = tag("contract-type")
    return {"source": SOURCE, "country": _adverts.country_code(tag("country-name")), "ledger_id": f"{SOURCE}:{m.group(1)}",
            "id": m.group(1), "url": url, "title": title, "employer": employer, "place": tag("locality"),
            "kind": kind, "posted": posted, "training": bool(re.search(r"(?i)stage|alternance|apprenti", kind or ""))}


def stated(page):
    m = re.search(r"([\d.\s]+)\s*offres à pourvoir", text(page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    code, body = get(FEED)
    items = re.findall(r"<item>(.*?)</item>", body, re.S) if code == 200 else []
    if not items:
        READER.die(f"{FEED}: HTTP {code}, no offer read -- a misreading, not an empty board.")
    page_code, page = get(PAGE)
    total = stated(page) if page_code == 200 else None
    seen = set()
    broken = old = undated = training = emitted = 0
    for body in items:
        r = item(body)
        if r is None:
            broken += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if _adverts.verdict(r, today, a.max_age):
            old += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        undated += not r["posted"]
        training += r["training"] or bool(_adverts.TRAINING.search(r["title"]))
        emitted += 1
        _adverts.emit(r)
    READER.note(f"{len(seen)} distinct offers in the feed; "
                + (f"the career page states {total}" if total is not None else f"the career page's total could not be read (HTTP {page_code})")
                + f"; {old} posted more than {a.max_age} days ago, set aside (no closing date in the feed); {broken} item(s) that do "
                  f"not read; **{emitted} emitted**, {training} of them internships or apprenticeships (`training`), {undated} without a date.")
    if broken:
        sys.exit(_adverts.EXIT_PARTIAL if emitted else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Le Journal des Palaces (France): luxury-hotel jobs, from its RSS feed.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the feed, one request, and the stated total")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE, help="an offer posted more than N days ago is set aside (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
