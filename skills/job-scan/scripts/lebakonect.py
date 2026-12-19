#!/usr/bin/env python3
"""Lebakonect (`lebakonect.gov.vu`, Vanuatu): the public job board of the Department of Labour and
Employment Services, supported by IOM Vanuatu. Issue #1586.

  lebakonect.py list [--query "chef"] [--max-age 60] [--limit N]

THE ROUTE is the board's own «Search All Jobs» page, `/search`: one request. It held 110 cards on
2026-12-18, open and closed together, each with its title, its `/job/<slug>` address, the employer,
the province, «Posted N days ago», and either «Apply before: <M/D/YYYY h:mm:ss PM>» or «Application
closed». No advert page is opened.

**A closed card is never emitted**: the page says «Application closed» (93 of the 110 on
2026-12-18), or its «Apply before» date is past. A card with neither, posted more than `--max-age`
days ago, is set aside.

**The address is not an identifier**: two employers' cards share `/job/cashier` on 2026-12-18.
The ledger key is the employer's slug and the job's slug together.

**Some titles are typed in mathematical bold letters** («𝗘𝗦𝗤𝗔𝗟 …»): the title is folded to
plain letters (NFKC), and the address keeps the site's own spelling.

**The card's text is not emitted** (it can name people). The rules path answers 404 (no rules);
no terms are published (the «About Us» page was read on 2026-12-19).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re
import unicodedata

import _adverts
from _adverts import text

HOST = "lebakonect.gov.vu"
SEARCH = f"https://{HOST}/search"
SOURCE = "lebakonect"
CARD = 'class="single-post d-flex'

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-US")


def posted_of(card, today):
    """The day «Posted N days ago» names, counted back from `today`; `None` when the card says nothing readable."""
    m = re.search(r"Posted\s+([^<]*?)\s*</", card)
    said = (m.group(1) if m else "").lower()
    if re.fullmatch(r"(?:today|just now|\d+\s+(?:minute|hour)s?\s+ago)", said):
        return today.isoformat()
    m = re.fullmatch(r"(\d+|a|one)\s+(day|week|month)s?\s+ago", said)
    if not m:
        return None
    n = 1 if m.group(1) in ("a", "one") else int(m.group(1))
    return (today - datetime.timedelta(days=n * {"day": 1, "week": 7, "month": 30}[m.group(2)])).isoformat()


def closes_of(card):
    """«Apply before: 12/23/2026 4:02:00 PM» as `2026-12-23`; `None` without one."""
    m = re.search(r"Apply before:\s*(\d{1,2})/(\d{1,2})/(\d{4})", card)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(1)), int(m.group(2))).isoformat()
    except ValueError:
        return None


def salary_of(card):
    """`(min, max)` of «VUV 120000 - 200000»; the card's empty «VUV  - » is `(None, None)`."""
    m = re.search(r">\s*VUV\s*([\d,.]*)\s*-\s*([\d,.]*)\s*<", card)
    num = lambda s: int(re.sub(r"\D", "", s)) if s and re.sub(r"\D", "", s) else None  # noqa: E731
    return (num(m.group(1)), num(m.group(2))) if m else (None, None)


def card_row(card, today):
    """One card of `/search`, or `None` when it names no job address or no title."""
    job = re.search(r'<a href="/job/([^"?/]+)"><h4>(.*?)</h4>', card, re.S)
    title = unicodedata.normalize("NFKC", text(job.group(2))) if job else ""
    if not title:
        return None
    slug = html.unescape(job.group(1))
    firm = re.search(r'From:\s*<a href="/company/([^"?#/]+)">(.*?)</a>', card, re.S)
    province = re.search(r'lnr-map-marker"></span>(.*?)</a>', card, re.S)
    field = re.search(r"<!-- Skill -->.*?<a [^>]*>(.*?)</a>", card, re.S)
    nature = re.search(r"Job Nature:\s*([^<]*)", card)
    low, high = salary_of(card)
    company = firm.group(1) if firm else "-"
    ident = f"{company}/{slug}"
    return {"source": SOURCE, "country": "VU", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
            "url": f"https://{HOST}/job/{slug}", "title": title,
            "employer": text(firm.group(2)) if firm else None,
            "region": text(province.group(1)) or None if province else None,
            "field": text(field.group(1)) or None if field else None,
            "employment_type": text(nature.group(1)) or None if nature else None,
            "posted": posted_of(card, today), "closes": closes_of(card),
            "said_closed": "Application closed" in card,
            "salary_min": low, "salary_max": high, "salary_currency": "VUV" if low or high else None}


def cards(page):
    """The cards of the page, each one's markup up to the next."""
    return page.split(CARD)[1:]


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, page = get(SEARCH)
    found = cards(page) if code == 200 else []
    if not found:
        READER.die(f"{SEARCH}: HTTP {code}, no job card read -- a misreading, not an empty board.")
    seen = set()
    n = dict.fromkeys(("broken", "repeated", "said", "closed", "old", "asked", "undated", "training", "emitted"), 0)
    for card in found:
        r = card_row(card, today)
        if r is None:
            n["broken"] += 1
            continue
        if r["id"] in seen:
            n["repeated"] += 1
            continue
        seen.add(r["id"])
        if r.pop("said_closed"):
            n["said"] += 1
            continue
        why = _adverts.verdict(r, today, a.max_age)
        if why:
            n[why] += 1
            continue
        if not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['field'] or ''}", a.query):
            n["asked"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            continue
        n["undated"] += not r["posted"]
        n["training"] += _adverts.finish(dict(r))["training"]
        n["emitted"] += 1
        _adverts.emit(r)
    READER.note(f"{len(found)} card(s) on {SEARCH}, {len(seen)} distinct; set aside: {n['said']} said "
                f"«Application closed», {n['closed']} past their «Apply before» date, {n['old']} without one and "
                f"posted more than {a.max_age} days ago"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) that do not read; **{n['emitted']} emitted**, {n['training']} of them "
                  f"apprenticeships or internships (`training`), {n['undated']} without a date.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Lebakonect (Vanuatu): the public job board, from its «Search All Jobs» page.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the search page, one request")
    s.add_argument("--query", action="append", default=[],
                   help="emit only cards whose title, employer or field carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="without an «Apply before» date, a card posted more than N days ago is set aside (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
