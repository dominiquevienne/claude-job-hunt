#!/usr/bin/env python3
"""Health NZ Careers (`jobs.tewhatuora.govt.nz`): the vacancies of Health New Zealand | Te Whatu Ora, the public
health service. Issue #2571.

  healthnz_jobs.py list [--query "nurse"] [--limit N]

THE ROUTE is the list the site's own results page loads: `/jobtools/jn_search_xml.pr_get_jobad_search_filters`, a
GET that `refine-search_wcag.js` sends with the page's search form (`in_organid=19739`, a fresh `in_usid`, the
words in `in_skills`). It answers JSON, **every vacancy in one answer** whatever `in_maxrows` says, with the count
(`RASP.JOBS[0].total[0].count`); a pass is one request, and a pass that brings back fewer than the count is
partial. The results page itself is served without its rows: they are drawn in the browser from this list.
`robots.txt` answers 404: no rules.

THE RECORD: title, agency (the district of Health NZ), place, region, island, contract, the three levels of
expertise, reference, listing day and closing day (`dd-Mon-yyyy`; the `timestamp` beside it carries a wrong
offset, +10:00, and is not read). **«01-Jan-2099» is no closing day**: the standing adverts (talent pools, 38 on
2026-12-20) carry it; they are emitted without `closes`, tagged «Ongoing», and kept whatever their age, since the
site still lists them. A field the platform left as its template (`<OCCUPATION>`, `<MULTIH07C>`) is
no value. Two forms of address: `jncustomsearch.viewFullSingle?…&in_jnCounter=<n>` (its id is `n`) and
`/jobs/<reference>` (its id is the reference; one or two segments, the address quoted as needed: the
site serves `/jobs/19739/KHJ-OT` and `/jobs/HNZ-196`533`). No job page is opened.

THE TERMS (`www.healthnz.govt.nz/disclaimer`, `/copyright`, read 2026-12-20 in a tab): no clause on automation;
the content is under CC BY 4.0, third-party material excepted.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import urllib.parse
import uuid

import _adverts
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the reader's guard asks it)

HOST = "jobs.tewhatuora.govt.nz"
SOURCE = "healthnz_jobs"
ORGAN = "19739"
TOOLS = f"https://{HOST}/jobtools/"
LIST = TOOLS + "jn_search_xml.pr_get_jobad_search_filters"
COUNTER = re.compile(r"^jncustomsearch\.viewFullSingle\?in_organid=\d+&in_jnCounter=(\d+)(?:&|$)")
JOBS = re.compile(r"^/jobs/([^\s/'\"<>?#%]{1,40}(?:/[^\s/'\"<>?#%]{1,40})?)$")   # one or two segments, as served
DAY = re.compile(r"^(\d{2})-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-(\d{4})$")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
TEMPLATE = re.compile(r"^<[A-Z0-9_]+>$")
ONGOING = 2099   # «01-Jan-2099»: the standing adverts (talent pools) carry it in place of a closing day

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-NZ")


def list_url(words=None, usid=None):
    """The list as the results page asks it: its search form, fields left empty omitted."""
    q = {"in_organid": ORGAN, "in_usid": usid or str(uuid.uuid4()), "in_orderby": "dateinput desc", "in_jobdate": "All",
         "in_exact_phrase_match": "Y", "in_maxrows": "50"}
    if words:
        q["in_skills"] = words
    return LIST + "?" + urllib.parse.urlencode(q)


def value(v):
    """A field's text, or `None` when it is empty or still the platform's template."""
    v = text(html.unescape(v)) if isinstance(v, str) else None
    return None if not v or TEMPLATE.match(v) else v


def day(v):
    m = DAY.match(v or "")
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1)))
    except ValueError:
        return None


def jobs_of(body):
    """`(jobs, count)`, or `None` when the answer is not the list."""
    try:
        j = json.loads(body)["RASP"]["JOBS"][0]
        jobs, count = j["jobs"], int(j["total"][0]["count"])
    except (ValueError, KeyError, IndexError, TypeError):
        return None
    return (jobs, count) if isinstance(jobs, list) else None


def row_of(job):
    """One vacancy, or `None` when it lacks its address, title or closing day."""
    if not isinstance(job, dict):
        return None
    href = html.unescape(job.get("href") or "")
    c, j = COUNTER.match(href), JOBS.match(href)
    if c:
        ident, url = c.group(1), f"{TOOLS}jncustomsearch.viewFullSingle?in_organid={ORGAN}&in_jnCounter={c.group(1)}"
    elif j:
        ident, url = j.group(1), f"https://{HOST}/jobs/" + urllib.parse.quote(j.group(1), safe="/")
    else:
        return None
    title, closes, posted = value(job.get("positionTitle")), day(job.get("closedate")), day(job.get("dateposted"))
    if not title or not closes:
        return None
    ongoing = closes.year == ONGOING
    region, island = value(job.get("region")), value(job.get("island"))
    return {"source": SOURCE, "country": "NZ", "ledger_id": f"{SOURCE}:{ident}", "id": ident, "url": url,
            "title": title, "employer": value(job.get("agency")),
            "place": value(job.get("district")) or value(job.get("location")), "region": region,
            "posted": posted.isoformat() if posted else None, "closes": None if ongoing else closes.isoformat(),
            "employment_type": value(job.get("jobtype")), "field": value(job.get("exp2")),
            "reference": value(job.get("jobreference")),
            "tags": [x for x in (value(job.get("exp1")), value(job.get("exp3")), island, "Ongoing" if ongoing else None) if x]
            or None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("passes", "rows", "broken", "short", "closed", "repeated", "emitted"), 0)
    stated, read = [], 0
    for words in (a.query or [None]):
        n["passes"] += 1
        code, body = get(list_url(words))
        got = jobs_of(body) if code == 200 else None
        if got is None:
            READER.die(f"{LIST}: HTTP {code}, " + ("not the list" if code == 200 else "no list") +
                       (f" (pass {words!r})" if words else "") + " -- a misreading, not an empty board.")
        jobs, count = got
        stated.append(count)
        read += 1
        if len(jobs) < count:
            n["short"] += 1
            READER.note(f"pass {n['passes']}: {len(jobs)} vacancies in the answer, {count} stated")
        for job in jobs:
            n["rows"] += 1
            r = row_of(job)
            if r is None:
                n["broken"] += 1
                if n["broken"] <= 5:
                    READER.note("a row that does not read -- " + str((job or {}).get("href") if isinstance(job, dict) else job)[:120])
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if r["closes"] and _adverts.verdict(r, today) == "closed":   # a standing advert the site lists is open
                n["closed"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
    READER.note(f"{read} answer(s) over {n['passes']} pass(es), {n['rows']} row(s); the site states "
                f"{', '.join(str(t) for t in stated)}; set aside: {n['closed']} closed, {n['repeated']} met twice; "
                f"{n['broken']} row(s) that do not read, {n['short']} answer(s) short of their count; "
                f"**{n['emitted']} vacancy(ies) emitted**.")
    if n["broken"] or n["short"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Health NZ Careers (jobs.tewhatuora.govt.nz), New Zealand: the vacancies "
                                            "of Health New Zealand | Te Whatu Ora, read through the list its results page loads.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="every vacancy of the list")
    s.add_argument("--query", action="append", default=[],
                   help="keywords, sent as the site's own search does (in_skills); one pass per --query")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
