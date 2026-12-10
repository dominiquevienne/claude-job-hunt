#!/usr/bin/env python3
"""Nakuru County Public Service Board (`recruitment.nakuru.go.ke`, Kenya): the county's own vacancies, on one page (#2209).

  nakuru.py list [--max-age DAYS]

ONE REQUEST: `/careers/vacancies` holds every open advert with its closing date, job group, number of posts,
terms, salary and address. The heading states the number of adverts; the run compares it with what it read.

**AN EMPTY LIST IS A TRUE ZERO, AND ONLY WHEN THE PAGE STATES IT**: the county recruits by campaign. «AVAILABLE
VACANCIES (0)» with no card ends well; a page without that heading, or with a number that the cards do not
match, stops the run.

ADVERTS ARE NOT POSTS: 32 adverts opened 154 posts on 2026-12-10. `posts` is a field, and the run gives both.
The terms (`/careers/terms-and-conditions`) reserve the account to applicants and hold no clause on automation
or copying. The login, the register and the application are never requested.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _closing import a_date
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("nakuru", "recruitment.nakuru.go.ke", "en")
LIST = f"https://{S.host}/careers/vacancies"
CARD = re.compile(r'(?s)<div class="job-card">(.*?)(?=<div class="job-card">|</section>|\Z)')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes", "posts"), "sweep": ("list",)}


def card(block):
    """The record of one card, or None when it does not read."""
    title = re.search(r"(?s)<h3>(.*?)</h3>", block)
    link = re.search(r'href="(https://recruitment\.nakuru\.go\.ke/jobs/([\w-]+))"', block)
    spans = [flat(x) for x in re.findall(r"(?s)<span>(.*?)</span>", block)]
    posts = next((int(m.group(1)) for x in spans for m in [re.search(r"(\d+) Positions?\b", x)] if m), None)
    closes = next((d for x in spans if not re.search(r"Positions?\b", x) for d in [a_date(x)] if d), None)
    if not title or not link or posts is None or closes is None:
        return None
    group = re.search(r"(?s)<p>\(?\s*Job Group\s*(\w+)\s*\)?</p>", block)
    pay = re.search(r'(?s)<div class="salary">(.*?)</div>', block)
    pay = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", flat(pay.group(1)))] if pay else []
    words = [re.sub(r"^\W+", "", x) for x in spans]
    return declare({
        "source": "nakuru", "country": "KE", "ledger_id": f"nakuru:{link.group(2)}", "id": link.group(2), "url": link.group(1),
        "title": scrub(title.group(1)), "employer": "Nakuru County Public Service Board", "location": "Nakuru County",
        "job_group": group.group(1) if group else None, "posts": posts,
        "terms": next((x for x in words if re.fullmatch(r"Permanent and Pensionable|Contract|Casual", x)), None),
        "advertisement": next((x for x in words if re.fullmatch(r"External|Internal", x)), None),
        "salary_min": min(pay) if pay else None, "salary_max": max(pay) if pay else None, "salary_currency": "KES" if pay else None,
        "posted": None, "closes": closes.isoformat(),
    })


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, page = get(LIST)
    m = re.search(r"AVAILABLE VACANCIES\s*\((\d+)\)", flat(page)) if code == 200 else None
    if not m:
        S.die(f"{LIST}: HTTP {code}, no «AVAILABLE VACANCIES (N)» — the page did not read; this is not an empty board.", EXIT_PARTIAL)
    stated, blocks = int(m.group(1)), CARD.findall(page)
    got = [card(b) for b in blocks]
    rows = {r["id"]: r for r in got if r}
    keep, posts, emitted = Open(today or today_utc(), max_age=a.max_age), 0, 0
    for r in rows.values():
        if keep.keep(r["closes"], None):
            emit(r)
            emitted += 1
            posts += r["posts"]
    missed = got.count(None)
    S.note(f"{len(rows)} advert(s) read, the page states {stated}: **{emitted} emitted** for {posts} posts; {missed} card(s) did not read.")
    S.note(keep.said())
    if not stated and not blocks:
        S.note("the county states 0 vacancies: no campaign is open today. That is its own word, not a reading failure.")
    if missed or len(rows) != stated:
        S.die(f"{len(rows)} advert(s) read against {stated} stated — the difference is not explained.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Nakuru County Public Service Board, Kenya: the open vacancies of one page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy the county's page holds, in one request")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
