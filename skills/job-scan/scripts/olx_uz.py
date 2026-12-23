#!/usr/bin/env python3
"""OLX.uz, Работа (`www.olx.uz`, Uzbekistan): the jobs category of the classifieds site, read on the offers
API its own pages call, to the API's cap of 1 000. Issue #2300.

  olx_uz.py list [--limit N]

**OFF BY DEFAULT.** The site's rules refuse in writing «автоматизированный доступ к Веб-сайту»,
«независимо от цели такого доступа», search engines excepted (`shared/boards/olx-uz.md`, `REFUSED`).
The script stops before any request, and `checked_run.py` answers «off», until the user writes
`boards.olx-uz.terms_acknowledged: true`. The adapter was written from one reading of the rules, the
list page and two calls of the API, under the owner's decision of 2026-12-14 (Q56), on 2026-12-22 at
16:05:37–16:06:01Z.

THE LIST. `/rabota/` names its category itself (`category_id` 6, «Работа»), and its pages call
`/api/v1/offers/?category_id=6&offset=N&limit=50` — the API `olx_ua.py` reads for Ukraine, under the same
rules. Each call answered 65 rows (50 organic, 15 promoted; a promoted row can come back on the next
call, so rows are kept once by id). **The answer states `visible_total_count` 1000 and
`total_elements` 1000: the API's cap, not the size of the category.** The walk reads to that cap, 20
calls, and says so: partial by design. `olx_ua.py` partitions under the cap by region facets; that
call was not part of the reading here, so this adapter does not make it.

THE RULES (`/robots.txt`, 1 575 B, 2026-12-22): `/api/v1/offers/` and `/rabota/` are open to `*`; six
named `/api/v1/` sub-paths are refused, none of them asked. One request a second, as for olx.ua.

THE RECORD: id, address (never opened), title, the employer only where the poster gave a company name
(`user.company_name`, 9 of 129 rows read), region, city, created, refreshed, valid to, the salary
(from/to/currency), the job type and timing as labelled. **Never emitted**: the poster's name, the
`contact` block, the `description`, the `map`, the photos. The 129 rows read were all
`offer_type: offer`, `category.type: job`, `status: active`; a row of another kind is counted, not
emitted, and does not make the run partial.

Exit: 0 also at the cap; 2 broken (the API does not answer, or its shape changed); 6 partial (a row did
not read, or the list ended before the cap with fewer rows than it states); 7 refused (the terms until
acknowledged, or the rules); 8 rules indeterminate.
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.olx.uz"
API = f"https://{HOST}/api/v1/offers/"
JOBS = 6
PER_CALL = 50
CAP = 1000
OFFER_URL = re.compile(r"https://www\.olx\.uz/obyavlenie/rabota/[^/?#\s]+\.html")

# A phone typed into the company-name field: a run of digits and separators holding at least 9 digits is
# cut; no letter left → no employer (olx_ua.py's rule, measured on 9 816 Ukrainian employers).
PHONE_RUN = re.compile(r"(?<!\w)\+?\d[\d\s\-()]{7,}\d")

NOT_A_JOB = "not a job offer"   # a seeker's post or another kind: a fact of the list, counted, not partial

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

REFUSED = {"board": "olx-uz", "host": "www.olx.uz", "by": "terms", "clause": "the rule on automated access",
           "says": "Запрещается автоматизированный доступ к Веб-сайту",
           "means": "automated access to the website is forbidden, whatever its purpose, search engines excepted",
           "at": "https://help.olx.uz/olxuzhelp/s/article/%D0%BF%D1%80%D0%B0%D0%B2%D0%B8%D0%BB%D0%B0-%D1%81%D0%B5%D1%80%D0%B2%D0%B8%D1%81%D0%B0-olxuz-V14",
           "read": "2026-12-10"}

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the reading
# of 2026-12-22. No `employer`: most posters give none.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "region", "created"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[olx_uz] {msg}", file=sys.stderr)


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def call_url(offset):
    return API + "?" + urllib.parse.urlencode({"category_id": JOBS, "offset": offset, "limit": PER_CALL})


def fetch(url):
    if not url.startswith(API + "?category_id=6&offset="):
        die(f"{url}: not a call of the jobs list — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json",
                                                         "Accept-Language": "ru,uz;q=0.8,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def employer_of(user):
    name = ((user or {}).get("company_name") or "").strip()
    name = PHONE_RUN.sub(lambda m: " " if len(re.sub(r"\D", "", m.group(0))) >= 9 else m.group(0), name)
    name = re.sub(r"\s+", " ", name).strip(" ,;:-")
    return name if re.search(r"[^\W\d_]", name) else None


def unread(o):
    """Why a row is not emitted — named — or None when it reads."""
    if not isinstance(o, dict) or not isinstance(o.get("id"), int):
        return "no id"
    if o.get("offer_type") != "offer" or (o.get("category") or {}).get("type") != "job":
        return f"{NOT_A_JOB} ({o.get('offer_type')}, {(o.get('category') or {}).get('type')})"
    if not (o.get("title") or "").strip():
        return "no title"
    if not OFFER_URL.fullmatch(o.get("url") or ""):
        return f"url {(o.get('url') or '')[:80]!r}"
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", (o.get("created_time") or "")[:10]):
        return "no created_time"
    if not ((o.get("location") or {}).get("region") or {}).get("name"):
        return "no region"
    return None


def record(o):
    params = {p.get("key"): p.get("value") for p in o.get("params") or [] if isinstance(p, dict)}
    sal = params.get("salary") if isinstance(params.get("salary"), dict) else None
    loc = o.get("location") or {}
    ident = str(o["id"])

    def label(k):
        v = params.get(k)
        return v.get("label") if isinstance(v, dict) else None
    return {
        "source": "olx_uz", "country": "UZ", "ledger_id": f"olx_uz:{ident}", "id": ident,
        "url": o["url"], "title": re.sub(r"\s+", " ", o["title"]).strip(),
        "employer": employer_of(o.get("user")),
        "region": loc["region"]["name"],
        "city": (loc.get("city") or {}).get("name"),
        "created": o["created_time"][:10],
        "refreshed": (o.get("last_refresh_time") or "")[:10] or None,
        "valid_to": (o.get("valid_to_time") or "")[:10] or None,
        "salary": {k: sal.get(k) for k in ("from", "to", "currency")} if sal else None,
        "job_type": label("job_type"),
        "job_timing": label("job_timing"),
    }


def cmd_list(a, get=fetch):
    _refusal.stop(REFUSED)          # before any request, the rules file included
    out, seen, odd, other, stated, calls, offset, ended = [], set(), [], 0, None, 0, 0, False
    while offset < CAP:
        url = call_url(offset)
        code, body = get(url)
        calls += 1
        if code != 200:
            die(f"{url}: HTTP {code}")
        try:
            d = json.loads(body)
            data = d["data"]
            n = int(d["metadata"]["visible_total_count"])
            stated = n if stated is None else stated    # the first call's figure: the list moves while walked
            if not isinstance(data, list):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            die(f"{url}: not the offers API's answer — its shape changed; a misreading, not an empty list.")
        if not data:
            if offset == 0 and stated:
                die(f"{url}: the answer states {stated} and holds no row — the rows changed shape.")
            ended = True
            break
        for o in data:
            why = unread(o)
            key = o.get("id") if isinstance(o, dict) else None
            if key in seen and key is not None:
                continue
            if key is not None:
                seen.add(key)
            if why and why.startswith(NOT_A_JOB):
                other += 1
            elif why:
                odd.append(f"{key}: {why}")
            else:
                out.append(record(o))
        offset += PER_CALL
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} job offer(s) read in {calls} call(s) of {PER_CALL}, against the {stated} the answer states"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if other:
        note(f"{other} row(s) of another kind than a job offer, not emitted.")
    if odd:
        note(f"{len(odd)} row(s) did not read, NOT emitted: {odd[:10]}")
    if not ended:
        note(f"partial by design: the API pages no query past {CAP}; its `visible_total_count` {stated} "
             f"is that cap, not the size of the category.")
    elif stated and len(seen) < min(stated, CAP):
        note(f"the list ended at offset {offset} with {len(seen)} of the {stated} it states.")
        sys.exit(EXIT_PARTIAL)
    if odd:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="OLX.uz, Работа (Uzbekistan): the job offers to the API's cap. Off by default (the rule on automated access).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the job offers, to the API's cap of 1 000")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
