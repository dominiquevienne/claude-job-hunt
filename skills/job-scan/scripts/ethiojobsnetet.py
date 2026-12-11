#!/usr/bin/env python3
"""Ethio-jobs.net.et (`ethio-jobs.net.et`, Ethiopia): a general board (#2283). NOT `ethiojobs.net`, which is another publisher's.

  ethiojobsnetet.py list [--pages N] [--max-age DAYS]

`/vacancy-list.php` gives 35 adverts a page, newest first, and states its total («over 1641 active job listings»). Each card holds the
title, the employer, the place, the posting day and the deadline, so the run reads the list alone: 47 pages, about two minutes.

**No advert is opened**: on 2026-12-10 the advert's page answered our client with a challenge, which is never worked around. An
advert past its deadline stays online and is counted as closed. Tenders, calls for proposals and scholarships are told by their title
and never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _closing import a_date
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("ethio-jobs-net-et", "ethio-jobs.net.et", "en")
LIST = f"https://{S.host}/vacancy-list.php?page="
CARD = re.compile(r'(?s)<a href="vacancy-detail\.php\?id=(\d+)" class="text-primary">\s*<h4\b[^>]*>(.*?)</h4>(.*?)View Job Detail')
NOT_A_JOB = re.compile(r"(?i)\b(?:tenders?|bids?|invitation to|requests? for|RF[PQ]|expressions? of interest|scholarships?|calls? for|procurement of|purchase of)\b")
A_JOB = re.compile(r"(?i)\b(?:officer|manager|specialist|expert|engineer|coordinator|analyst|head|assistant|associate|consultant|director|lead|clerk|surveyor|pharmacist|secretary|advisor)\b")


def not_a_job(title):
    """A tender, a call for proposals or a scholarship. «Bid Officer» is a post."""
    return bool(NOT_A_JOB.search(title)) and not A_JOB.search(title)


RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "closes"), "sweep": ("list",)}


def after(icon, block):
    m = re.search(rf'(?s)<i class="fa {icon}\b[^>]*>\s*</i>(.*?)(?:<br|</p>)', block)
    return scrub(m.group(1)) if m else None


def card(ident, title, block):
    """The record of one card, or None when its title or one of its two dates does not read."""
    posted = re.search(r"Published on ([^<]+)<", block)
    closes = re.search(r"Deadline ([^<]+)<", block)
    posted, closes = a_date(posted.group(1)) if posted else None, a_date(closes.group(1)) if closes else None
    if not posted or not closes or not flat(title):
        return None
    kind = re.search(r'class="btn btn-light ml-2">([^<]*)<', block)
    return declare({
        "source": "ethio-jobs-net-et", "country": "ET", "ledger_id": f"ethio-jobs-net-et:{ident}", "id": ident,
        "url": f"https://{S.host}/vacancy-detail.php?id={ident}", "title": scrub(title), "employer": after("fa-building-o", block),
        "location": after("fa-map-marker", block), "employment_type": scrub(kind.group(1)) if kind else None,
        "posted": posted.isoformat(), "closes": closes.isoformat(),
    })


def cmd_list(a, get=None, today=None):
    get = get or S.get
    seen, again, aside, missed, failed, total, last, n = {}, 0, 0, 0, [], None, 1, 0
    while n < min(a.pages or last, last):
        n += 1
        code, page = get(f"{LIST}{n}")
        got = CARD.findall(page) if code == 200 else []
        if n == 1:
            m = re.search(r"over ([\d,]+) active job listings", flat(page)) if code == 200 else None
            if not got or not m:
                S.die(f"{LIST}1: HTTP {code}, no advert with a stated total — the page did not read; this is not an empty board.", EXIT_PARTIAL)
            total = int(m.group(1).replace(",", ""))
            last = -(-total // len(got))
        elif not got:
            failed.append(f"page {n} (HTTP {code}); the pages after it were not asked")
            break
        for ident, title, block in got:
            if ident in seen:
                again += 1
                continue
            seen[ident] = None
            if not_a_job(flat(title)):
                aside += 1
                continue
            seen[ident] = card(ident, title, block)
            missed += seen[ident] is None
    keep, emitted = Open(today or today_utc(), max_age=a.max_age), 0
    for r in filter(None, seen.values()):
        if keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{n} of {last} page(s) read, {len(seen)} advert(s) of the {total} the site states: **{emitted} emitted**; {again} seen twice, "
           f"{aside} tender(s), call(s) for proposals or scholarship(s) set aside, {missed} card(s) did not read." + (f" {last - n} page(s) not read." if n < last else ""))
    S.note(keep.said())
    if failed or missed:
        S.die(f"{missed} card(s) did not read; {', '.join(failed) or 'no page failed'}.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ethio-jobs.net.et, Ethiopia: every advert of its list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every advert, 35 a page")
    s.add_argument("--pages", type=int, default=0, help="stop after N pages (default: all; the board had 47 on 2026-12-10)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 0:
        p.error("--pages: 0 for all, or a number")
    a.fn(a)


if __name__ == "__main__":
    main()
