#!/usr/bin/env python3
"""Shram Sansar (`shramsansar.gov.np`, Nepal — the public employment portal of the Ministry of
Labour, Employment and Social Security): the newest domestic ads, or with `--foreign` the
foreign-employment ads the ministry requires to be published there.

  shramsansar.py list [--foreign] [--pages N] [--limit N]

THE ADDRESS, read from the site's client bundle (`/assets/index-*.js`, 2026-12-09):
`BASE_API:"https://api.shramsansar.gov.np"`; the home page calls `/public/jobs?page=&size=` and
`/foreign-jobs/list?page=&size=` for every visitor, and links `/jobs/job-detail/<jobId>` and
`/foreign-jobs/job-detail/<id>`.

THE RULES: `shramsansar.gov.np/robots.txt` answers the app's own HTML (no rule) and
`api.shramsansar.gov.np/robots.txt` answers 401 — an absence of rules (#201/#283), `allowed()`
True, not certain.

THE PAGES: `data` {content[], totalElements, totalPages, currentPage}, pages counted from 0.
A domestic ad: jobId, title, companyName, jobType, positionType, location (Nepali),
salaryMin/Max, requiredExperience, beforeDays, agency, expired, and `deadline` **in Bikram
Sambat** («2083-09-01»). A foreign ad: id, skillName, companyName, countryName, currency,
salary, `deadLineDate` (Gregorian), approvedNoOfMen / approvedNoOfWomen.

THE RECORD — an allow-list. **The Nepali deadline is `deadline_bs`, never converted and never
written as a Gregorian date**; the foreign deadline, Gregorian at the source, is `deadline`.
Title and employer are scrubbed of telephones and e-mail addresses.

THE WITNESS: `totalElements` printed beside the pages read — never this run's denominator.

Measured for #1893, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "api.shramsansar.gov.np"
LISTS = {
    False: ("https://api.shramsansar.gov.np/public/jobs?page={}&size={}", "https://shramsansar.gov.np/jobs/job-detail/{}"),
    True: ("https://api.shramsansar.gov.np/foreign-jobs/list?page={}&size={}", "https://shramsansar.gov.np/foreign-jobs/job-detail/{}"),
}
SIZE = 10
RETRY_WAIT = 10
sleep = time.sleep
ID = re.compile(r"^\d{1,12}$")
YMD = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d", seven=False)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[shramsansar] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def data_of(body):
    """`data` of a list answer, or None."""
    try:
        d = json.loads(body)["data"]
    except (ValueError, KeyError, TypeError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get("content"), list) else None


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(v):
    if not isinstance(v, str):
        return None
    v = v.strip()
    return v or None


def num(v):
    """A non-negative amount or count written as a string or a number; anything else None."""
    if isinstance(v, bool) or not isinstance(v, (str, int, float)):
        return None
    try:
        f = float(v)
    except ValueError:
        return None
    return (int(f) if f == int(f) else f) if f >= 0 else None


def ymd(v):
    v = text(v)
    return v if v and YMD.match(v) else None


def record(a, foreign):
    aid = a.get("id" if foreign else "jobId")
    aid = str(aid) if isinstance(aid, (str, int)) else None  # True → "True", which ID refuses
    if not aid or not ID.match(aid):
        return None
    title, t1 = scrub(text(a.get("skillName" if foreign else "title")))
    if not title:
        return None
    employer, t2 = scrub(text(a.get("companyName")))
    key = "shramsansar-foreign" if foreign else "shramsansar"
    r = {"source": "shramsansar", "country": "NP", "ledger_id": f"{key}:{aid}", "id": aid,
         "url": LISTS[foreign][1].format(aid), "title": title, "employer": employer}
    if foreign:
        men, women = num(a.get("approvedNoOfMen")), num(a.get("approvedNoOfWomen"))
        r.update({"kind": "foreign", "work_country": text(a.get("countryName")), "salary": num(a.get("salary")) or None,
                  "currency": text(a.get("currency")), "deadline": ymd(a.get("deadLineDate")),
                  "approved_demand": (men or 0) + (women or 0) if men is not None or women is not None else None})
    else:
        lo, hi = num(a.get("salaryMin")), num(a.get("salaryMax"))
        r.update({"kind": "domestic", "location": text(a.get("location")), "job_type": text(a.get("jobType")),
                  "position_type": text(a.get("positionType")), "salary_min": lo or None, "salary_max": hi or None,
                  "currency": "NPR" if lo or hi else None,  # 0 / 0 is «not stated» (17 of 60, 2026-12-09)
                  "via_agency": a.get("agency") is True, "age": text(a.get("beforeDays")),
                  "deadline_bs": ymd(a.get("deadline"))})
    took = t1 + t2
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, total, unread, failed, pages, gone = set(), [], None, 0, None, 0, 0
    tpl = LISTS[a.foreign][0]
    for n in range(a.pages):
        url = tpl.format(n, SIZE)
        code, body = get(url)
        data = data_of(body) if code == 200 else None
        if n == 0 and data is None:
            sleep(RETRY_WAIT)
            code, body = get(url)
            data = data_of(body) if code == 200 else None
            if data is None:
                die(f"{url}: " + (f"HTTP {code}" if code != 200 else "no `data.content` — the answer changed shape") + ".")
        if data is None:
            failed = f"page {n}: " + (f"HTTP {code}" if code != 200 else "no `data.content`")
            break
        pages += 1
        if total is None:
            t = data.get("totalElements")
            total = t if isinstance(t, int) and not isinstance(t, bool) else None
        if not data["content"]:
            break
        for ad in data["content"]:
            if isinstance(ad, dict) and ad.get("expired") is True:
                gone += 1
                continue
            r = record(ad, a.foreign) if isinstance(ad, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        last = data.get("totalPages")
        if isinstance(last, int) and n + 1 >= last:
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    kind = "foreign-employment" if a.foreign else "domestic"
    note(f"{pages} page(s) read, {len(out)} distinct {kind} ad(s)" + (f", {gone} marked expired" if gone else "")
         + (f", **{unread} unreadable**" if unread else "")
         + f" — a declared sample (--pages {a.pages}); the portal states totalElements {total if total is not None else '(none)'}, never this run's denominator"
         + (f"; {a.limit} printed under --limit" if a.limit else "")
         + ("." if a.foreign else ". Deadlines are in Bikram Sambat (`deadline_bs`), never converted."))
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Shram Sansar (Nepal) — the public employment portal's newest ads.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest ads, page by page")
    s_.add_argument("--foreign", action="store_true", help="the foreign-employment ads instead of the domestic ones")
    s_.add_argument("--pages", type=int, default=10)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
