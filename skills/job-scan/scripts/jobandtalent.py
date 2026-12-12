#!/usr/bin/env python3
"""Jobandtalent (`jobs.jobandtalent.com`) — temporary and shift work, read front by front on the JSON its own job feed calls, against the count each front states.

  jobandtalent.py list [--country CC] [--limit N]

THE OFFERS HOST, NOT THE CORPORATE ONES

The corporate hosts (`www.jobandtalent.es`, `.com`) carry no offer and refuse
query strings; the offers live on `jobs.jobandtalent.com`, whose rules are one
comment line and no directive (open, #1001-style finding of 2026-10-05, #1010).
The offers host links its country fronts (`/es`, `/gb`, `/us`, `/se`, `/co` on
2026-12-08) and each front's feed calls `GET /job_opportunities?page=N
&per_page=25&countryCode=CC&sort_by=start_date&sort_order=asc` with the header
`X-Organization: Jobandtalent`; the answer states `meta.totalCount` and
`meta.totalPages`. 2026-12-08 02:20 UTC: ES 121, GB 92, US 0, SE 0, CO 0 — the
fronts themselves say 0 too (`totalNumber: 0`): **a zero is the board's state
today, not a failure**. Two seconds between requests.

THE WITNESS: per front, `meta.totalCount` against the distinct ids read.

AN ADVERT IS NOT A POST: `totalCount` counts adverts; `vacanciesTotal` counts the
posts each advert offers (one advert held 50 on 2026-10-05). Both are emitted,
each under its own name, and the run sums the posts separately.

THE RECORD: id, title, address (`/<cc>/<jobFunctionSlug>/<subdivision>/<slug>`,
the path the front's own bundle builds), employer — **withheld when the board's
own `hideCompanyInfo` is set** —, locality and province, job function, posts
offered and left, the creation date, `validThrough` (the date to apply by) and
`endDate` (the end of the contract — not the same date: earlier on 24 of 25 on
2026-10-05), the start date, the base pay with its currency and period when the
base is filled. **Never emitted**: street, street number, postal code,
coordinates, the hidden location, the description. Requests go through
`_gated` (#1607).

Measured for #1010, 2026-12-08 02:15–02:25 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "jobs.jobandtalent.com"
BASE = "https://jobs.jobandtalent.com"
HOME = BASE + "/es/"
FRONT_RE = re.compile(r'href="https://jobs\.jobandtalent\.com/([a-z]{2})"')
FEED = BASE + "/job_opportunities?page={page}&per_page=25&countryCode={cc}&sort_by=start_date&sort_order=asc"
MAX_PAGES = 200

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the adverts of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "locality"), "sweep": ("list",)}


REFUSED = {"board": "jobandtalent", "host": "jobs.jobandtalent.com", "by": "terms", "clause": "the list on content users provide",
           "says": "uses any manual or automated means, including agents, robots, scripts or spiders to monitor or copy the "
                   "J&T Platform and/or Service or the content contained therein",
           "note": "the sentence stands in the list about content users provide, so its reach can be discussed; the doubt is read prudently",
           "at": "https://www.jobandtalent.com/legal/terms-of-use-candidates", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobandtalent] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url, accept="application/json"):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept": accept}
    if accept == "application/json":
        headers["X-Organization"] = "Jobandtalent"
    try:
        with _gated.urlopen(urllib.request.Request(wire_url(url), headers=headers), timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def fronts():
    code, body = get(HOME, accept="text/html")
    if code != 200:
        die(f"{HOME}: HTTP {code}")
    found = list(dict.fromkeys(FRONT_RE.findall(body)))
    if not found:
        die(f"{HOME}: HTTP 200 and no country front linked — the page changed shape.", EXIT_PARTIAL)
    return found


def s(v):
    return (v.strip() or None) if isinstance(v, str) else None


def as_int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def record(o, cc):
    geo = o.get("geodatum") or {}
    sub = geo.get("subdivision") or {}
    fn, slug, region = s(o.get("jobFunctionSlug")), s(o.get("slug")), s(sub.get("slug"))
    url = None
    if fn and slug and region:
        url = BASE + "/" + "/".join(urllib.parse.quote(x) for x in (cc.lower(), fn, region, slug))
    pay = o.get("payRate") or {}
    base = s(str(pay.get("baseSalary"))) if pay.get("baseSalary") not in (None, "") else None
    hidden = o.get("hideCompanyInfo") in (True, "true", "True")
    return {
        "source": "jobandtalent", "country": cc.upper(), "ledger_id": f"jobandtalent:{o['id']}", "id": str(o["id"]),
        "url": url,
        "title": s(o.get("title")),
        "employer": None if hidden else s(o.get("companyName")),
        "employer_hidden": hidden,
        "locality": s(geo.get("locality")),
        "province": s(sub.get("verboseName")),
        "job_function": fn,
        "posts_offered": as_int(o.get("vacanciesTotal")),
        "posts_left": as_int(o.get("vacanciesLeft")),
        "created": (s(o.get("createdAt")) or "")[:10] or None,
        "start": s(o.get("startDate")),
        "apply_by": s(o.get("validThrough")),
        "contract_end": s(o.get("endDate")),
        "pay": f"{base} {s(pay.get('currencyCode')) or ''} {s(pay.get('baseSalaryPeriod')) or ''}".strip() if base else None,
    }


def walk(cc, rows, seen):
    """One front, page after page to the last it states; returns (stated, read, posts)."""
    stated, page, read, posts = None, 1, 0, 0
    while page <= MAX_PAGES:
        url = FEED.format(page=page, cc=urllib.parse.quote(cc.upper()))
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if rows else EXIT_BROKEN)
        try:
            d = json.loads(body)
            meta, items = d["meta"], d["data"]["jobOpportunities"]
        except (ValueError, KeyError, TypeError):
            die(f"{url}: HTTP 200 and not the feed's shape (meta, data.jobOpportunities).", EXIT_PARTIAL)
        if stated is None:
            stated = as_int(meta.get("totalCount"))
        for o in items or []:
            if not isinstance(o, dict) or not o.get("id") or str(o["id"]) in seen:
                continue
            seen.add(str(o["id"]))
            r = record(o, cc)
            rows.append(r)
            read += 1
            posts += r["posts_offered"] or 0
        if not items or page >= (as_int(meta.get("totalPages")) or 0):
            break
        page += 1
    return stated, read, posts


def cmd_list(a):
    ccs = [a.country.lower()] if a.country else fronts()
    rows, seen, lines, said = [], set(), [], []
    for cc in ccs:
        stated, read, posts = walk(cc, rows, seen)
        said.append(stated)
        lines.append(f"{cc.upper()} {read} advert(s) read / {stated} stated, {posts} post(s) offered"
                     + (" — the front is empty today, the board's state, not a failure" if stated == 0 else
                        "" if stated == read else f" — {abs((stated or 0) - read)} " + ("short" if (stated or 0) > read else "more")))
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(ccs)} front(s): **{len(rows)} distinct advert(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + f"; {sum(1 for r in rows if r['employer_hidden'])} with the employer withheld by the board. An advert is not a post: "
         + f"{sum(r['posts_offered'] or 0 for r in rows)} post(s) offered over them.")
    for l in lines:
        note(l)
    if not rows and said and all(s == 0 for s in said):
        note(stated_zero(f"every front's `totalNumber` is 0, {len(said)} front(s)"))   # #2366


def main():
    p = argparse.ArgumentParser(description="Jobandtalent — each country front's job feed (/job_opportunities) to its last page, against the count it states; adverts and posts counted apart, no street address emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every advert of every front the offers host links")
    s_.add_argument("--country", help="one front only (es, gb, us, se, co)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
