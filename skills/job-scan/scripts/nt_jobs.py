#!/usr/bin/env python3
"""NTG Jobs (`jobs.nt.gov.au`): the jobs of the Northern Territory Public Sector. Issue #2564.

  nt_jobs.py list [--query "nurse"] [--max-age 60] [--limit N]

THE ROUTE is the search page's own request: `POST /Home/Search` with the page's model as JSON, every field
`null` (the search on load), or `Keyword` set to the words of `--query`. The answer holds EVERY matching job
at once (`data`, 235 on 2026-12-20): there is no page to turn. The page's script sends no token with it, so it
is a public POST (the owner's Q60). `robots.txt` refuses `/services/` and `/Home/DownloadAttachment` only.

THE RECORD: title, agency, section, vacancy type, locations, the posting time (`dateAdded`) and the closing
day (`closingDate`, «29/06/2028»). The **salary** is the range the site writes in brackets after the
package («Remuneration Package $113,663 - $161,130 (including salary $96,180 - $136,997)»): the salary,
never the package, which includes superannuation. A job the site marks **cancelled** (`isCanceled`) is set
aside. A «Register of Interest» has no closing day (tag `register of interest`), so `--max-age` binds it.

NEVER: the contact officer (`contactPerson` names a person with a phone and an e-mail): only the fact that it
was there leaves (`withheld_fields`). The job's description leaves as its length. No job page is opened; the
address is `/Home/JobDetails?rtfId=<id>`, as the page's own «Email to a friend» writes it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import urllib.error
import urllib.parse
import urllib.request

import _adverts
import _gated  # #1607: redirects follow only where the rules allow the target
from _adverts import text
from _decode import decode_body, decompress_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact

HOST = "jobs.nt.gov.au"
SOURCE = "nt_jobs"
SEARCH = f"https://{HOST}/Home/Search"
DETAIL = f"https://{HOST}/Home/JobDetails?rtfId="
DARWIN = datetime.timezone(datetime.timedelta(hours=9, minutes=30))
STAMP = re.compile(r"^/Date\((\d{10,14})\)/$")
CLOSE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
SALARY = re.compile(r"\(including salary \$([\d,]+(?:\.\d+)?) - \$([\d,]+(?:\.\d+)?)\)")
YEARLY = 10000
REGISTER = "Register of Interest"

# The model the page sends, every field as it sends it on load (its three option lists set to null, as it does).
MODEL = ("AgencyList", "CategoryList", "LocationsList", "VacanycyTypeList", "VacancyNumber", "Keyword",
         "SelectedAgencyList", "SelectedCategoryList", "SelectedLocationsList", "RemunerationRangeFrom",
         "RemunerationRangeTo", "SelectedVacanycyType", "DateAdvertisedAfter", "SalaryRangeFrom", "SalaryRangeTo",
         "JobAlertID", "JobAlertName", "EmailAlert", "results", "jobAlerts")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}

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


def model(words=None):
    m = dict.fromkeys(MODEL)
    m["Keyword"] = words or None
    return m


def post(url, body):
    """(HTTP code, text), through the guard and the pace; a transport failure is code 0."""
    gate(url)
    READER.pace.wait()
    req = urllib.request.Request(wire_url(url), data=json.dumps(body).encode(), method="POST", headers={
        "User-Agent": UA, "Accept-Language": READER.lang, "Accept-Encoding": "gzip", "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, EOFError) as e:
        READER.note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def jobs_of(body):
    """The list of jobs of one answer, or `None` when it is not a successful search answer."""
    try:
        got = json.loads(body or "")
    except ValueError:
        return None
    if not isinstance(got, dict) or got.get("success") is not True or not isinstance(got.get("data"), list):
        return None
    return got["data"]


def stamp_day(said):
    """The Darwin day of a `/Date(ms)/`, or `None`."""
    m = STAMP.match(said or "")
    if not m:
        return None
    return datetime.datetime.fromtimestamp(int(m.group(1)) / 1000, DARWIN).date().isoformat()


def closing(said):
    m = CLOSE.match(said or "")
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def pay(designations):
    """`(min, max)` in dollars a year: the salary in brackets, never the package."""
    m = SALARY.search(designations or "")
    if not m:
        return None, None
    low, high = (int(float(x.replace(",", ""))) for x in m.groups())
    return (low, high) if YEARLY <= low <= high else (None, None)


def held_of(contact):
    """What the contact officer's line carried, named; none of it leaves."""
    c = contact or ""
    held = []
    if re.search(r"[A-Za-z]{2,}", re.sub(r"\S+@\S+", "", c)):
        held.append("contact:name")
    if re.search(r"\d[\d ]{6,}\d", c):
        held.append("contact:phone")
    if re.search(r"\S+@\S+\.\S+", c):
        held.append("contact:email")
    return held


def row_of(j):
    """One job, or `None` when it lacks its id or title."""
    if not isinstance(j, dict):
        return None
    ident = str(j.get("rtfId") or "")
    title = text(j.get("jobTitle") or "") or None
    if not ident.isdigit() or not title:
        return None
    low, high = pay(j.get("getFormattedDesignationList"))
    places = [p for p in (text(x) for x in (j.get("locations") or "").split(",")) if p]
    register = (j.get("formattedClosingDate") or "").strip() == REGISTER
    tags = [x for x in (text(j.get("section") or "") or None, "register of interest" if register else None) if x]
    held = held_of(j.get("contactPerson"))
    r = {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{ident}", "id": ident, "url": DETAIL + ident,
         "title": title, "employer": text(j.get("agency") or "") or None, "place": ", ".join(places) or None,
         "region": "Northern Territory", "posted": stamp_day(j.get("dateAdded")), "closes": closing(j.get("closingDate")),
         "employment_type": text(j.get("vacancyType") or "") or None, "salary_min": low, "salary_max": high,
         "salary_currency": "AUD" if low else None, "salary_unit": "YEAR" if low else None, "tags": tags or None,
         "description_chars": len(text(j.get("primaryObjective") or "") or ""), "withheld_fields": held or None}
    if withheld_a_contact(held):
        r["contacts_withheld"] = True
    return r


def cancelled(j):
    return str(j.get("isCanceled")).lower() == "true"


def cmd_list(a, send=None, today=None):
    send, today = send or post, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("passes", "jobs", "broken", "cancelled", "closed", "old", "repeated", "emitted"), 0)
    answered = 0
    for words in (a.query or [None]):
        n["passes"] += 1
        code, body = send(SEARCH, model(words))
        jobs = jobs_of(body) if code == 200 else None
        if jobs is None:
            READER.note(f"pass {n['passes']}" + (f" ({words!r})" if words else "") + f": HTTP {code}, no search answer")
            continue
        answered += 1
        READER.note(f"pass {n['passes']}" + (f" ({words!r})" if words else "") + f": {len(jobs)} job(s) in the answer")
        for j in jobs:
            n["jobs"] += 1
            r = row_of(j)
            if r is None:
                n["broken"] += 1
                if n["broken"] <= 5:
                    READER.note(f"a job that does not read -- rtfId {str(j.get('rtfId') if isinstance(j, dict) else j)[:40]!r}")
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if cancelled(j):
                n["cancelled"] += 1
                continue
            v = _adverts.verdict(r, today, a.max_age)
            if v:
                n[v] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
    if not answered:
        READER.die(f"{SEARCH}: no search answered -- a misreading, not an empty board.")
    READER.note(f"{answered} of {n['passes']} search(es) answered, {n['jobs']} job(s); set aside: {n['cancelled']} "
                f"cancelled, {n['closed']} closed, {n['old']} without a closing day posted more than {a.max_age} days "
                f"ago, {n['repeated']} met twice; {n['broken']} that do not read; **{n['emitted']} job(s) emitted**.")
    if n["broken"] or answered < n["passes"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="NTG Jobs (jobs.nt.gov.au), Australia: the jobs of the Northern Territory "
                                            "Public Sector, through the search page's own request.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="every job the search answers")
    s.add_argument("--query", action="append", default=[],
                   help="search words, sent as the site's own keyword; one search per --query")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="a job WITHOUT a closing day is set aside when posted more than N days ago (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
