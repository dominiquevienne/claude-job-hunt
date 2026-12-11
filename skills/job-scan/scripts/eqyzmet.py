#!/usr/bin/env python3
"""Kazakhstan's civil-service vacancies (`eqyzmet.gov.kz`), the state's own portal (#2284).

  eqyzmet.py list [--pages N] [--max-age DAYS]

The page loads its list by a POST that any visitor sends, without a token or a key: `/api/vacancies/common`, page number and filter.
The run sends the same, 50 vacancies a page and one request every 3 seconds, and compares with the total the answer states.

**APPLICATIONS ARE OPEN FOR A FEW DAYS ONLY, OFTEN TWO, AND USUALLY NOT YET.** `opens` and `closes` are the first and the last day to
apply; `applications` says «not yet open» or «open» on the day of the run. Closed ones are counted, never emitted.

- A contest reserved to serving officials («внутренний») is counted apart, never emitted.
- A post vacant for a time says until when: `temporary_until`.
- Dates are kept as written, in Kazakhstan's own day.
- The names of the body's contacts, their e-mails and telephones are in the answer: never emitted. No account is needed to read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re

from _open import Open, add_max_age, day
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("eqyzmet", "eqyzmet.gov.kz", "ru", own=3.0)
API = f"https://{S.host}/api/vacancies/common"
SIZE = 50
CONTACT = re.compile(r"@|(?:\+7|\b8)[\s(-]*7\d\d")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "opens", "closes"), "sweep": ("list",)}


def today_there():
    """The day in Kazakhstan, five hours ahead: a contest that closed there at midnight is closed."""
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)).date()


def post(v):
    """The name of a post. Its staff number («№12-04-07») looks like a telephone and is not one."""
    return (scrub(v) if CONTACT.search(v or "") else flat(v)) or None


def name(v, lang="Ru"):
    v = v if isinstance(v, dict) else {}
    return scrub(v.get("name" + lang) or v.get(f"full{lang}Name"))


def internal(v):
    contest = v.get("competitionData") or {}
    return "внутрен" in (name(contest.get("typeConcurs")) or "").lower()


def record(v, today):
    """The record of one vacancy, or None without its code, its title or its closing day."""
    posted, opens, closes = (day(v.get(k)) for k in ("dateOpen", "vacanciesDateStart", "vacanciesDateEnd"))
    title, code, until = post(v.get("profnoteRu") or v.get("profnoteKz")), v.get("code"), day(v.get("temporarilyVacant"))
    if not code or not title or not closes:
        return None
    body = v.get("organisation") or {}
    took = [n for n, k in (("contact:email", "contactEmail"), ("contact:telephone", "contactPhone")) if v.get(k)]
    took += [n for n, k in (("email", "email"), ("telephone", "phoneNumber"), ("premises:street", "addressRu")) if body.get(k)]
    return declare({
        "source": "eqyzmet", "country": "KZ", "ledger_id": f"eqyzmet:{code}", "id": code, "url": f"https://{S.host}/#/main/vacancy/actual/{code}",
        "title": title, "title_kk": post(v.get("profnoteKz")), "employer": name(body) or name(body, "Kz"), "department": name(v.get("subdivision")),
        "location": name(v.get("vacancyRegion")), "category": name(v.get("category")), "profession": name(v.get("vacancyProfession")),
        "salary_min": v.get("salaryMin") or None, "salary_currency": "KZT" if v.get("salaryMin") else None, "temporary_until": until.isoformat() if until else None,
        "posted": posted.isoformat() if posted else None, "opens": opens.isoformat() if opens else None, "closes": closes.isoformat(),
        "applications": "not yet open" if opens and opens > today else "open",
    }, never_emitted=took)


def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_there()
    seen, again, aside, missed, failed, total, last, n = {}, 0, 0, 0, [], None, 1, 0
    while n < min(a.pages or last, last):
        code, page = get(API, query={"pageNumber": n, "size": SIZE, "filter": {"stateId": [2], "isTester": False}})
        try:
            d = json.loads(page) if code == 200 else None
        except ValueError:
            d = None
        got = d.get("content") if isinstance(d, dict) else None
        n += 1
        if n == 1:
            if not isinstance(got, list) or not isinstance(d.get("totalElements"), int) or (d["totalElements"] and not got):
                S.die(f"{API}: HTTP {code}, no list with a stated total — the answer did not read; this is not an empty board.", EXIT_PARTIAL)
            total = d["totalElements"]
            last = max(1, -(-total // SIZE))
        elif not got:
            failed.append(f"page {n} (HTTP {code}); the pages after it were not asked")
            break
        for v in got:
            if v.get("code") in seen:
                again += 1
                continue
            seen[v.get("code")] = None
            if internal(v):
                aside += 1
                continue
            seen[v.get("code")] = r = record(v, today)
            missed += r is None
    keep, emitted, waiting = Open(today, max_age=a.max_age), 0, 0
    for r in filter(None, seen.values()):
        if keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
            waiting += r["applications"] == "not yet open"
    S.note(f"{n} of {last} page(s) read, {len(seen)} vacancies of the {total} the portal states: **{emitted} emitted, {waiting} of them not yet open to "
           f"applications**; {again} seen twice, {aside} reserved to serving officials, {missed} did not read." + (f" {last - n} page(s) not read." if n < last else ""))
    S.note(keep.said())
    if failed or missed:
        S.die(f"{missed} vacancies did not read; {', '.join(failed) or 'no page failed'}.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Kazakhstan's civil-service vacancies, from the state portal.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every published vacancy, 50 a page")
    s.add_argument("--pages", type=int, default=0, help="stop after N pages (default: all; the portal had 27 on 2026-12-10)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 0:
        p.error("--pages: 0 for all, or a number")
    a.fn(a)


if __name__ == "__main__":
    main()
