#!/usr/bin/env python3
"""India, Faculty Hub (`facultyhub.in`) — the OPEN posts among the newest 30 its job list carries (#2298).

  facultyhub.py list [--limit N]

OFF BY DEFAULT: the publisher refuses automated collection in writing (terms, below). Nothing is sent, not even for
the rules, until the user writes `boards.facultyhub.terms_acknowledged: true` in their own config (owner, Q46/Q48).

THE ROUTE: `/jobs` is a Next.js page whose payload carries `initial = {jobs: [...30], total, openTotal, pages}` —
on 2026-12-23 at 16:29:21Z «Showing 30 of 4152 jobs», `openTotal` 10, 6 of the 30 rows `OPEN` and 24 `CLOSED`.
**`?page=2` answers the same 30 rows** (16:29:50Z): the site's pager goes through `/api/`, which `robots.txt`
refuses. So ONE request is made, and every run says the bound — the 30 shown of the stated total, and the open
rows emitted against the open total the site states. That is the board's structure, not a failure: exit 0.

THE RECORD: id, address (`/job/<slug>/`, never opened), title, employer, city, state, country IN, salary as printed
with its basis, job type, category, posted and closing day. CLOSED rows are counted, never emitted. The HR contact
(`hrContactName`, `hrEmail`, `hrPhone`) and the free text (`description`, `howToApply`) are never emitted; a
withheld contact is declared.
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
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every emitted row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "facultyhub.in"
LIST = f"https://{HOST}/jobs"

REFUSED = {"board": "facultyhub", "host": "facultyhub.in", "by": "terms", "clause": "terms of use",
           "says": "copy, scrape or harvest data from the platform by automated means without our written permission",
           "means": "users may not copy, scrape or harvest the platform's data by automated means without the "
                    "publisher's written permission.",
           "note": "the clause is in the list of what users must not do; no penalty is stated",
           "at": "https://facultyhub.in/terms", "read": "2026-12-10"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[facultyhub] {msg}", file=sys.stderr)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if url != LIST:
        die(f"{url}: not the one list page this tool asks for — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def initial(body):
    """The page's `initial` object from its Next.js flight payload, or None."""
    for chunk in re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', body or "", re.S):
        if '\\"initial\\":{\\"jobs\\"' not in chunk:
            continue
        try:
            s = json.loads('"' + chunk + '"')
            o, _end = json.JSONDecoder().raw_decode(s, s.index('"initial":') + len('"initial":'))
        except ValueError:
            continue
        if isinstance(o, dict) and isinstance(o.get("jobs"), list):
            return o
    return None


def text(v):
    if not isinstance(v, str):
        return None
    return re.sub(r"\s+", " ", v).strip() or None


def day(v):
    return v[:10] if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v) else None


def record(j):
    slug = j.get("slug")
    if not (isinstance(slug, str) and re.fullmatch(r"[a-z0-9-]{1,200}", slug) and text(j.get("title"))):
        return None
    emp = j.get("employer") if isinstance(j.get("employer"), dict) else {}
    withheld = []
    if text(j.get("hrContactName")):
        withheld.append("hr:name")
    if text(j.get("hrEmail")):
        withheld.append("hr:e-mail")
    if text(j.get("hrPhone")):
        withheld.append("hr:phone")
    r = {
        "source": "facultyhub", "ledger_id": f"facultyhub:{j.get('id') or slug}", "id": j.get("id"),
        "url": f"https://{HOST}/job/{slug}/", "title": text(j.get("title")),
        "employer": text(emp.get("orgName")) or text(j.get("companyName")),
        "city": text(j.get("city")), "state": text(j.get("state")), "country": "IN",
        "salary": text(j.get("salary")), "salary_basis": text(j.get("salaryType")),
        "employment": text(j.get("jobType")), "category": text(j.get("jobCategory")),
        "posted": day(j.get("createdAt")), "closes": day(j.get("applicationDeadline")) or day(j.get("expiresAt")),
        "withheld_fields": withheld,
    }
    if withheld_a_contact(withheld):
        r["contacts_withheld"] = True
    return r


def cmd_list(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    o = initial(body)
    if o is None:
        die(f"{LIST}: HTTP 200 and no job list in the page's payload — the page changed.")
    out, closed, broken = [], 0, 0
    for j in o["jobs"]:
        if not isinstance(j, dict):
            broken += 1
            continue
        if j.get("status") != "OPEN":
            closed += 1
            continue
        r = record(j)
        if r is None:
            broken += 1
        else:
            out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the list shows {len(o['jobs'])} of the {o.get('total')} jobs it states; {len(out)} open emitted of the "
         f"{o.get('openTotal')} open it states, {closed} closed not emitted. Its other pages are asked through "
         "`/api/`, which the site's rules refuse: this is the whole reach of this tool"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} open row(s) did not read (no slug or title).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="India, Faculty Hub: the open posts among the newest its job list shows.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the open posts among the 30 the list page carries")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
