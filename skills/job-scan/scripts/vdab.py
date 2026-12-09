#!/usr/bin/env python3
"""VDAB (`www.vdab.be`, Belgium — Flanders' public employment service): the newest ads, through
the vacancies sitemap its rules declare, one ad page at a time.

  vdab.py list [--files N] [--ads N] [--limit N]

THE RULES: `www.vdab.be/robots.txt` (2026-12-09), read and certain, refuses among others
`/api/vindeenjob/` (the job search's data API), `/vacatures/`, `/zoeken/`, `/search/` and
`/*action=*`, and DECLARES `Sitemap: /sitemap/vindeenjob/vacatures/index.xml`. The intent is
plain — the search API is withheld, the ads are offered through their sitemap — and this
script never asks the API for anything.

THE SITEMAP: the index lists files `index-<year>-<week>-<n>.xml`, each with a `lastmod`
(217 files on 2026-12-09, 2024-06 → 2026-12-09); a file holds up to 2,000 `<url>` entries
`/vindeenjob/vacatures/<id>/<slug>` with their own `lastmod`. A 2024 file still pointed at a
live ad posted in 2014: the files read as the live inventory sorted by last change. Whether a
closed ad leaves the sitemap is not measured — an ad page that answers 404 or 410 is counted
`gone`, never emitted.

THE AD PAGE: served by the server with a schema.org `JobPosting` — title, hiringOrganization,
jobLocation address (locality, postcode, country), employmentType, datePosted; no
validThrough. **The description is never read into the record.**

THE RECORD: id, url, title and employer (scrubbed of contacts), locality, postcode, country,
employment types, `posted` (the day of datePosted) and `listed` (the day of the sitemap
lastmod). The run is a declared sample: `--files 1` newest file, `--ads 20` newest URLs.

THE WITNESS: the URLs counted in the files read, against the ads read, gone and unreadable.

Measured for #1873, 2026-12-09.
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
import _ldjson
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.vdab.be"
BASE = "https://www.vdab.be"
INDEX = BASE + "/sitemap/vindeenjob/vacatures/index.xml"
RETRY_WAIT = 10
sleep = time.sleep
ENTRY = re.compile(r"<sitemap>\s*<loc>\s*(https://www\.vdab\.be/sitemap/vindeenjob/vacatures/index-\d{4}-\d{1,2}-\d+\.xml)\s*</loc>"
                   r"\s*(?:<lastmod>\s*([^<\s]+)\s*</lastmod>)?", re.S)
URL = re.compile(r"<url>\s*<loc>\s*(https://www\.vdab\.be/vindeenjob/vacatures/(\d+)/[^<\s/]+)\s*</loc>"
                 r"\s*(?:<lastmod>\s*([^<\s]+)\s*</lastmod>)?", re.S)
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[vdab] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html,application/xml"})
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


def day(v):
    m = DAY.match(v or "")
    return m.group(0) if m else None


def posting(body):
    for o in _ldjson.objects(body or ""):
        if isinstance(o, dict) and o.get("@type") == "JobPosting":
            return o
    return None


def record(jid, url, listed, jp):
    title, t1 = scrub((_ldjson.label(jp.get("title")) or "").strip() or None)
    employer, t2 = scrub((_ldjson.label(jp.get("hiringOrganization")) or "").strip() or None)
    took = t1 + t2
    addr = _ldjson.one((_ldjson.one(jp.get("jobLocation")) or {}).get("address")) or {}
    kinds = jp.get("employmentType")
    r = {"source": "vdab", "country": "BE", "ledger_id": f"vdab:{jid}", "id": jid, "url": url,
         "title": title, "employer": employer,
         "locality": (addr.get("addressLocality") or None) if isinstance(addr, dict) else None,
         "postcode": (addr.get("postalCode") or None) if isinstance(addr, dict) else None,
         "employment_types": [k for k in (kinds if isinstance(kinds, list) else [kinds]) if isinstance(k, str) and k] or None,
         "posted": day(jp.get("datePosted") if isinstance(jp.get("datePosted"), str) else None),
         "listed": day(listed)}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = get(INDEX)
    files = ENTRY.findall(body) if code == 200 else []
    if code == 200 and not files:
        sleep(RETRY_WAIT)
        code, body = get(INDEX)
        files = ENTRY.findall(body) if code == 200 else []
    if code != 200 or not files:
        die(f"{INDEX}: " + (f"HTTP {code}" if code != 200 else "no vacancy file listed — the index changed shape") + ".")
    files.sort(key=lambda f: (f[1] or "", f[0]), reverse=True)
    urls, failed = {}, []
    for loc, _ in files[:a.files]:
        c, b = get(loc)
        found = URL.findall(b) if c == 200 else []
        if c != 200 or not found:
            failed.append(f"{loc.rsplit('/', 1)[-1]}: " + (f"HTTP {c}" if c != 200 else "no ad URL"))
            continue
        for u, jid, lm in found:
            if jid not in urls or (lm or "") > (urls[jid][1] or ""):
                urls[jid] = (u, lm)
    picked = sorted(urls.items(), key=lambda kv: (kv[1][1] or "", kv[0]), reverse=True)[:a.ads]
    out, gone, unread = [], 0, []
    for jid, (u, lm) in picked:
        c, b = get(u)
        if c in (404, 410):
            gone += 1
            continue
        jp = posting(b) if c == 200 else None
        if jp is None:
            unread.append(f"{jid}: " + (f"HTTP {c}" if c != 200 else "no JobPosting"))
            continue
        out.append(record(jid, u, lm, jp))
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{min(a.files, len(files))} of {len(files)} sitemap file(s) read, {len(urls)} ad URL(s) in them; "
         f"the newest {len(picked)} asked: {len(out)} read, {gone} gone (404/410)"
         + (f", **{len(unread)} unreadable**" if unread else "")
         + f" — a declared sample (--files {a.files}, --ads {a.ads})"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if failed or unread:
        for f in failed:
            note(f"**file failed** — {f}")
        for u in unread:
            note(f"**ad unreadable** — {u}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="VDAB (Belgium, Flanders) — the newest ads through the declared sitemap; never the search API, never a description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest ads of the newest sitemap files")
    s_.add_argument("--files", type=int, default=1)
    s_.add_argument("--ads", type=int, default=20)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.files < 1 or a.ads < 1:
        p.error("--files and --ads must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
