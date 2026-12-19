#!/usr/bin/env python3
"""Jobs4BW (`jobs4bw.com`, Botswana): a national job board. Issue #2490.

  jobs4bw.py list [--query "accountant"] [--max-age 60] [--pages 10] [--limit N]

THE ROUTE is the board's own «All Jobs» list, `GET /jobs/` then `/jobs/page/N/`: fifteen cards a page,
newest first, each with the title and its `/job/<slug>/` address, the employer (`/employer/<slug>/`),
the town, «Published» with a `<time datetime>` and «Deadline DD-MM-YYYY». Measured on 2026-12-19: the
pager named page 6. No advert page is opened.

**The walk stops** at the last page the pager names, at the first page whose every card was
published more than `--max-age` days ago, or after `--pages` pages. A card past its deadline is
never emitted; a card without one is kept until it is older than `--max-age`.

The rules refuse only `/wp-admin/`; no terms were found (the pages' own sitemap lists
`/privacy-policy/` and `/about-us/`, both read on 2026-12-19, neither says anything of automated
access).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts
from _adverts import text

HOST = "jobs4bw.com"
LIST = f"https://{HOST}/jobs/"
SOURCE = "jobs4bw"
PAGES = 10
CARD = '<article class="trj-card'

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-BW")


def page_url(n):
    return LIST if n == 1 else f"{LIST}page/{n}/"


def last_page(page):
    """The highest page the pager names; 1 when it names none."""
    return max([int(x) for x in re.findall(r'href="https://jobs4bw\.com/jobs/page/(\d+)/"', page)] or [1])


def deadline_of(card):
    """«Deadline 31-12-2026» as `2026-12-31`; `None` without one."""
    m = re.search(r"Deadline\s*:?\s*(?:</strong>\s*)?(\d{1,2})-(\d{1,2})-(\d{4})", card)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def cards(page):
    """The job cards of the page, each one's markup up to the next; `None` when the page has no list."""
    if CARD not in page or "</html>" not in page:
        return None
    return page.split(CARD)[1:]


def row_of(card):
    """One card, or `None` when it names no `/job/` address or no title (an employer's card, say)."""
    job = re.search(r'class="trj-card__title"><a href="https://jobs4bw\.com/job/([^"/?#]+)/">(.*?)</a>', card, re.S)
    title = text(job.group(2)) if job else ""
    if not title:
        return None
    firm = re.search(r'class="trj-emp"><a href="https://jobs4bw\.com/employer/([^"/?#]+)/">(.*?)</a>', card, re.S)
    town = re.search(r'class="trj-loc">(.*?)</span>', card, re.S)
    said = re.search(r'Published\s*<time datetime="(\d{4}-\d{2}-\d{2})', card)
    slug = job.group(1)
    return {"source": SOURCE, "country": "BW", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
            "url": f"https://{HOST}/job/{slug}/", "title": title,
            "employer": text(firm.group(2)) or None if firm else None,
            "employer_slug": firm.group(1) if firm else None,
            "place": text(town.group(1)) or None if town else None,
            "posted": said.group(1) if said else None, "closes": deadline_of(card)}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "cards", "broken", "repeated", "closed", "old", "asked", "undated", "training",
                       "emitted"), 0)
    stop, last = "the page cap", None
    for p in range(1, a.pages + 1):
        url = page_url(p)
        code, page = get(url)
        found = cards(page) if code == 200 else None
        if not found:
            if p == 1:
                READER.die(f"{url}: HTTP {code}, no job card read -- a misreading, not an empty board.")
            n["broken"] += 1
            stop = f"page {p}, which did not read"
            break
        n["pages"] += 1
        last = max(last or 1, last_page(page))
        fresh = 0
        for card in found:
            n["cards"] += 1
            r = row_of(card)
            if r is None:
                n["broken"] += 1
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
            n["training"] += _adverts.finish(dict(r))["training"]
            n["emitted"] += 1
            _adverts.emit(r)
        if p >= last:
            stop = f"page {p}, the last the pager names"
            break
        if not fresh:
            stop = f"page {p}, where every card was published more than {a.max_age} days ago"
            break
    READER.note(f"{n['pages']} page(s) of {LIST} read, {n['cards']} card(s), {len(seen)} distinct; stopped at {stop}; "
                f"set aside: {n['closed']} past their deadline, {n['old']} without one and published more than "
                f"{a.max_age} days ago"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) or page(s) that do not read; **{n['emitted']} emitted**, "
                  f"{n['undated']} without a date, {n['training']} apprenticeships or internships (`training`). "
                  f"No advert page was opened.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs4BW (Botswana): the board's «All Jobs» list, newest first.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the list, a page at a time")
    s.add_argument("--query", action="append", default=[],
                   help="emit only cards whose title, employer or town carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="without a deadline, a card published more than N days ago is set aside, and a page of "
                        "such cards ends the walk (60)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of fifteen ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
