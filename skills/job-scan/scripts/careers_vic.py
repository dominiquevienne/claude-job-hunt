#!/usr/bin/env python3
"""Careers Vic (`www.careers.vic.gov.au`): the job site of the Victorian public sector. Issue #2546.

  careers_vic.py list [--query "nurse"] [--pages 80] [--limit N]

THE ROUTE is the site's own list, a Drupal view: `/jobs?keywords=<words>&page=<n>`, 15 jobs a page,
newest first («Newest to oldest», the default), the pager counting from 0. The header states the
whole count («Displaying 1 to 15 of 1114 results»); a pass reads to it. `robots.txt` refuses
`/search/` and `/search?`, never `/jobs`.

THE RECORD is the card: title, organisation, work type, salary, grade, occupation, location and
the closing day («Sunday 10 January 2027»). **A card carries no posted day**, so no window of age
can be applied: a job is set aside only when its closing day has passed. The salary is emitted
only as a yearly range («$100,000 - $120,000», both ends above 10 000); «Salary not specified»
and any other form are left out. The card's summary is never emitted (it can name people). No
job page is opened; the address is `/job/<slug>-<id>`, and the id is that number -- or the whole
slug for the few addresses that end without one (2 of 1114 on 2026-12-20, long titles cut short).

Measured for #2546, 2026-12-20 09:48–09:5xZ.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re
import urllib.parse

import _adverts
from _adverts import text
from _robots import allowed as robots_allowed, full_path

HOST = "www.careers.vic.gov.au"
SOURCE = "careers_vic"
LIST = f"https://{HOST}/jobs"
PAGES = 80
PER = 15
ROW = re.compile(r'<rpl-content class="job-searchResult">(.*?)</rpl-content>', re.S)
LINK = re.compile(r'<a class="rpl-text-link[^"]*" href="(/job/([a-z0-9-]+))"><h3>(.*?)</h3></a>\s*'
                  r'<p[^>]*>(.*?)</p>', re.S)
DETAIL = re.compile(r'<div class="job-searchResult-details">\s*<p><strong>([^<]+?):?</strong></p>\s*<p>(.*?)</p>', re.S)
TOTAL = re.compile(r"Displaying (\d+) to (\d+) of ([\d,]+) results")
CLOSE = re.compile(r"^(?:[A-Za-z]+ )?(\d{1,2} [A-Za-z]+ \d{4})$")
MONEY = re.compile(r"^\$([\d,]+(?:\.\d+)?) - \$([\d,]+(?:\.\d+)?)$")
YEARLY = 10000
NONE = {"salary not specified", "grade not specified", "not specified", ""}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AU")


def gate(url):
    """The guard before every request: the rules, then this host only."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_UNKNOWN)
    if not a["allowed"]:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        READER.die(f"{url}: not {HOST} -- never sent", _adverts.EXIT_REFUSED)
    return a


READER.gate = gate              # every request of the reader passes here first


def page_url(n, words=None):
    q = {"keywords": words or ""}
    if n:
        q["page"] = n
    return f"{LIST}?{urllib.parse.urlencode(q)}"


def total_of(body):
    m = TOTAL.search(body or "")
    return int(m.group(3).replace(",", "")) if m else None


def closing(said):
    m = CLOSE.match(said or "")
    if not m:
        return None
    try:
        return datetime.datetime.strptime(m.group(1), "%d %B %Y").date().isoformat()
    except ValueError:
        return None


def pay(said):
    """`(min, max)` in dollars a year, or `(None, None)`."""
    m = MONEY.match(said or "")
    if not m:
        return None, None
    low, high = (int(float(x.replace(",", ""))) for x in m.groups())
    return (low, high) if YEARLY <= low <= high else (None, None)


def value(v):
    v = text(html.unescape(v or ""))
    return None if (v or "").lower() in NONE else v


def row_of(card):
    """One job, or `None` when the card lacks its address, title or closing day."""
    m = LINK.search(card)
    if not m:
        return None
    href, slug = m.group(1), m.group(2)
    tail = re.search(r"-(\d+)$", slug)
    ident = tail.group(1) if tail else slug      # 2 of 1114 addresses end without a number (2026-12-20)
    title, employer = value(re.sub(r"<[^>]+>", " ", m.group(3))), value(re.sub(r"<[^>]+>", " ", m.group(4)))
    facts = {k.strip(): value(re.sub(r"<[^>]+>", " ", v)) for k, v in DETAIL.findall(card)}
    closes = closing(facts.get("Applications close"))
    if not title or not closes:
        return None
    low, high = pay(facts.get("Salary"))
    tags = [x for x in (facts.get("Grade"),) if x]
    return {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
            "url": f"https://{HOST}{href}", "title": title, "employer": employer, "place": facts.get("Location"),
            "region": "Victoria", "posted": None, "closes": closes, "employment_type": facts.get("Work Type"),
            "field": facts.get("Occupation"), "salary_min": low, "salary_max": high,
            "salary_currency": "AUD" if low else None, "salary_unit": "YEAR" if low else None, "tags": tags or None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("passes", "pages", "cards", "broken", "unread", "closed", "repeated", "emitted"), 0)
    stated = []
    for words in (a.query or [None]):
        n["passes"] += 1
        stop, total = "the page cap", None
        for p in range(a.pages):
            url = page_url(p, words)
            code, body = get(url)
            cards = ROW.findall(body) if code == 200 else []
            if p == 0:
                total = total_of(body) if code == 200 else None
                stated.append(total)
            if not cards:
                if code != 200 or total is None:
                    n["unread"] += 1
                    stop = f"page {p + 1}, HTTP {code}" + (", no count stated" if code == 200 else "")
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
                        href = re.search(r'href="(/job/[^"]*)"', c)
                        READER.note(f"page {p + 1}: a card that does not read -- "
                                    + (href.group(1) if href else "no job address in it"))
                    continue
                if r["id"] in seen:
                    n["repeated"] += 1
                    continue
                seen.add(r["id"])
                if _adverts.verdict(r, today) == "closed":
                    n["closed"] += 1
                    continue
                if a.limit and n["emitted"] >= a.limit:
                    continue
                n["emitted"] += 1
                _adverts.emit(r)
            if total is not None and (p + 1) * PER >= total:
                stop = "the stated count"
                break
        READER.note(f"pass {n['passes']}" + (f" ({words!r})" if words else "") + f": stopped at {stop}")
    if not n["pages"] and not any(t == 0 for t in stated):
        READER.die(f"{LIST}: no page of the list read -- a misreading, not an empty board.")
    READER.note(f"{n['pages']} page(s) of {PER} read over {n['passes']} pass(es), {n['cards']} card(s); the site "
                f"states {', '.join(str(t) for t in stated)}; set aside: {n['closed']} closed, {n['repeated']} met "
                f"twice; {n['broken']} card(s) that do not read, {n['unread']} page(s) unread; "
                f"**{n['emitted']} job(s) emitted**.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Careers Vic (www.careers.vic.gov.au), Australia: the jobs of the "
                                            "Victorian public sector, read through the site's own list.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of the list, newest first")
    s.add_argument("--query", action="append", default=[],
                   help="search words, sent to the site as its own search does; one pass per --query")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} a pass ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
