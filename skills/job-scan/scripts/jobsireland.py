#!/usr/bin/env python3
"""Fetch Irish ads from JobsIreland — the state board, where more than half the ads
are not jobs.

Ireland's public employment service, run by the Department of Social Protection.

**REBUILT 2026-12-07 (#1464).** The board moved to a vendor's single-page app (Angular,
build `2.23.0-dsp.3`; the page's own app-link meta tags still name another customer of
the same platform, Malaysia's MyFutureJobs). **Every path now answers 200 with the same
38 436-byte shell** — the old `/Jobsireland.API/JobsIreland/BrowseJobs` fragment,
`/en-US/job-Details`, `sitemap.xml` and even `robots.txt`. The data is the app's own API,
on the same host, read from its bundle (`apiBasePath: "/api"`) and measured that day:

  GET /api/jobs?offset=<n>&limit=<m>[&positionTitle=…][&location=…]
       → {totalCount, resultCount, data[], facets[]} — 4 069 stated, 100 a page
  GET /api/jobs/<id>              → one advert, with `jobDescription`
  the public page of an advert    → https://jobsireland.ie/search-jobs?jobId=<id>
                                    (the site's own share URL, `/assets/config`)

**`robots.txt` is the app shell, not a rules file.** `_robots` reads it as
`unrecognised`: no rule written, `allowed: True`, `certain: False`. That is a policy on an
absence, and it is said on every run rather than assumed.

FILTERS THAT ECHO THE WHOLE BOARD. `what`, `where`, `keyword`, `searchKey`,
`vacancyType` and `filters=VACANCY_TYPE==VTY1` were all ACCEPTED and all answered the
full 4 069 — a filter that fails towards everything looks like a success. Measured to
narrow: `positionTitle` (developer → 10) and `location` (Dublin → 811). The ad type is
therefore filtered HERE, and the run says so.

MORE THAN HALF THIS BOARD IS NOT ORDINARY EMPLOYMENT. The API's own facet, 2026-12-07:

    VTY1  Paid Position                                   1 648
    VTY4  Community Employment Programme (CE)             2 371
    VTY3  Work Placement and Experience Programme (WPEP)     47
    VTY2  Apprenticeship                                       3      = 4 069, the total

**CE is a state work-placement scheme** — part-time supervised placement for long-term
unemployed people, paid on a social-welfare rate, entered through an Intreo office rather
than by applying to an employer. `offer_kind` carries it on every card, and every run
prints the split.

THE LEDGER KEY CHANGED WITH THE PLATFORM. The API's `id` is a 32-character hex string;
the old numeric `JobId` is gone from every answer. Rows keyed before 2026-12 do not match
rows keyed after — the same advert may be proposed once more.

Usage:
  jobsireland.py count --location Dublin
  jobsireland.py search --location Dublin --limit 40
  jobsireland.py search --keyword developer --kind job

Output: one JSON object per line.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

from _pace import Pace
from _robots import allowed as robots_allowed, full_path
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobsireland.ie"
BASE = f"https://{HOST}"
API = BASE + "/api/jobs"
AD_URL = BASE + "/search-jobs?jobId={}"
PAGE_MAX = 100        # the API answers 100 whatever larger limit is asked

# `vacancyType` → what the ad actually is. The names are the API's own facet labels.
KINDS = {
    "VTY1": ("job", "Paid Position — an ordinary paid vacancy"),
    "VTY2": ("apprenticeship", "Apprenticeship"),
    "VTY3": ("wpep", "Work Placement and Experience Programme — a state placement, "
                     "not an employment contract"),
    "VTY4": ("ces", "Community Employment Programme — a state work-placement for "
                    "long-term unemployed people, entered through an Intreo office, "
                    "paid on a social-welfare rate"),
}

# #1398 T5: what a `search` run must produce to count as working — measured LIVE on
# 2026-12-07 after the rebuild (#1464): title, url, ledger_id filled on every record.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}

_PACE = Pace(HOST, own=0.5)   # the host's rules file is the app shell: no Crawl-delay


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobsireland] {msg}", file=sys.stderr)


_SAID = False


def _robots_gate(url, exit_code=7):
    """Ask before fetching — per host and per path. Issues #100, #101."""
    global _SAID
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", 8)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", exit_code)
    if not _SAID and a.get("certain") is False:
        _SAID = True
        note("this host's robots.txt is the app's HTML shell, not a rules file — no "
             "rule is written, so none is obeyed, and that is an absence, not a "
             "permission established (`certain: false`).")


def get_json(url):
    _robots_gate(url)
    _PACE.wait()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            raw = r.read()
            code = r.getcode()
    except urllib.error.HTTPError as e:
        die(f"{url}: HTTP {e.code}", 3 if e.code in (404, 410) else 2)
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {e}")
    try:
        return json.loads(raw.decode("utf-8"))
    except ValueError:
        die(f"{url}: HTTP {code}, {len(raw)} bytes that are not JSON — on this host every "
            f"unknown path answers the app's HTML shell, so the API route has moved. A "
            f"reading fault, not an empty board.")


def query(a, offset, limit):
    p = {"offset": offset, "limit": limit}
    if a.keyword:
        p["positionTitle"] = a.keyword
    if a.location:
        p["location"] = a.location
    return API + "?" + urllib.parse.urlencode(p)


def describe(a):
    bits = []
    if a.keyword:
        bits.append(f"keyword={a.keyword!r}")
    if a.location:
        bits.append(f"location={a.location!r}")
    if a.kind:
        bits.append(f"kind={a.kind}")
    return " ".join(bits) or "(the whole board)"


def split_of(d):
    """The board's own split by ad type, from the VACANCY_TYPE facet."""
    for f in d.get("facets") or ():
        if f.get("id") == "VACANCY_TYPE":
            return {KINDS.get(o.get("id"), (o.get("id"),))[0]: o.get("numberOfMatches")
                    for o in f.get("options") or ()}
    return {}


def card(x):
    loc = x.get("location") if isinstance(x.get("location"), dict) else {}
    kind, kind_note = KINDS.get(x.get("vacancyType"), ("unknown", None))
    emp = x.get("employmentType") if isinstance(x.get("employmentType"), dict) else {}
    return {
        "id": x.get("id"),
        "ledger_id": f"jobsireland:{x['id']}" if x.get("id") else None,
        "url": AD_URL.format(x["id"]) if x.get("id") else None,
        "reference": x.get("referenceNumber"),
        "title": (x.get("positionTitle") or "").strip() or None,
        # The board can hide the employer; then the name is not emitted.
        "company": None if x.get("hideCompanyInformation") else (x.get("companyName") or None),
        # **What the ad actually is.** More than half this board is a state placement
        # scheme rather than a job — see the module docstring.
        "offer_kind": kind,
        "offer_kind_note": kind_note,
        "vacancy_type_id": x.get("vacancyType"),
        "location_text": ", ".join(v for v in (loc.get("CITY"), loc.get("COUNTY")) if v) or None,
        "county": loc.get("COUNTY"),
        "postcode": loc.get("POSTAL_CODE"),
        "employment_type": emp.get("name"),
        "published": (x.get("datePosted") or "")[:10] or None,
        "closes": (x.get("dateClosed") or "")[:10] or None,
    }


def cmd_count(a):
    d = get_json(query(a, 0, 1))
    if not isinstance(d.get("totalCount"), int):
        die("no totalCount in the answer — a reading fault, not an empty board.")
    out = {"query": describe(a), "matches": d["totalCount"], "by_kind": split_of(d)}
    if a.kind:
        out["matches_of_kind"] = out["by_kind"].get(a.kind)
    print(json.dumps(out, ensure_ascii=False))


def cmd_search(a):
    size = max(1, min(a.page_size, PAGE_MAX))
    first = get_json(query(a, 0, size))
    total = first.get("totalCount")
    if not isinstance(total, int):
        die("no totalCount in the answer — a reading fault, not an empty board.")
    note(f"{total} ads match — {describe(a)}; the board's own split: "
         + ", ".join(f"{k} {v}" for k, v in split_of(first).items()))
    kinds = collections.Counter()
    seen, kept, read, offset, d = set(), 0, 0, 0, first
    while True:
        items = d.get("data") or []
        fresh = 0
        for x in items:
            c = card(x)
            if not c["ledger_id"] or c["ledger_id"] in seen:
                continue
            seen.add(c["ledger_id"])
            fresh += 1
            read += 1
            kinds[c["offer_kind"]] += 1
            if a.kind and c["offer_kind"] != a.kind:
                continue
            print(json.dumps(c, ensure_ascii=False))
            kept += 1
            if a.limit and kept >= a.limit:
                break
        offset += len(items)
        # A page that adds nothing new has not advanced, whatever it says.
        if not fresh or offset >= total or (a.limit and kept >= a.limit):
            break
        d = get_json(query(a, offset, size))
    note(f"{kept} ads returned of {read} read, out of {total} matching"
         + (f" — the ad type is filtered HERE: the API echoes the whole board for every "
            f"type filter tried" if a.kind else ""))
    note("what they are: " + ", ".join(f"{k} {v}" for k, v in kinds.most_common())
         + ". `ces` is the Community Employment Programme — a state placement entered "
           "through an Intreo office, not a job you apply to; `wpep` is the Work Placement "
           "and Experience Programme. Only `job` is ordinary employment.")
    if not a.kind and kinds.get("ces", 0) > kinds.get("job", 0):
        note("more than half of what was returned is a placement scheme rather than a job. "
             "Pass --kind job to keep ordinary vacancies only.")


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, h in (("count", cmd_count, "how many match"),
                        ("search", cmd_search, "read the ads")):
        c = sub.add_parser(name, help=h)
        c.add_argument("--location", help="free text — Dublin, Cork, a county")
        c.add_argument("--keyword", help="free text in the title (the API's positionTitle)")
        c.add_argument("--kind", choices=("job", "ces", "wpep", "apprenticeship"),
                       help="keep one kind only. **`job` is the one that is ordinary "
                            "employment** — `ces` and `wpep` are state placement schemes")
        if name == "search":
            c.add_argument("--limit", type=int)
            c.add_argument("--page-size", type=int, default=PAGE_MAX, dest="page_size",
                           help=f"up to {PAGE_MAX}; the API answers no more")
            c.add_argument("--delay", type=float, default=0.5,
                           help="kept for compatibility; pacing is `_pace`'s")
        c.set_defaults(func=fn)
    a = p.parse_args()
    if a.cmd == "search" and not (a.location or a.keyword or a.limit or a.kind):
        die("give --location, --keyword, --kind or --limit. Without one the sweep is "
            "the whole board, and more than half of it is placement schemes rather "
            "than jobs.")
    a.func(a)


if __name__ == "__main__":
    main()
