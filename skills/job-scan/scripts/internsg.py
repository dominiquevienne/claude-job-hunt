#!/usr/bin/env python3
"""INTERNSG (`www.internsg.com`, Singapore): internships first, and some jobs (#2290).

  internsg.py list [--pages N] [--max-age DAYS]

`/jobs/` gives 20 adverts a page, newest first, and a rounded total («2,400+»). **Its pager stops at page 47, 940 adverts**: the rest
of the stated total cannot be reached by it. Each advert is opened for its `JobPosting`, which holds both dates;
an advert closed since stays in the list, its page says so, and it is counted as closed.

`kinds` holds the badges of the list: internship, part-time, full-time, freelance. The run line counts them apart, because most
adverts are internships and some are unpaid. The street of the work place is never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import re

from _ldjson import label, one, postings
from _closing import a_date
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("internsg", "www.internsg.com", "en")
LIST = f"https://{S.host}/jobs/"
CARD = re.compile(r'(?s)<a class="ast-row job-listing-row[^"]*" href="https://www\.internsg\.com/job/([^"/]+)/">(.*?)</a>')
KIND = re.compile(r'data-tooltip="((?:Internship|Freelance|Part-time|Full-time)[^"]*)"')

CLOSED = "This position is already closed"

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def address(n):
    return LIST if n == 1 else f"{LIST}{n}/"


def advert(ident):
    return f"https://{S.host}/job/{ident}/"


def stated(page):
    """(the total the list states, the last page of its pager) or (None, 1)."""
    m = re.search(r"Showing\b.*? of ([\d,]+\+?) jobs", flat(page))
    return (m.group(1), max([1] + [int(x) for x in re.findall(r'href="/jobs/(\d+)/', page)])) if m else (None, 1)


def cards(page):
    return [(i, [k.split(" / ")[0] for k in KIND.findall(b)]) for i, b in CARD.findall(page)]


def record(ident, rest, page):
    """One advert, or None without its `JobPosting` or its posting day."""
    p = next(iter(postings(page)), None)
    posted, title = day((p or {}).get("datePosted")), scrub(label((p or {}).get("title")))
    if not posted or not title:
        return None
    until = str(label(p.get("validThrough")) or "")
    closes, place, pay = day(until) or a_date(until), one(one(p.get("jobLocation")).get("address")), one(p.get("baseSalary"))
    value = one(pay.get("value"))
    took = contacts_in(flat(label(p.get("description")) or "")) + (["premises:street"] if label(place.get("streetAddress")) else [])
    return declare({
        "source": "internsg", "country": label(place.get("addressCountry")) or "SG", "ledger_id": f"internsg:{ident}", "id": ident, "url": advert(ident),
        "title": title, "employer": scrub(label(p.get("hiringOrganization"))), "location": scrub(label(place.get("addressRegion"))), "kinds": rest[0],
        "salary_min": value.get("minValue") or None, "salary_max": value.get("maxValue") or None,
        "salary_currency": pay.get("currency") if value.get("minValue") or value.get("maxValue") else None, "salary_period": value.get("unitText") if value.get("minValue") or value.get("maxValue") else None,
        "posted": posted.isoformat(), "closes": closes.isoformat() if closes else None,
    }, never_emitted=took)

def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_utc()
    found, again, failed, total, last, n = {}, 0, [], None, 1, 0
    while n < min(a.pages, last):
        n += 1
        code, page = get(address(n))
        got = cards(page) if code == 200 else []
        if n == 1:
            total, last = stated(page) if code == 200 else (None, 1)
            if total is None or (not got and total != "0"):
                S.die(f"{address(1)}: HTTP {code}, no advert with a stated total — the page did not read; this is not an empty board.", EXIT_PARTIAL)
        elif not got:
            failed.append(f"page {n} (HTTP {code}); the pages after it were not asked")
            break
        for ident, *rest in got:
            again += ident in found
            found.setdefault(ident, rest)
    keep, emitted, gone, kinds = Open(today, max_age=a.max_age), 0, 0, collections.Counter()
    for ident, rest in found.items():
        code, page = get(advert(ident))
        if code in (404, 410):
            gone += 1
            continue
        if code == 200 and CLOSED in page:
            keep.keep(None, None, closed=True)
            continue
        r = record(ident, rest, page) if code == 200 else None
        if r is None:
            failed.append(f"{ident} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            kinds.update(r["kinds"] or ["no kind given"])
            emitted += 1
    S.note(f"{n} of {last} page(s) read, {len(found)} advert(s) of the {total} the site states: **{emitted} emitted**; {again} seen twice, "
           f"{gone} gone, {len(failed)} did not read." + (f" {last - n} page(s) not read (`--pages`)." if n < last else ""))
    S.note("kinds emitted: " + (", ".join(f"{v} {k}" for k, v in kinds.most_common()) or "none") + "; one advert can have two.")
    S.note(keep.said())
    if failed:
        S.die(f"did not read: {', '.join(failed[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="INTERNSG, Singapore: its newest internships and jobs, each opened for its dates.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest adverts, each opened")
    s.add_argument("--pages", type=int, default=3, help="list pages to read (default 3; the board had 47 on 2026-12-10)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 1:
        p.error("--pages: at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
