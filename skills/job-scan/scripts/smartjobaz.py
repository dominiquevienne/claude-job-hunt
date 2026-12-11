#!/usr/bin/env python3
"""SmartJob.az (`smartjob.az`, Azerbaijan): a general board (#2288).

  smartjobaz.py list [--max-adverts N | --full] [--max-age DAYS]

The list page shows 20 adverts and loads the rest by script, so the run reads the declared sitemap of adverts, then opens each
advert for its `JobPosting`. **By default the 100 entries changed last**; `--full` opens them all, about 800 requests and 27
minutes. The sitemap's date is the last change, not the posting: an advert of September can carry today's date there.

Most adverts give no closing date: they are emitted up to 60 days after `datePosted`, which the board writes on each.
The sitemap index also names CVs: only its files of adverts are read. The address to apply to is never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _ldjson import label, one, postings
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, entries, flat, sample_line, scrub

S = Site("smartjob-az", "smartjob.az", "az")
INDEX = f"https://{S.host}/sitemap.xml"
JOBS = re.compile(r"https://smartjob\.az/sitemaps/jobs/\d+")
ADVERT = re.compile(r"https://smartjob\.az/vakansiyalar/([\w-]+)")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def record(url, slug, page):
    """One advert, or None without its `JobPosting` or its posting day."""
    p = next(iter(postings(page)), None)
    posted = day((p or {}).get("datePosted"))
    if not p or not posted or not label(p.get("title")):
        return None
    closes, address = day(p.get("validThrough")), one(one(p.get("jobLocation")).get("address"))
    kinds = p.get("employmentType")
    return declare({
        "source": "smartjob-az", "country": label(address.get("addressCountry")) or "AZ", "ledger_id": f"smartjob-az:{slug}", "id": slug,
        "url": url, "title": scrub(label(p.get("title"))), "employer": scrub(label(p.get("hiringOrganization"))),
        "location": scrub(label(address.get("addressLocality"))), "occupation": scrub(label(p.get("occupationalCategory"))),
        "employment_type": [kinds] if isinstance(kinds, str) else kinds or None,
        "posted": posted.isoformat(), "closes": closes.isoformat() if closes else None,
    }, never_emitted=contacts_in(flat(label(p.get("description")) or "")))


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, xml = get(INDEX)
    files = [u for u, _ in entries(xml) if JOBS.fullmatch(u)] if code == 200 else []
    found, failed = {}, []
    for f in files:
        code, xml = get(f)
        got = entries(xml) if code == 200 else []
        if not got:
            failed.append(f"{f} (HTTP {code})")
        for u, mod in got:
            m = ADVERT.fullmatch(u)
            if m:
                found[m.group(1)] = (u, mod or "")
    if not found:
        S.die(f"{INDEX}: HTTP {code}, no advert in {len(files)} file(s) of adverts — this is not an empty board.", EXIT_PARTIAL)
    order = sorted(found, key=lambda k: found[k][1], reverse=True)
    todo = order if a.full else order[:a.max_adverts]
    keep, emitted, gone = Open(today or today_utc(), max_age=a.max_age), 0, 0
    for slug in todo:
        code, page = get(found[slug][0])
        if code in (404, 410):
            gone += 1
            continue
        r = record(found[slug][0], slug, page) if code == 200 else None
        if r is None:
            failed.append(f"{slug} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{sample_line(len(todo), len(order))}: **{emitted} emitted**; {gone} gone, {len(failed)} did not read.")
    S.note(keep.said())
    if failed:
        S.die(f"did not read: {', '.join(failed[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="SmartJob.az, Azerbaijan: the adverts of its declared sitemap.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the adverts changed last, each opened for its dates")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--max-adverts", type=int, default=100, help="adverts to open (default 100)")
    g.add_argument("--full", action="store_true", help="open every advert of the sitemap")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
