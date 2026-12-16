#!/usr/bin/env python3
"""USAJOBS (`data.usajobs.gov`, United States): the federal government's official employment site, read through its
own Search API with the user's key (#2032, the owner's Q42).

    usajobs.py count [--keyword WORD] [--location PLACE]
    usajobs.py list  [--keyword WORD] [--location PLACE] [--max-pages N] [--per-page N]

THE KEY. The API answers only with three headers: `Host`, `User-Agent` set to the e-mail address the key was issued to,
and `Authorization-Key`. Both values come from `_secrets` (`USAJOBS_API_KEY`, `USAJOBS_EMAIL`: the environment, the
workspace's `credentials.env`, or `~/.usajobs.env`), and **neither is ever printed**: no message here carries a header,
and an error names the path asked, never the request. The `User-Agent` is the account's address because the API asks for
it (developer.usajobs.gov, «Search jobs», step 1); it names the person the key was issued to, and the shared opener leaves a
User-Agent that is not ours untouched.

THE TERMS (developer.usajobs.gov/guides/terms-of-service, read 2026-12-16): the data is «Public Data» under an open
licence, which «may be copied, stored, reformatted, adapted, analyzed, published, redistributed»; an API Consumer may not
«Circumvent authentication requirements, rate limits, or other technical safeguards». No clause names robots: the API is the
automated route. They also say that public announcements «may include names and business contact information for agency
points of contact»: those are not emitted, and `withheld_fields` says which ones were dropped (#1959).

THE LIMITS (developer.usajobs.gov/guides/rate-limiting, read 2026-12-16): «Maximum of 500 rows per page», «Maximum of
10,000 rows per query», and the search «Defaults to only "Public" jobs». So `list` asks 500 a page and stops at the
10 000th row; when the API states more than that (`SearchResultCountAll`), the run says how many it could not reach,
and the query is to be narrowed. **The count printed beside every walk is the API's own**, and the run prints
«emitted N of M» against it.

THE ROBOTS GUARD IS NOT CONSULTED, and that is a decision, not an omission. `data.usajobs.gov/robots.txt` closes the
whole host to every agent (`User-agent: *` / `Disallow: /`, read 2026-12-16). The owner settled #100 on 2026-09-04 for
APIs under a key — «Si une API est disponible, on en conclut que l'entrée, si elle est bloquée, l'est techniquement —
jeton, quota. Le check n'est pas de notre ressort.» — and the pilote applied it to this host on 2026-12-16 (#2032): the
publisher issues the key for this host, documents `/api/search`, and licenses the data for reuse. The card declares
`robots: keyed-api`; what stops this route is read in the API's answer (401/403 on the key, the row caps).

No advert page is ever requested: the announcement's address (`PositionURI`) is emitted, not read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _secrets import get as secret_get
from _secrets import missing_note
from _ua import UA
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "data.usajobs.gov"
SEARCH = f"https://{HOST}/api/search"
PER_PAGE = 500            # «Maximum of 500 rows per page»
QUERY_CAP = 10000         # «Maximum of 10,000 rows per query»
EXIT_BROKEN, EXIT_PARTIAL = 2, 6

# Measured LIVE on the trial of 2026-12-16 (see the card): what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

# The agency's points of contact (#1959): kept out of the record, and named when they were there.
CONTACT_KEYS = (("AgencyContactEmail", "e-mail"), ("AgencyContactPhone", "telephone"), ("AgencyContactName", "name"))


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[usajobs] {msg}", file=sys.stderr)


def credentials():
    """The key and the e-mail it was issued to, or a stop that says where to put them. Never echoed."""
    key = secret_get("USAJOBS_API_KEY", "usajobs")
    mail = secret_get("USAJOBS_EMAIL", "usajobs")
    if not key or not mail:
        die(missing_note(["USAJOBS_API_KEY", "USAJOBS_EMAIL"], "usajobs", "USAJOBS", "developer.usajobs.gov/apirequest"))
    return key, mail


_PACE = Pace(HOST, own=2.0)


class Budget:
    """A run never asks more than `cap` pages, whatever the count says."""

    def __init__(self, cap):
        self.cap, self.spent = cap, 0

    def take(self):
        if self.spent >= self.cap:
            return False
        self.spent += 1
        return True


def api(params, creds):
    """One search call: (status, parsed JSON or None). The path is what an error names, never the headers."""
    key, mail = creds
    url = SEARCH + "?" + urllib.parse.urlencode(params)
    _PACE.wait()
    # The API's own identity rule: `User-Agent` is the account's e-mail. Ours travels beside it, so the
    # route still introduces itself (#100: the exemption is from the robots verdict, not from the identity).
    req = urllib.request.Request(url, headers={
        "Host": HOST, "User-Agent": mail, "Authorization-Key": key, "Accept": "application/json",
        "X-Client-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            body = decode_body(r.read(), r.headers)[0]
            try:
                return r.getcode(), json.loads(body)
            except ValueError:
                die(f"/api/search: HTTP {r.getcode()} but the body is not JSON ({len(body)} characters).")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            die(f"/api/search: HTTP {e.code} — the key or the e-mail it was issued to was not accepted. "
                f"Check USAJOBS_API_KEY and USAJOBS_EMAIL (values not shown).")
        return e.code, None
    except (urllib.error.URLError, OSError) as e:
        die(f"/api/search: {type(e).__name__}: {e}")


def first(items, key):
    for it in items or []:
        if isinstance(it, dict) and it.get(key):
            return it.get(key)
    return None


def names(items, key="Name"):
    out = [it.get(key) for it in items or [] if isinstance(it, dict) and it.get(key)]
    return out or None


def record(item):
    """One announcement, from `SearchResultItems[i]`; None when it has no id or no title."""
    oid = str(item.get("MatchedObjectId") or "").strip()
    d = item.get("MatchedObjectDescriptor") or {}
    title = (d.get("PositionTitle") or "").strip()
    if not oid or not title:
        return None
    pay = (d.get("PositionRemuneration") or [{}])[0] or {}
    details = ((d.get("UserArea") or {}).get("Details") or {})
    withheld = [f"{k}:{kind}" for k, kind in CONTACT_KEYS if str(details.get(k) or "").strip()]
    places = d.get("PositionLocation") or []
    rec = {
        "id": oid,
        "ledger_id": f"usajobs:{oid}",
        "url": d.get("PositionURI"),
        "title": title,
        "employer": d.get("OrganizationName"),
        "department": d.get("DepartmentName"),
        "location_text": d.get("PositionLocationDisplay"),
        "cities": names(places, "CityName"),
        "countries": sorted({p.get("CountryCode") for p in places if isinstance(p, dict) and p.get("CountryCode")}) or None,
        "posted": (d.get("PublicationStartDate") or "")[:10] or None,
        "closes": (d.get("ApplicationCloseDate") or "")[:10] or None,
        "salary_min_stated": pay.get("MinimumRange"),
        "salary_max_stated": pay.get("MaximumRange"),
        "salary_interval": pay.get("Description") or pay.get("RateIntervalCode"),
        # `PositionRemuneration` carries no currency field; federal pay is set in US dollars, and this
        # field says so rather than leaving a bare figure (the unit is the board's, not inferred per ad).
        "salary_currency": "USD" if (pay.get("MinimumRange") or pay.get("MaximumRange")) else None,
        "schedule": names(d.get("PositionSchedule")),
        "offering": names(d.get("PositionOfferingType")),
        "grade": names(d.get("JobGrade"), "Code"),
        "categories": names(d.get("JobCategory")),
        "who_may_apply": (details.get("WhoMayApply") or {}).get("Name") if isinstance(details.get("WhoMayApply"), dict) else None,
        "summary": details.get("JobSummary") or d.get("QualificationSummary"),
        "withheld_fields": withheld or None,
    }
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    return rec


def query(a):
    q = {}
    if a.keyword:
        q["Keyword"] = a.keyword
    if a.location:
        q["LocationName"] = a.location
    return q


def result(data):
    sr = (data or {}).get("SearchResult")
    if not isinstance(sr, dict):
        die("/api/search: the answer has no `SearchResult` object — not a search result.")
    return sr


def count_all(sr):
    try:
        return int(sr.get("SearchResultCountAll"))
    except (TypeError, ValueError):
        return None


def cmd_count(a):
    creds = credentials()
    code, data = api(dict(query(a), ResultsPerPage=1, Page=1), creds)
    if code != 200:
        die(f"/api/search: HTTP {code}.")
    n = count_all(result(data))
    print(json.dumps({"query": query(a), "count_all": n}, ensure_ascii=False))


def cmd_list(a):
    creds = credentials()
    per = max(1, min(a.per_page, PER_PAGE))
    budget = Budget(a.max_pages)
    seen, emitted, skipped, stated, page, stopped = set(), 0, 0, None, 0, None
    while True:
        if (page * per) >= QUERY_CAP:
            stopped = "the API's 10 000 rows per query"
            break
        if not budget.take():
            stopped = f"--max-pages {a.max_pages}"
            break
        page += 1
        code, data = api(dict(query(a), ResultsPerPage=per, Page=page), creds)
        if code != 200:
            note(f"page {page}: HTTP {code} — stopped here.")
            stopped = f"HTTP {code} on page {page}"
            break
        sr = result(data)
        if stated is None:
            stated = count_all(sr)
        items = sr.get("SearchResultItems") or []
        for it in items:
            rec = record(it)
            if rec is None:
                skipped += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if len(items) < per or (stated is not None and page * per >= stated):
            break
    of = f"{stated}" if stated is not None else "an unstated number"
    msg = f"emitted {emitted} of {of} (SearchResultCountAll), {page} page(s) of {per}"
    if skipped:
        msg += f"; {skipped} row(s) without an id or a title"
    if stopped:
        msg += f"; stopped by {stopped}"
    note(msg + ".")
    # Measured 2026-12-16: the unfiltered query states exactly 10000, so the count itself may stop at the cap.
    if stated and stated >= QUERY_CAP:
        note(f"the API states {stated}, the {QUERY_CAP} rows one query may return at most (its count may stop there "
             f"too): narrow the query to reach the rest.")
    if not emitted and stated:
        sys.exit(EXIT_BROKEN)
    if stated is not None and emitted < stated:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="USAJOBS: the federal Search API, with the user's key.")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, hlp in (("count", cmd_count, "the API's count for a query, one call"),
                          ("list", cmd_list, "every announcement of a query, 500 a page, up to the API's 10 000")):
        s = sub.add_parser(name, help=hlp)
        s.add_argument("--keyword")
        s.add_argument("--location")
        if name == "list":
            s.add_argument("--max-pages", type=int, default=20, help="pages asked at most (20 × 500 = the API's cap)")
            s.add_argument("--per-page", type=int, default=PER_PAGE)
        s.set_defaults(fn=fn)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
