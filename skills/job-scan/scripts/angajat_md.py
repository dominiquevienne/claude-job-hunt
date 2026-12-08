#!/usr/bin/env python3
"""Angajat.md (`angajat.md`) — Moldova's National Employment Agency (ANOFM) portal, read on the search its own job list calls, offset after offset, against the total that search states.

  angajat_md.py list [--limit N] [--max-pages N]

THE ROUTE IS IN THE BUNDLE, ON A THIRD HOST

`angajat.md` serves a Vue shell (7 059 B, «app doesn't work properly without
JavaScript», measured 2026-12-07 for #1380) and its `/robots.txt` path serves the
same shell. The application's own configuration (`src/config/constants.json`,
inlined in `/js/app.<hash>.js`) names its API host: `https://api.angajat.md`.
The public route `jobOffers` (props `public: true`) loads the chunk
`jobOffers.<hash>.js`, whose list calls `SearchApi.GetJobOffers` =
`POST /Search/GetJobOffers` with the body
`{"pageFrom": <offset>, "pageSize": <n>, "elasticFilters": [{"elasticFilterType": 0,
"key": "status", "values": [1]}]}` — the status filter the page itself always
sends (`buildElasticFilters`). `api.angajat.md/robots.txt` answers 404: no rules,
a certain absence. Two seconds between requests.

`pageFrom` IS A RECORD OFFSET, NOT A PAGE NUMBER: measured 2026-12-08, `pageFrom: 1`
starts at the second record — the page's own «load more» sends
`page * pageSize`. **The answer's `firstRowOnPage`/`lastRowOnPage`/`pageCount` are
not read**: they describe page numbers (`pageFrom: 3, pageSize: 3` answered
«rows 7–9» while returning records 4–6), and `pageCount` was 0.

THE WITNESS: the answer's `rowCount` (9 347 on 2026-12-08 09:36 UTC) against the
distinct ids read. Ids repeat when the list moves under the walk; a repeat is
counted once and said — and **the walk does not stop at the stated count**: a repeat
pushes the last offer past offset = `rowCount`, so it runs until a page comes back
short or empty (one more request when the count is a multiple of 100).

AN OFFER IS NOT A POST: `numberOfJobs` counts the posts an offer opens; it is
emitted as `posts` and the run sums it apart.

THE ADDRESS: `https://angajat.md/jobPosition/<id>` — the `router-link` the card
itself carries — unless the offer came from another system (`externalSystemId`
set: 66 of the first 100 on 2026-12-08, `Cariere.gov.md`), where the card opens
`jobOfferLink` as given; it is emitted as given and never fetched here.

THE CROSS-BOARD DUPLICATE: a Rabota.md relay's link is `rabota.md/ro/locuri-de-munca/
<slug>/<n>`, and `rabotamd.py` (#1500) keys its ledger on that `<n>` — so the record
carries `duplicate_of: rabotamd:<n>`, the field job-scan reads before scoring (SKILL.md,
«Cross-board duplicates»). 6 713 of 6 713 Rabota.md relays matched on 2026-12-08.
Cariere.gov.md has no adapter: its relays carry none.

THE PAY, AS THE FRONT CLASSIFIES IT (`setSeleryTypeFromServer`): `salaryType` true
→ fixed, false → negotiable; `byAgreement` true → by agreement, which wins.
`minSalary`/`maxSalary` are emitted as the API gives them, in MDL, with that kind
beside them — the card shows only the word for a negotiable pay, the bounds are
the API's.

THE RECORD: id, address, title (`occupationName`), employer, region and locality
(Romanian names), ISCO-style occupation code, posts, publication and creation
dates, pay bounds and kind, minimum experience in years, the source system when
the offer is relayed. **Never emitted**: `companyEmail`, `companyPhone`, `email`,
`companyWebsite`, and the `description` and `companyDescription` texts — two of
the first three descriptions carry an email address. Requests go through
`_gated` (#1607).

Measured for #1498, 2026-12-08 09:34–09:40 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "api.angajat.md"
SEARCH = "https://api.angajat.md/Search/GetJobOffers"
OFFER = "https://angajat.md/jobPosition/{id}"
PAGE_SIZE = 100
# A Rabota.md relay names Rabota.md's own advert: `rabotamd.py` (#1500) keys its ledger on the same number.
RABOTA_MD = re.compile(r"^https://rabota\.md/ro/locuri-de-munca/[^/?#]+/(\d+)$")
MAX_PAGES = 200
STATUS_FILTER = [{"elasticFilterType": 0, "key": "status", "values": [1]}]

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the offers of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "region", "published"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[angajat_md] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def post(offset, size):
    gate(SEARCH)
    _PACE.wait()
    body = json.dumps({"pageFrom": offset, "pageSize": size, "elasticFilters": STATUS_FILTER}).encode()
    req = urllib.request.Request(wire_url(SEARCH), data=body, method="POST",
                                 headers={"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{SEARCH}: {type(e).__name__}: {e}")


def s(v):
    return (v.strip() or None) if isinstance(v, str) else None


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f == int(f) else f


def pay_kind(o):
    """The front's own rule (`setSeleryTypeFromServer`): byAgreement wins, then salaryType."""
    if o.get("byAgreement") is True:
        return "by_agreement"
    return "fixed" if o.get("salaryType") is True else "negotiable"


def duplicate_of(o):
    """The other board's ledger id when the relay names an advert this plugin already sweeps (SKILL.md,
    «Cross-board duplicates»): Rabota.md only — Cariere.gov.md has no adapter."""
    if s(o.get("externalSystemName")) != "Rabota.md":
        return None
    m = RABOTA_MD.match(s(o.get("jobOfferLink")) or "")
    return f"rabotamd:{m.group(1)}" if m else None


def record(o):
    oid = str(o["id"])
    relayed = s(o.get("externalSystemId")) or o.get("externalSystemId")
    return {
        "source": "angajat_md", "country": "MD", "ledger_id": f"angajat_md:{oid}", "id": oid,
        "url": s(o.get("jobOfferLink")) if relayed else OFFER.format(id=urllib.parse.quote(oid)),
        "title": s(o.get("occupationName")),
        "employer": s(o.get("companyName")),
        "region": s(o.get("regionNameRo")),
        "locality": s(o.get("childRegionNameRo")),
        "occupation_code": s(o.get("occupationCode")),
        "posts": num(o.get("numberOfJobs")),
        "published": (s(o.get("publishedDate")) or "")[:10] or None,
        "created": (s(o.get("createdDate")) or "")[:10] or None,
        "pay_min": num(o.get("minSalary")),
        "pay_max": num(o.get("maxSalary")),
        "pay_currency": "MDL",
        "pay_kind": pay_kind(o),
        "min_experience_years": num(o.get("minWorkExperience")),
        "relayed_from": s(o.get("externalSystemName")) if relayed else None,
        "duplicate_of": duplicate_of(o) if relayed else None,
    }


def cmd_list(a):
    rows, seen, stated, offset, pages, repeats = [], set(), None, 0, 0, 0
    while pages < a.max_pages:
        code, body = post(offset, PAGE_SIZE)
        if code != 200:
            die(f"{SEARCH} (offset {offset}): HTTP {code}", EXIT_PARTIAL if rows else EXIT_BROKEN)
        try:
            d = json.loads(body)
            items, total = d["results"], d["rowCount"]
        except (ValueError, KeyError, TypeError):
            die(f"{SEARCH} (offset {offset}): HTTP 200 and not the search's shape (results, rowCount).", EXIT_PARTIAL)
        pages += 1
        if stated is None:
            stated = num(total)
        for o in items or []:
            if not isinstance(o, dict) or not o.get("id"):
                continue
            if str(o["id"]) in seen:
                repeats += 1
                continue
            seen.add(str(o["id"]))
            rows.append(record(o))
        offset += PAGE_SIZE
        # Not stopped at the stated count: when the list moves under the walk, a repeat pushes the
        # last offer past offset == rowCount — the walk runs until a page comes back short or empty.
        if not items or len(items) < PAGE_SIZE:
            break
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    relayed = sum(1 for r in rows if r["relayed_from"])
    dups = sum(1 for r in rows if r["duplicate_of"])
    note(f"the search, {pages} request(s) of {PAGE_SIZE}: **{len(rows)} distinct offer(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + f"; {relayed} relayed from another system, {dups} naming a Rabota.md advert (`duplicate_of`). An offer is not a post: "
         + f"{sum(r['posts'] or 0 for r in rows)} post(s) over them.")
    if stated is None:
        note("the search stated no rowCount — nothing to compare.")
    elif stated == len(rows):
        note(f"{len(rows)} read, the search states {stated} — equal.")
    else:
        note(f"{len(rows)} read against the {stated} the search states — {abs(stated - len(rows))} "
             + ("short" if stated > len(rows) else "more")
             + (f" (the walk stopped at --max-pages {a.max_pages})." if pages >= a.max_pages else "."))


def main():
    p = argparse.ArgumentParser(description="Angajat.md (ANOFM, Moldova) — the search its job list calls (POST /Search/GetJobOffers on api.angajat.md), offset by offset, against the rowCount it states; no contact emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every active offer the search returns")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
