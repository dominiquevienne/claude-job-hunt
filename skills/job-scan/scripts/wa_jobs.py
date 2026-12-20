#!/usr/bin/env python3
"""WA Government Jobs (`search.jobs.wa.gov.au`): the job search of the WA Jobs and Workforce Hub, Western
Australia's public sector. Issue #2555.

  wa_jobs.py list [--query "nurse"] [--pages 40] [--limit N]

**OFF BY DEFAULT.** The hub (`jobs.wa.gov.au`) links the WA Government's terms of use, which forbid automation
and AI in writing (`shared/boards/wa-jobs.md`, `REFUSED`): the script stops before any request, and
`checked_run.py` answers «off», until the user writes `boards.wa-jobs.terms_acknowledged: true`. The adapter
was written from one reading under the owner's decision of 2026-12-14 (Q56): both `robots.txt`, the hub's root,
the terms, the search's root, its sitemap and the first page of its list.

THE ROUTE is the list without a query, `/jobs/search?page=<n>`, 20 jobs a page, the pager counting from 1.
The header states the whole count («Displaying 1 - 20 of 583 in total»); a pass reads to it. `robots.txt`
refuses `/jobs/search?query=`, so **`--query` is never sent to the site**: it keeps the jobs whose title,
department or occupation carry its words. `Crawl-delay: 5` binds the cadence (the reader honours it).

THE RECORD is the card: title, department, employment type(s), level, branch, the salary band, the place,
the occupation and the closing time («Closing at: Jan 1 2027 - 16:00 AWST»). **A card carries no posted
day**: a job is set aside only when its closing day has passed. The salary is a band of the site's filter
(«From $90,000», «Over $160,000»): its floor is emitted as `salary_min`, never a maximum. No job page is
opened; the address is `/jobs/<slug>`, and the slug is the id.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re

import _adverts
import _refusal
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "search.jobs.wa.gov.au"
SOURCE = "wa_jobs"
LIST = f"https://{HOST}/jobs/search"
PAGES = 40
PER = 20
CARD = re.compile(r'<article class="col-12 job-search-results-card-col".*?</article>', re.S)
LINK = re.compile(r'<h3 class="card-title[^"]*">\s*<a id="[^"]*" href="https://search\.jobs\.wa\.gov\.au'
                  r'/jobs/([a-z0-9][a-z0-9-]{0,300})">(.*?)</a>', re.S)
FIELD = re.compile(r'<i class="[^"]*"(?: aria-hidden="true")?(?: aria-label="([^"]*)")?[^>]*></i>\s*'
                   r'<span id="[^"]*">\s*(.*?)\s*</span>', re.S)
TOTAL = re.compile(r"Displaying <b>(\d+)(?:&nbsp;|\s)*-(?:&nbsp;|\s)*(\d+)</b> of <b>([\d,]+)</b> in total")
CLOSE = re.compile(r"^Closing at: ([A-Z][a-z]{2}) (\d{1,2}) (\d{4})\b")
BAND = re.compile(r"^(?:From|Over) \$([\d,]+)$")
YEARLY = 10000

REFUSED = {"board": "wa-jobs", "host": "search.jobs.wa.gov.au", "by": "terms", "clause": "Using the WA.gov.au website in the right way",
           "says": "no automation: not access or use the WA.gov.au website or Other Government Services using automated "
                   "means (whether or not including the use of bots or artificial intelligence)",
           "at": "https://www.wa.gov.au/terms-of-use", "read": "2026-12-20"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AU")


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def total_of(body):
    m = TOTAL.search(body or "")
    return int(m.group(3).replace(",", "")) if m else None


def closing(said):
    m = CLOSE.match(said or "")
    if not m:
        return None
    try:
        return datetime.datetime.strptime(" ".join(m.groups()), "%b %d %Y").date().isoformat()
    except ValueError:
        return None


def band(said):
    m = BAND.match(said or "")
    n = int(m.group(1).replace(",", "")) if m else 0
    return n if n >= YEARLY else None


def row_of(card):
    """One job, or `None` when the card lacks its address, title or closing day."""
    m = LINK.search(card)
    if not m:
        return None
    slug = m.group(1)
    title = text(html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))) or None
    facts = {}
    for label, v in FIELD.findall(card):
        v = text(html.unescape(re.sub(r"<[^>]+>", " ", v)))
        if v:
            facts.setdefault(label or "", []).append(v)

    def one(k):
        return (facts.get(k) or [None])[0]
    closes = closing(one(""))
    if not title or not closes:
        return None
    low = band(one("Salary range"))
    kinds = facts.get("Employment type") or []
    tags = [x for x in (one("Level"), one("Specified calling level"), one("Branch")) if x]
    return {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"https://{HOST}/jobs/{slug}", "title": title, "employer": one("Department"),
            "place": one("Location Description"), "region": "Western Australia", "posted": None, "closes": closes,
            "employment_type": ", ".join(dict.fromkeys(kinds)) or None, "field": one("Occupation"),
            "salary_min": low, "salary_max": None, "salary_currency": "AUD" if low else None,
            "salary_unit": "YEAR" if low else None, "tags": tags or None}


def cmd_list(a, get=None, today=None):
    _refusal.stop(REFUSED)          # before any request, the rules file's included
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "cards", "broken", "unread", "closed", "repeated", "asked", "emitted"), 0)
    stop, total = "the page cap", None
    for p in range(1, a.pages + 1):
        url = page_url(p)
        code, body = get(url)
        cards = CARD.findall(body) if code == 200 else []
        if p == 1:
            total = total_of(body) if code == 200 else None
        if not cards:
            if code != 200 or total is None:
                n["unread"] += 1
                stop = f"page {p}, HTTP {code}" + (", no count stated" if code == 200 else "")
            else:
                stop = "a page without a job: the end of the list"
            break
        n["pages"] += 1
        for c in cards:
            n["cards"] += 1
            r = row_of(c)
            if r is None:
                n["broken"] += 1
                if n["broken"] <= 5:
                    href = re.search(r'href="https://search\.jobs\.wa\.gov\.au(/jobs/[^"]*)"', c)
                    READER.note(f"page {p}: a card that does not read -- "
                                + (href.group(1) if href else "no job address in it"))
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if _adverts.verdict(r, today) == "closed":
                n["closed"] += 1
                continue
            if a.query and not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['field'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if total is not None and p * PER >= total:
            stop = "the stated count"
            break
    if not n["pages"] and total != 0:
        READER.die(f"{LIST}: no page of the list read -- a misreading, not an empty board.")
    READER.note(f"{n['pages']} page(s) of {PER} read, {n['cards']} card(s), stopped at {stop}; the site states "
                f"{total}; set aside: {n['closed']} closed, {n['repeated']} met twice"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) that do not read, {n['unread']} page(s) unread; "
                  f"**{n['emitted']} job(s) emitted**.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="WA Government Jobs (search.jobs.wa.gov.au), Australia: the jobs of the "
                                            "Western Australian public sector, read through the site's own list. "
                                            "OFF until boards.wa-jobs.terms_acknowledged: true.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of the list")
    s.add_argument("--query", action="append", default=[],
                   help="keep only jobs whose title, department or occupation carry these words (never sent to the "
                        "site, whose rules refuse its query); may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
