#!/usr/bin/env python3
"""Ish-bor.uz (`ish-bor.uz`, Uzbekistan): a general board of short adverts (#2285).

  ishbor.py list [--pages N] [--max-age DAYS]

`/ishlar` gives 12 adverts a page, newest first, under a total in brackets; each is opened for its `JobPosting`, which holds the day
of the advert and no closing day: an advert is emitted up to 60 days after it.

- **NOT EVERY ADVERT IS A JOB**: on 2026-12-10 the newest one asked for a loan, and another was a person looking for work. Titles that
  say so are counted, never emitted. A title that does not say it passes.
- **What the board calls the organisation is the name on the account, often a person's**: it is not emitted, `employer` is null.
- The text of the advert can hold a telephone or a messaging name: it is not emitted either.

The site's second list is of people seeking work: never read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _ldjson import label, one, postings
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("ish-bor", "ish-bor.uz", "uz")
LIST = f"https://{S.host}/ishlar"
CARD = re.compile(r'<a href="/ishlar/id/(\d+)">([^<]+)</a>\s*</h3>')
NOT_A_JOB = re.compile(r"(?i)\b(?:ish\s+(?:kerak|izlayapman|qidiryapman)|ищу\s+(?:работу|подработку)|нужн[аы]\s+(?:работа|средства|деньги)|займ|за[её]м|кредит"
                       r"|инвестици\w+|qarz|pul\s+kerak|куплю|продам|sotiladi|sotaman)\b")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def address(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def advert(ident):
    return f"{LIST}/id/{ident}"


def stated(page):
    """(the total the list states, its number of pages) or (None, 1)."""
    m = re.search(r"<h1\b.*?\((\d+)\)", page, re.S)
    return (m.group(1), max(1, -(-int(m.group(1)) // 12))) if m else (None, 1)


def cards(page):
    return [(i, flat(t)) for i, t in CARD.findall(page)]


def record(ident, rest, page):
    """One advert, or None without its `JobPosting` or its day."""
    p = next(iter(postings(page)), None)
    posted, title = day((p or {}).get("datePosted")), scrub(label((p or {}).get("title")))
    if not posted or not title:
        return None
    closes, text = day(p.get("validThrough")), flat(label(p.get("description")) or "")
    took = contacts_in(text) + (["contact:name"] if label(p.get("hiringOrganization")) else [])
    return declare({
        "source": "ish-bor", "country": "UZ", "ledger_id": f"ish-bor:{ident}", "id": ident, "url": advert(ident), "title": title, "employer": None,
        "location": scrub(label(one(one(p.get("jobLocation")).get("address")).get("addressLocality"))),
        "posted": posted.isoformat(), "closes": closes.isoformat() if closes else None,
    }, never_emitted=took)

def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_utc()
    found, again, aside, failed, total, last, n = {}, 0, 0, [], None, 1, 0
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
    keep, emitted, gone = Open(today, max_age=a.max_age), 0, 0
    for ident, rest in found.items():
        if NOT_A_JOB.search(rest[0]):
            aside += 1
            continue
        code, page = get(advert(ident))
        if code in (404, 410):
            gone += 1
            continue
        r = record(ident, rest, page) if code == 200 else None
        if r is None:
            failed.append(f"{ident} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{n} of {last} page(s) read, {len(found)} advert(s) of the {total} the site states: **{emitted} emitted**; {again} seen twice, {aside} that are not a job offer by their title, "
           f"{gone} gone, {len(failed)} did not read." + (f" {last - n} page(s) not read (`--pages`)." if n < last else ""))
    S.note(keep.said())
    if failed:
        S.die(f"did not read: {', '.join(failed[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ish-bor.uz, Uzbekistan: its newest adverts, each opened for its day.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest adverts, each opened")
    s.add_argument("--pages", type=int, default=3, help="list pages to read (default 3; the board had 231 on 2026-12-10)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 1:
        p.error("--pages: at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
