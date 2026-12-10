#!/usr/bin/env python3
"""BestJobs (`www.bestjobs.eu`, Romania): the ads of the Romanian jobs sitemap its rules
declare, each read from the `job` object its page ships — never the list, never a description.

  bestjobs_ro.py list [--ads N] [--limit N]

THE RULES: `www.bestjobs.eu/robots.txt` (884 B, 2026-12-09) — `*` reads `Disallow:` (nothing
refused); a dozen SEO crawlers are refused `/`; two sitemaps are declared.

WHY NOT THE LIST: `/locuri-de-munca` renders 24 cards and pages by an opaque cursor, and its
default order is the distance from coordinates the server derives from the client's IP — a
list read would be biased toward wherever the client runs. The sitemap is not.

THE SITEMAP: `/sitemap/sitemap.xml` lists 13 files; `sitemap.jobs.ro.xml` held 2 151
`/loc-de-munca/<slug>` URLs on 2026-12-09, every `lastmod` the same day (a rebuild date). The
ads are taken in sitemap order.

THE AD PAGE: no JSON-LD; `__NEXT_DATA__` → `props.pageProps.job` — jobId, title, active,
state, expired, employer {employerName, confidential}, workplace, locations[] {name, tooltip},
employmentTypes, careerLevels, remote, partialRemote, vacancies, estimatedSalary (the board's
estimate), description. No date of any kind. An expired or inactive ad is counted `gone`.

THE RECORD: id, url, title and employer (scrubbed of contacts; the employer withheld when
`confidential`), workplace, locations (their tooltips, «City, Country» — never coordinates),
employment types, career levels, remote flags, vacancies, `estimated_salary` (the board's
estimate, labelled so). **Never the description.**

THE WITNESS: the sitemap's URL count against the ads read, gone and unreadable.

Measured for #1883, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.bestjobs.eu"
SITEMAP = "https://www.bestjobs.eu/sitemap/sitemap.jobs.ro.xml"
RETRY_WAIT = 10
sleep = time.sleep
URL = re.compile(r"<loc>\s*(https://www\.bestjobs\.eu/loc-de-munca/([a-z0-9][a-z0-9-]*))\s*</loc>")
NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "locations"), "sweep": ("list",)}


REFUSED = {"board": "bestjobs-ro", "host": "www.bestjobs.eu", "by": "terms", "clause": "§ 3",
           "says": "Strict interzise: Frauda, hărțuirea, discriminarea, informațiile false, colectarea neautorizată de date "
                   "(scraping), testarea vulnerabilităților sistemului, hacking-ul și transmiterea de malware.",
           "means": "strictly forbidden: fraud, harassment, discrimination, false information, unauthorised collection of "
                   "data (scraping), testing the system's vulnerabilities, hacking and sending malware",
           "at": "https://www.bestjobs.eu/legal/terms", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bestjobs] {msg}", file=sys.stderr)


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


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html,application/xml", "Accept-Language": "ro"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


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
    v = html.unescape(v).strip()
    return v or None


def job_of(body):
    m = NEXT_DATA.search(body or "")
    if not m:
        return None
    try:
        j = json.loads(m.group(1))["props"]["pageProps"]["job"]
    except (ValueError, KeyError, TypeError):
        return None
    return j if isinstance(j, dict) and j.get("jobId") is not None else None


def names(items, key="name"):
    out = [text(i.get(key)) for i in items if isinstance(i, dict)] if isinstance(items, list) else []
    return [n for n in out if n] or None


def record(slug, url, j):
    emp = j.get("employer") if isinstance(j.get("employer"), dict) else {}
    title, t1 = scrub(text(j.get("title")))
    employer, t2 = (None, []) if emp.get("confidential") else scrub(text(emp.get("employerName")))
    wp = j.get("workplace") if isinstance(j.get("workplace"), dict) else {}
    workplace, t3 = (None, []) if emp.get("confidential") else scrub(text(wp.get("name")))
    took = t1 + t2 + t3
    kinds = j.get("employmentTypes")
    r = {"source": "bestjobs-ro", "country": "RO", "ledger_id": f"bestjobs-ro:{j['jobId']}", "id": str(j["jobId"]),
         "url": url, "slug": slug, "title": title, "employer": employer, "employer_confidential": bool(emp.get("confidential")),
         "workplace": workplace, "locations": names(j.get("locations"), "tooltip") or names(j.get("locations")),
         "employment_types": [k for k in kinds if isinstance(k, str)] or None if isinstance(kinds, list) else None,
         "career_levels": names(j.get("careerLevels")), "remote": bool(j.get("remote")), "partial_remote": bool(j.get("partialRemote")),
         "vacancies": j.get("vacancies") if isinstance(j.get("vacancies"), int) else None,
         "estimated_salary": text(j.get("estimatedSalary")),
         "salary_is_the_boards_estimate": True}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = get(SITEMAP)
    urls = URL.findall(body) if code == 200 else []
    if code == 200 and not urls:
        sleep(RETRY_WAIT)
        code, body = get(SITEMAP)
        urls = URL.findall(body) if code == 200 else []
    if code != 200 or not urls:
        die(f"{SITEMAP}: " + (f"HTTP {code}" if code != 200 else "no /loc-de-munca/ URL — the sitemap changed shape") + ".")
    seen, picked = set(), []
    for u, slug in urls:
        if slug not in seen:
            seen.add(slug)
            picked.append((u, slug))
    total = len(picked)
    picked = picked[:a.ads]
    out, gone, unread = [], 0, []
    for u, slug in picked:
        c, b = get(u)
        if c in (404, 410):
            gone += 1
            continue
        j = job_of(b) if c == 200 else None
        if j is None:
            unread.append(f"{slug}: " + (f"HTTP {c}" if c != 200 else "no `job` object"))
            continue
        if j.get("expired") or j.get("active") is False:
            gone += 1
            continue
        out.append(record(slug, u, j))
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{total} ad URL(s) in the sitemap; the first {len(picked)} asked: {len(out)} read, {gone} gone (404/410, expired or inactive)"
         + (f", **{len(unread)} unreadable**" if unread else "")
         + f" — a declared sample (--ads {a.ads}), in sitemap order; no date is on the ads"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if unread:
        for u in unread:
            note(f"**ad unreadable** — {u}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="BestJobs (Romania) — the ads of the declared jobs sitemap, read one by one; never the IP-sorted list, never a description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first ads of the Romanian jobs sitemap")
    s_.add_argument("--ads", type=int, default=20)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.ads < 1:
        p.error("--ads must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
