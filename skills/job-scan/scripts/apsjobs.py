#!/usr/bin/env python3
"""APSJobs (`www.apsjobs.gov.au`): the central board of the Australian Public Service. Issue #2543.

  apsjobs.py list [--query "data"] [--pages 40] [--max-age 60] [--limit N]

THE ROUTE is the request the site's own search page sends. The site is a Salesforce community
(Aura): `/s/job-search` posts `aura.ApexAction.execute` to `/s/sfsites/aura`, class
`aps_jobSearchController`, method `retrieveJobListings`, with a `filter` (a JSON string: the
search words, the filters, `offset`). The answer is JSON: `jobListingCount` (the whole count),
`jobListings` (15 a page) and `newOffset`. Nobody signs in; no key.

Aura wants the framework's build id (`fwuid`) and the community app's id in its context. Both
change when Salesforce ships a release, so a run reads them first from the page `/s/`, where they
are written in the addresses of the page's own scripts. One GET, then one POST a page.

THE RECORD: id, title, agency, place, posted and closing day, the type and status of the job,
the APS classification, the category, and the pay (dollars a year). The address is
`/s/job-details?Id=<id>`; no job page is opened. **The contact officer's name, telephone and
e-mail come with every record: none of them leaves**, and `withheld_fields` names them.

The list comes newest first («Posted Date (Newest First)», the page's default). **A pass reads it
to the stated count and never stops on age**: every job carries a closing day, and a job that has
not closed is open however long ago it was posted (`_adverts.verdict`) -- on 2026-12-20, 170 of the
559 were posted more than 60 days before, the oldest on 2023-07-05, all still open.

Measured for #2543, 2026-12-20 09:0x–09:3xZ.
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

HOST = "www.apsjobs.gov.au"
SOURCE = "apsjobs"
ROOT = f"https://{HOST}/s/"
AURA = f"https://{HOST}/s/sfsites/aura?r=1&aura.ApexAction.execute=1"
DETAIL = f"https://{HOST}/s/job-details?Id="
PAGES = 40
PER = 15
FWUID = re.compile(r"%22fwuid%22%3A%22([A-Za-z0-9_-]+)%22")
APP = re.compile(r"APPLICATION%40markup%3A%2F%2Fsiteforce%3AcommunityApp%22%3A%22([A-Za-z0-9_-]+)%22")
JOB_ID = re.compile(r"^[A-Za-z0-9]{15,18}$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# The filter the search page sends, every field as it sends it on load.
FILTER = ("searchString", "salaryFrom", "salaryTo", "closingDate", "positionInitiative", "classification",
          "securityClearance", "officeArrangement", "duration", "department", "category", "opportunityType",
          "employmentStatus", "state", "sortBy", "offset", "offsetIsLimit", "lastVisitedId", "daysInPast", "name",
          "type", "notificationsEnabled", "savedSearchId")

# Each record carries the contact officer. The name identifies, the rest reaches: none leaves.
CONTACTS = (("jobContact", "contact:name"), ("jobContactPhone", "contact:phone"),
            ("jobContactEmail", "contact:email"), ("selectionCriteriaEmail", "selection_criteria:email"))

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AU")


def gate(url):
    """The guard before every request, the GET of `/s/` and each POST: the rules, then this host only."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_UNKNOWN)
    if not a["allowed"]:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        READER.die(f"{url}: not {HOST} -- never sent", _adverts.EXIT_REFUSED)
    return a


READER.gate = gate              # the reader's GET passes here too


def context_of(page):
    """`(fwuid, app)` read in the page `/s/`, or `None`."""
    f, a = FWUID.search(page or ""), APP.search(page or "")
    return (f.group(1), a.group(1)) if f and a else None


def form(ctx, offset, words=None, now=None):
    """The form fields of one `retrieveJobListings` request."""
    flt = dict.fromkeys(FILTER)
    flt.update(searchString=words or None, offset=offset, offsetIsLimit=False)
    now = now or datetime.datetime.now(datetime.timezone.utc)
    action = {"id": "1;a", "descriptor": "aura://ApexActionController/ACTION$execute", "callingDescriptor": "UNKNOWN",
              "params": {"namespace": "", "classname": "aps_jobSearchController", "method": "retrieveJobListings",
                         "params": {"filter": json.dumps(flt, separators=(",", ":")) + "&requested=" + now.isoformat()},
                         "cacheable": False, "isContinuation": False}}
    context = {"mode": "PROD", "fwuid": ctx[0], "app": "siteforce:communityApp",
               "loaded": {"APPLICATION@markup://siteforce:communityApp": ctx[1]}, "dn": [], "globals": {}, "uad": True}
    return {"message": json.dumps({"actions": [action]}, separators=(",", ":")),
            "aura.context": json.dumps(context, separators=(",", ":")),
            "aura.pageURI": "/s/job-search", "aura.token": "null"}


def post(url, fields):
    """(HTTP code, text), through the reader's guard and pace; a transport failure is code 0."""
    gate(url)
    READER.pace.wait()
    req = urllib.request.Request(wire_url(url), data=urllib.parse.urlencode(fields).encode(), method="POST", headers={
        "User-Agent": UA, "Accept-Language": READER.lang, "Accept-Encoding": "gzip",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, EOFError) as e:
        READER.note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def page_of(body):
    """`(listings, count)` of one answer, or `None` when it is not a successful search answer."""
    try:
        got = json.loads(body or "")
        act = got["actions"][0]
        val = act["returnValue"]["returnValue"]
        jobs, count = val["jobListings"], val["jobListingCount"]
    except (ValueError, KeyError, IndexError, TypeError):
        return None
    if act.get("state") != "SUCCESS" or not isinstance(jobs, list) or not isinstance(count, int):
        return None
    return jobs, count


def parts(s):
    return [x for x in (text(p) for p in (s or "").split(";")) if x]


def money(v):
    try:
        n = int(float(v))
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def row_of(j):
    """One job, or `None` when the record lacks a usable id, title or posted day."""
    if not isinstance(j, dict):
        return None
    ident, title, posted = str(j.get("jobId") or ""), text(j.get("jobName") or ""), str(j.get("jobPostedDate") or "")
    if not JOB_ID.match(ident) or not title or not DAY.match(posted):
        return None
    closes = str(j.get("jobCloseDate") or "")
    low, high = money(j.get("jobSalaryFrom")), money(j.get("jobSalaryTo"))
    tags = parts(j.get("jobStatus")) + parts(j.get("jobClassification"))
    held = [name for key, name in CONTACTS if _adverts.filled(j.get(key))]
    r = {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{ident}", "id": ident, "url": DETAIL + ident,
         "title": title, "employer": text(j.get("departmentName") or "") or None,
         "place": text(j.get("jobLocation") or "") or None, "posted": posted,
         "closes": closes if DAY.match(closes) else None,
         "employment_type": ", ".join(parts(j.get("jobType"))) or None, "field": text(j.get("jobCategory") or "") or None,
         "salary_min": low, "salary_max": high, "salary_currency": "AUD" if low or high else None,
         "salary_unit": "YEAR" if low or high else None, "tags": tags or None,
         "description_chars": len(text(j.get("jobDescription") or "") or ""), "withheld_fields": held}
    if withheld_a_contact(held):
        r["contacts_withheld"] = True
    return r


def cmd_list(a, get=None, send=None, today=None):
    get, send = get or READER.get, send or post
    today = today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, page = get(ROOT)
    ctx = context_of(page) if code == 200 else None
    if not ctx:
        READER.die(f"{ROOT}: HTTP {code}, no Aura build id in the page -- the site changed shape, or did not answer.")
    since = (today - datetime.timedelta(days=a.max_age)).isoformat()   # binds only a job without a closing day
    seen = set()
    n = dict.fromkeys(("passes", "pages", "read", "broken", "unread", "closed", "old", "repeated", "emitted"), 0)
    counts = []
    for words in (a.query or [None]):
        n["passes"] += 1
        stop = "the page cap"
        for p in range(a.pages):
            code, body = send(AURA, form(ctx, p * PER, words))
            got = page_of(body) if code == 200 else None
            if got is None:
                n["unread"] += 1
                stop = f"page {p + 1}, HTTP {code}" + (", not a search answer" if code == 200 else "")
                break
            jobs, count = got
            if p == 0:
                counts.append(count)
            n["pages"] += 1
            if not jobs:
                stop = "an empty page: the end of the list"
                break
            for j in jobs:
                n["read"] += 1
                r = row_of(j)
                if r is None:
                    n["broken"] += 1
                    continue
                if r["id"] in seen:
                    n["repeated"] += 1
                    continue
                seen.add(r["id"])
                v = _adverts.verdict(r, today, a.max_age)
                if v:
                    n[v] += 1
                    continue
                if a.limit and n["emitted"] >= a.limit:
                    continue
                n["emitted"] += 1
                _adverts.emit(r)
            if (p + 1) * PER >= count:
                stop = "the stated count"
                break
        READER.note(f"pass {n['passes']}" + (f" ({words!r})" if words else "") + f": stopped at {stop}")
    if not n["pages"]:
        READER.die(f"{AURA}: no page of the search read -- a misreading, not an empty board.")
    READER.note(f"{n['pages']} page(s) of {PER} read over {n['passes']} pass(es), {n['read']} job(s); the site states "
                f"{', '.join(map(str, counts))}; set aside: {n['closed']} closed, "
                f"{n['old']} without a closing day and posted before {since}, {n['repeated']} met twice; {n['broken']} record(s) that do not read, "
                f"{n['unread']} page(s) unread; **{n['emitted']} job(s) emitted**.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="APSJobs (www.apsjobs.gov.au), Australia: the jobs of the Australian "
                                            "Public Service, read through the site's own search.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of the search, newest first")
    s.add_argument("--query", action="append", default=[],
                   help="search words, sent to the site as its own search does; one pass per --query")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} a pass ({PAGES})")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE, help="a job WITHOUT a closing day is set aside when posted more than N days ago (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
