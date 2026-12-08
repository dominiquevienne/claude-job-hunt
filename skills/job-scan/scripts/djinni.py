#!/usr/bin/env python3
"""Djinni (`djinni.co`) — the Ukrainian IT board, read on its own Ukrainian list through the `JobPosting` each page carries.

  djinni.py list [--limit N]

THE BOARD'S OWN COUNTRY FILTER, WALKED TO THE LAST PAGE IT LINKS

`/jobs/?country=UKR` («Jobs Ukraine – Djinni») serves 15 postings a page,
each as a schema.org `JobPosting` in one JSON-LD block, and a pager to its
last page — 116 on 2026-12-07 23:00 UTC. Djinni also lists remote work for
employers abroad; the `country=UKR` filter is the board's own, and the run
reads only what it returns. No count is stated. The rules (146 bytes)
refuse `/jobs2`, `/q`, `/developers`, `/free-jobs`, `/set_lang`; `/jobs/`
is open. One request a second.

THE WITNESS: the pages walked against the last page the pager links, and
the distinct posting ids read.

THE RECORD, FROM THE `JobPosting`: the id (`identifier`), title, address,
employer (`hiringOrganization.name`), category, industry, employment type,
the localities, the experience asked in months, the publication time
(`datePosted`, real posting times — 15:15 to 22:55 on one page) and
`validThrough`. **The `description` is not kept** (free text, where a
contact may sit). Requests go through `_gated` (#1607).

Measured for #1490 (opened under #1386), 2026-12-07 22:55–23:10 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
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

HOST = "djinni.co"
LIST = "https://djinni.co/jobs/?country=UKR"
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
PAGE_RE = re.compile(r'\?country=UKR&(?:amp;)?page=(\d+)')
MAX_PAGES = 400

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the postings of the
# run of 2026-12-07 23:10 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[djinni] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "uk,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def postings(body):
    out = []
    for block in LD_RE.findall(body or ""):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for o in data if isinstance(data, list) else [data]:
            if not isinstance(o, dict) or o.get("@type") != "JobPosting" or o.get("identifier") is None:
                continue
            org = o.get("hiringOrganization") or {}
            jl = o.get("jobLocation") or []
            places = []
            for place in jl if isinstance(jl, list) else [jl]:  # one Place, or a list of them (seen 2026-12-07)
                addr = (place.get("address") or {}) if isinstance(place, dict) else {}
                loc = addr.get("addressLocality") if isinstance(addr, dict) else None
                for x in loc if isinstance(loc, list) else [loc]:
                    if x and x not in places:
                        places.append(x)
            exp = o.get("experienceRequirements") or {}
            ident = str(o["identifier"])
            out.append({
                "source": "djinni", "country": "UA", "ledger_id": f"djinni:{ident}", "id": ident,
                "url": o.get("url"),
                "title": htmlmod.unescape(o.get("title") or "").strip() or None,
                "employer": ((org.get("name") or "").strip() or None) if isinstance(org, dict) else None,
                "category": o.get("category"),
                "industry": o.get("industry"),
                "employment_type": o.get("employmentType"),
                "places": places,
                "experience_months": exp.get("monthsOfExperience") if isinstance(exp, dict) else None,
                "posted": (o.get("datePosted") or "")[:10] or None,
                "valid_through": (o.get("validThrough") or "")[:10] or None,
            })
    return out


def last_page(body):
    pages = [int(n) for n in PAGE_RE.findall(body or "")]
    return max(pages) if pages else 1


def cmd_list(a):
    rows, seen, raw, page, last = [], set(), 0, 1, 1
    while page <= MAX_PAGES:
        url = LIST if page == 1 else f"{LIST}&page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        last = max(last, last_page(body))
        found = postings(body)
        if not found:
            if page == 1:
                die(f"{url}: HTTP 200 and no JobPosting — the page changed shape.", EXIT_PARTIAL)
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
        if page >= last:
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the board's own Ukrainian filter: {raw} JobPosting(s) over {page} of the {last} page(s) the pager links; "
         f"**{len(rows)} distinct posting(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + "; no count is stated.")
    if page < last:
        note(f"the walk stopped at page {page}, a page without posting, short of the {last} the pager links.")


def main():
    p = argparse.ArgumentParser(description="Djinni — /jobs/?country=UKR walked to the last page its pager links, the JobPosting of each page read; no count stated.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every posting the Ukrainian filter returns")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
