#!/usr/bin/env python3
"""USAJOBS (`data.usajobs.gov`, United States): the federal government's official employment site, read through its
own Search API with the user's key (#2032, the owner's Q42).

    usajobs.py count [--keyword WORD] [--location PLACE]
    usajobs.py list  [--keyword WORD] [--location PLACE] [--max-calls N] [--per-page N]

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
10,000 rows per query», and the search «Defaults to only "Public" jobs». So `list` asks 500 a page.

THE COUNT STOPS AT THE CAP TOO (measured 2026-12-16, 12:13Z): the unfiltered query and Full-Time alone both state
exactly 10000, while the other five schedules add 1833. A query that states 10 000 is therefore not counted but SPLIT
(#2032, pilote's order of 2026-12-16): by department, with `Organization` codes from the API's own code list, halved
until each part states less than 10 000; a single department still at the cap goes by `PositionScheduleTypeCode`.
Each part below the cap is a slice whose count is real, and it is read to the end. One announcement has one
organization, so the slices are disjoint, and the run checks it: «emitted N of M» where M is the sum of the slice
counts, and the distinct ids found inside the slices must equal M. Ids seen on a capped page and in no slice are
counted and named — they are what the split missed. `--max-calls` (60) bounds everything, and a slice that would pass
it is not started beyond its first page.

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
import re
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
# «No authorization required» (developer.usajobs.gov, «Agency subelements»); asked with the same headers all the same.
CODELIST = f"https://{HOST}/api/codelist/agencysubelements"
# `PositionScheduleTypeCode`, 1 to 6 (Full-Time … Multiple Schedules), from the Search reference.
SCHEDULES = ("1", "2", "3", "4", "5", "6")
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
    """A run never asks more than `cap` calls, whatever the count says: probes, the code list and pages alike."""

    def __init__(self, cap):
        self.cap, self.spent = cap, 0

    def take(self):
        if self.spent >= self.cap:
            return False
        self.spent += 1
        return True


def api(params, creds, url=None):
    """One call: (status, parsed JSON or None). The path is what an error names, never the headers."""
    key, mail = creds
    url = (url or SEARCH) + ("?" + urllib.parse.urlencode(params) if params else "")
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
        # The name is empty on the API (measured 2026-12-16: `{"Name": "", "Code": "1"}`); the code is what it fills.
        "schedule_codes": names(d.get("PositionSchedule"), "Code"),
        "offering": names(d.get("PositionOfferingType")),
        "grade": names(d.get("JobGrade"), "Code"),
        "categories": names(d.get("JobCategory")),
        # «DD/NV27»: the department and the subelement. An announcement can be returned by two Organization codes
        # (measured 2026-12-16: `DD` 4015, `NV` 1325, `DD;NV` 4487 — 853 in both); this is how a duplicate is explained.
        "organization_codes": details.get("OrganizationCodes"),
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


class Walk:
    """One run of `list`: every slice it read, every id it emitted, and the calls it spent.

    A slice is a query the API answers below its cap: its `SearchResultCountAll` is then a real count, and the run
    reads it to the end. A query that states 10 000 is not a slice but a node: it is split (by department, then by
    work schedule) and its own first page counts for nothing but the ids it emits.
    """

    def __init__(self, a, creds):
        self.base, self.creds = query(a), creds
        self.per = max(1, min(a.per_page, PER_PAGE))
        self.budget = Budget(a.max_calls)
        self.seen, self.in_slices, self.slices = set(), set(), []
        self.codes_of, self.member = {}, {}     # id -> OrganizationCodes; id -> [(slice label, its Organization codes)]
        self.emitted = self.skipped = 0
        self.stopped = None

    def call(self, params, url=None):
        if self.stopped:
            return None
        if not self.budget.take():
            self.stopped = f"--max-calls {self.budget.cap}"
            return None
        code, data = api(params, self.creds, url=url)
        if code != 200:
            note(f"{params}: HTTP {code} — stopped here, not asked again.")
            self.stopped = f"HTTP {code}"
            return None
        return data

    def emit(self, items, ids):
        for it in items:
            rec = record(it)
            if rec is None:
                self.skipped += 1
                continue
            ids.add(rec["id"])
            self.codes_of.setdefault(rec["id"], rec.get("organization_codes"))
            if rec["id"] in self.seen:
                continue
            self.seen.add(rec["id"])
            print(json.dumps(rec, ensure_ascii=False))
            self.emitted += 1

    def keep(self, label, stated, ids, org):
        self.slices.append((label, stated, len(ids)))
        self.in_slices |= ids
        for i in ids:
            self.member.setdefault(i, []).append((label, tuple((org or "").split(";")) if org else ()))

    def duplicates(self):
        """Each id read in two slices or more: (id, its OrganizationCodes, labels, explained).

        Explained when every slice that returned it is named by its `OrganizationCodes`: one of the codes there is a
        code of the slice's `Organization`, or starts with a two-letter department code of it (`NV27` under `NV`)."""
        out = []
        for i, where in sorted(self.member.items()):
            if len(where) < 2:
                continue
            raw = self.codes_of.get(i) or ""
            tokens = [t for t in re.split(r"[/;,\s]+", raw) if t]
            named = lambda org: any(t == c or (len(c) == 2 and t.startswith(c)) for t in tokens for c in org)  # noqa: E731
            out.append((i, raw, [w[0] for w in where], all(named(org) for _, org in where)))
        return out

    def read(self, extra, label):
        """Page 1 of `extra`; to the end if the API states less than its cap. Returns the stated count, or None."""
        q = dict(self.base, **extra)
        data = self.call(dict(q, ResultsPerPage=self.per, Page=1))
        if data is None:
            return None
        sr = result(data)
        stated = count_all(sr)
        ids = set()
        self.emit(sr.get("SearchResultItems") or [], ids)
        if stated is None or stated >= QUERY_CAP:
            return stated
        pages = -(-stated // self.per)
        if self.budget.spent + pages - 1 > self.budget.cap:
            # Said before it is spent: a slice that cannot be finished is not started past its first page.
            self.stopped = (f"--max-calls {self.budget.cap}: the slice {label} ({stated}) needs {pages - 1} more "
                            f"call(s) and {self.budget.cap - self.budget.spent} remain")
            self.keep(label, stated, ids, extra.get("Organization"))
            return stated
        for page in range(2, pages + 1):
            data = self.call(dict(q, ResultsPerPage=self.per, Page=page))
            if data is None:
                break
            items = result(data).get("SearchResultItems") or []
            self.emit(items, ids)
            if len(items) < self.per:
                break
        self.keep(label, stated, ids, extra.get("Organization"))
        return stated

    def split(self, codes):
        """Halve a list of department codes until each half is below the cap; one capped department goes by schedule."""
        if self.stopped or not codes:
            return
        label = "Organization=" + ";".join(codes) if len(codes) <= 3 else f"{len(codes)} departments {codes[0]}…{codes[-1]}"
        stated = self.read({"Organization": ";".join(codes)}, label)
        if stated is None or stated < QUERY_CAP:
            return
        if len(codes) > 1:
            mid = len(codes) // 2
            self.split(codes[:mid])
            self.split(codes[mid:])
            return
        for sched in SCHEDULES:
            if self.stopped:
                return
            got = self.read({"Organization": codes[0], "PositionScheduleTypeCode": sched},
                            f"Organization={codes[0]} schedule={sched}")
            if got is not None and got >= QUERY_CAP:
                self.slices.append((f"Organization={codes[0]} schedule={sched}", got, None))


def departments(walk):
    """The top of the agency tree, from the API's own code list: every code with no parent, and every two-letter code.

    `AF`, `AR` and `NV` have `DD` as parent; whether `Organization=DD` also returns their announcements is not
    documented, so they are asked on their own, and an overlap would show as a sum above the distinct ids.
    """
    data = walk.call({}, url=CODELIST)
    if data is None:
        return None
    try:
        values = data["CodeList"][0]["ValidValue"]
    except (KeyError, IndexError, TypeError):
        die("/api/codelist/agencysubelements: no `CodeList[0].ValidValue` — not the code list.")
    return sorted({v["Code"] for v in values
                   if isinstance(v, dict) and v.get("Code") and (not v.get("ParentCode") or len(v["Code"]) == 2)})


def cmd_list(a):
    walk = Walk(a, credentials())
    root = walk.read({}, "the query")
    if root is not None and root >= QUERY_CAP and not walk.stopped:
        note(f"the query states {root}, the API's cap: split by department (Organization), then by work schedule.")
        codes = departments(walk)
        if codes:
            walk.split(codes)
    capped = [s for s in walk.slices if s[2] is None]
    total = sum(s[1] for s in walk.slices if s[2] is not None)
    outside = len(walk.seen - walk.in_slices)
    dups = walk.duplicates()
    extra = sum(len(w) - 1 for _, _, w, _ in dups)
    unexplained = [d for d in dups if not d[3]]
    if root is not None and root < QUERY_CAP:
        msg = f"emitted {walk.emitted} of {root} (SearchResultCountAll)"
    else:
        msg = (f"emitted {walk.emitted} of {total} (the sum of {len(walk.slices) - len(capped)} slice counts, each below "
               f"the {QUERY_CAP} cap); {len(walk.in_slices)} distinct ids inside the slices")
    if dups:
        msg += (f"; {len(dups)} id(s) read in two slices ({extra} extra), {len(dups) - len(unexplained)} explained by "
                f"OrganizationCodes naming both, {len(unexplained)} unexplained; {total} − {extra} = {total - extra}")
    msg += f", {walk.budget.spent} call(s)"
    if walk.skipped:
        msg += f"; {walk.skipped} row(s) without an id or a title"
    if outside:
        msg += f"; {outside} id(s) seen on a capped page and in no slice — the split missed them"
    if capped:
        msg += "; still at the cap: " + ", ".join(s[0] for s in capped)
    if walk.stopped:
        msg += f"; stopped by {walk.stopped}"
    note(msg + ".")
    for label, stated, got in walk.slices:
        note(f"  slice {label}: states {stated}, read {got if got is not None else 'not read (capped)'}")
    for i, raw, labels, ok in dups:
        note(f"  {'twice' if ok else 'TWICE, UNEXPLAINED'}: {i} OrganizationCodes={raw!r} in " + " and ".join(labels))
    if not walk.emitted:
        sys.exit(EXIT_BROKEN)
    target = root if root is not None and root < QUERY_CAP else total - extra
    if walk.stopped or capped or outside or unexplained or walk.emitted != target or len(walk.in_slices) != target:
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
            s.add_argument("--max-calls", type=int, default=60,
                           help="calls asked at most, code list and probes included (a slice that would pass it is not started)")
            s.add_argument("--per-page", type=int, default=PER_PAGE)
        s.set_defaults(fn=fn)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
