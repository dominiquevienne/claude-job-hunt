#!/usr/bin/env python3
"""Dice (United States) — the first page of Dice's public «Technology» search (#2911).
**Off by default**: Dice's terms forbid unapproved robots and data mining, and name AI (Q46/Q56).

  dice.py jobs [--limit N]

OFF BY DEFAULT

The Terms and Conditions (read 2026-12-25) forbid using any device «that is not approved by Dice
to navigate, search or store information from the Site» (j) and any robot or spider «to
retrieve, index, "data mine"» (aa); (k) forbids using what the Site holds to create, train, test
or improve any machine-learning, large-language or AI model. The adapter stays off until the
user writes `terms_acknowledged: true` for `dice` in config.yml, and the warning says what the
clauses say (owner's rulings Q46, Q48/Q51, Q56).

THE LIST

`/jobs/q-Technology-jobs` (the search's own address, found by a web search, never rebuilt) is a
Next.js page whose React flight data (`self.__next_f.push([1,"…"])`) carries `"jobList":
{"data": [...], "meta": {...}}`: 20 offers a page, each with `guid`, `detailsPageUrl`
(`https://www.dice.com/job-detail/<guid>`), `title`, `companyName`, `employerType`,
`employmentType`, `jobLocation.displayName` and `.country`, `postedDate`, `salary` (free text,
when the poster gave one), `workplaceTypes`. `meta.totalResults` is the stated total.

Measured 2026-12-26 03:53:56Z on the one page fetched while building this adapter (302 590 B):
20 offers, `totalResults` 57 994, `pageCount` 2 900; 19 in the USA, 1 in Canada; 10 «Direct
Hire», 10 «Recruiter». **No adapter run was made against the host.**

A DECLARED SAMPLE: a run reads the first page only — 20 offers ranked by relevance for
«Technology» against the stated total; it is never the board. `country` is US or CA from
`jobLocation.country`, otherwise null. `employer` is the company only when `employerType` is
«Direct Hire»; a recruiter's name goes to `agency`. The summary is not kept. An e-mail address
or a telephone number in a title is withheld and declared.

PARTIAL (exit 6): an offer whose `detailsPageUrl` is not `/job-detail/<its guid>`, or with no
title. A page with no `jobList` is a misreading.

The rules (2026-12-25): `Allow: /jobs` reaches this path over `Disallow: /job`; `/jobs?q*` and
`/jobs/dc-*`, `/jobs/djt-*` are refused and never asked for. No `Crawl-delay`; one request.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.dice.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/q-Technology-jobs"
SOURCE_NAME = "Dice"

FLIGHT = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
DETAIL = re.compile(r"^https://www\.dice\.com/job-detail/([0-9a-f-]{36})$")
COUNTRY = {"USA": "US", "United States": "US", "Canada": "CA"}

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: the 20 offers of the first «Technology» page — a declared sample.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

REFUSED = {"board": "dice", "host": "www.dice.com", "by": "terms", "clause": "(aa)",
           "says": "Use any robot, spider, site search/retrieval application, or other manual or automatic "
                   "device or process to retrieve, index, \"data mine,\" or in any way reproduce or circumvent "
                   "the navigational structure or presentation of the Site or its contents",
           "note": "(j) also forbids any device not approved by Dice to navigate, search or store information "
                   "from the Site, and (k) forbids using the Site or its information to create, train, test, or "
                   "improve any machine learning, large language or artificial intelligence models",
           "boards": {"www.dice.com": "dice", "dice.com": "dice"},
           "at": "https://www.dice.com/about/terms-and-conditions", "read": "2026-12-25"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dice] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, parts.netloc)       # the FIRST line: before the rules file is asked for
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "en-US,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def job_list(html):
    """The `jobList` object of the page's flight data, or None when there is none."""
    try:
        flight = "".join(json.loads(f'"{p}"') for p in FLIGHT.findall(html or ""))
    except ValueError:
        return None
    i = flight.find('"jobList":')
    if i < 0:
        return None
    try:
        d, _ = json.JSONDecoder().raw_decode(flight, i + len('"jobList":'))
    except ValueError:
        return None
    return d if isinstance(d, dict) and isinstance(d.get("data"), list) else None


def record(j):
    """One offer → a record, or None when its address is not its own detail page or it has no title."""
    m = DETAIL.match(str(j.get("detailsPageUrl") or ""))
    title = scrub(j.get("title"))
    if not m or m.group(1) != j.get("guid") or not title:
        return None
    loc = j.get("jobLocation") if isinstance(j.get("jobLocation"), dict) else {}
    company = scrub(j.get("companyName")) or None
    direct = j.get("employerType") == "Direct Hire"
    return declare({
        "source": "dice",
        "country": COUNTRY.get(loc.get("country")),
        "ledger_id": f"dice:{m.group(1)}", "id": m.group(1),
        "url": m.group(0),
        "title": title,
        "employer": company if direct else None,
        "agency": None if direct else company,
        "employer_type": j.get("employerType"),
        "location": loc.get("displayName"),
        "contract": j.get("employmentType"),
        "workplace": ", ".join(j.get("workplaceTypes") or []) or None,
        "salary_as_shown": scrub(j.get("salary")) or None,
        "posted": str(j.get("postedDate") or "")[:10] or None,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    d = job_list(body)
    if d is None or not d["data"]:
        die(f"{LIST}: no jobList in {len(body or '')} characters — a misreading, not an empty board.", EXIT_PARTIAL)
    total = (d.get("meta") or {}).get("totalResults")
    partial, seen, unread, emitted = [], set(), 0, 0
    for j in d["data"]:
        r = record(j) if isinstance(j, dict) else None
        if r is None:
            unread += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if unread:
        partial.append(f"{unread} offer(s) with no detail address of their own or no title")
    note(f"{emitted} offer(s) emitted of the first page's {len(seen)}, against {total if total is not None else 'an unstated number'} "
         f"stated for «Technology» — a declared sample, never the board.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Dice (US): the first page of the «Technology» search. Off by default.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the 20 offers of the first page, a declared sample")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
