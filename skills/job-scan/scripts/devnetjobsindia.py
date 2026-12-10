#!/usr/bin/env python3
"""DevNetJobsIndia (`devnetjobsindia.org`, India): jobs in development and NGOs (#2289).

  devnetjobsindia.py list

ONE REQUEST: `/highlighted_jobs.aspx` holds every «highlighted» advert with its organisation, its place and its last day to apply.
**It is not the whole board**: on 2026-12-10 the declared sitemap held 286 addresses more, without a date.

- **CALLS FOR PROPOSALS, TENDERS AND EXPRESSIONS OF INTEREST ARE NOT JOBS**: told by their title, counted, never emitted. A
  consultant's post stays and carries `consultancy`.
- The list cuts a long title: `title_cut` says so, and the whole title is on the advert.
- The list gives no posting day: `posted` is null.

The terms forbid reproducing or storing the contents without permission: the record holds the facts and the link, never the text.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _closing import a_date
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("devnetjobsindia", "devnetjobsindia.org", "en")
LIST = f"https://{S.host}/highlighted_jobs.aspx"
CALL = re.compile(r"(?i)(?<![a-z])(?:RF[PQA]s?|EOIs?|TOR|tenders?|bids?|quotations?|empanelment)(?![a-z])|\b(?:request|call|invitation)s? for\b|expressions? of interest"
                  r"|\bhiring (?:of )?an? (?:\w+ )?(?:agency|firm|vendor)\b")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "closes"), "sweep": ("list",)}


def cells(page):
    """{n: {field: text}} of the list's numbered spans, and {n: id} of its links."""
    out = {}
    for name, n, v in re.findall(r'(?s)id="ContentPlaceHolder1_grdJobs_lbl(\w+?)_(\d+)">(.*?)</span>', page):
        out.setdefault(int(n), {})[name] = flat(v)
    ids = {int(n): i for n, i in re.findall(r'id="ContentPlaceHolder1_grdJobs_hjJobUrl_(\d+)"[^>]*href="https://devnetjobsindia\.org/jobdescription\.aspx\?job_id=(\d+)"', page)}
    return out, ids


def record(c, ident):
    """The record of one row, or None when it does not read."""
    title, closes = scrub(c.get("JobTitle")), a_date(c.get("ApplyDate"))
    if not title or not ident or not closes:
        return None
    return declare({
        "source": "devnetjobsindia", "country": "IN", "ledger_id": f"devnetjobsindia:{ident}", "id": ident,
        "url": f"https://{S.host}/jobdescription.aspx?job_id={ident}", "title": title, "title_cut": title.endswith("..."),
        "employer": scrub(c.get("JobCo")), "location": scrub(re.sub(r"^Location:\s*", "", c.get("Location") or "")),
        "consultancy": bool(re.search(r"(?i)\bconsultan(?:t|ts|cy|cies)\b", title)), "posted": None, "closes": closes.isoformat(),
    })


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, page = get(LIST)
    found, ids = cells(page) if code == 200 else ({}, {})
    if not found:
        S.die(f"{LIST}: HTTP {code}, no advert — the page did not read; this is not an empty board.", EXIT_PARTIAL)
    keep, emitted, calls, missed, seen = Open(today or today_utc(), max_age=a.max_age), 0, 0, 0, set()
    for n, c in sorted(found.items()):
        if CALL.search(c.get("JobTitle") or ""):
            calls += 1
            continue
        r = record(c, ids.get(n))
        if r is None:
            missed += 1
        elif r["id"] not in seen:
            seen.add(r["id"])
            if keep.keep(r["closes"], None):
                emit(r)
                emitted += 1
    S.note(f"{len(found)} «highlighted» advert(s) on the page: **{emitted} emitted**; {calls} call(s) for proposals or tender(s) set aside; "
           f"{missed} did not read. The site states no total, and its sitemap holds more.")
    S.note(keep.said())
    if missed:
        S.die(f"{missed} advert(s) of {len(found)} did not read.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="DevNetJobsIndia: the «highlighted» adverts of one page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every «highlighted» advert, in one request")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
