#!/usr/bin/env python3
"""Kariera (`kariera.com.cy`, Cyprus — a national job board on WordPress / JobMonster): the
newest ads from its own job list, page by page — never a description, never a CV.

  kariera_cy.py list [--pages N] [--limit N]

THE RULES (309 B, 2026-12-09): `*` refuses `/wp-admin/`, feeds, trackbacks, `*?s=*`, `/dev/`
and the theme's uploads; `/jobs/` and `/jobs/page/N/` are allowed.

THE LIST: `/jobs/` says «Showing 1–10 of 234 jobs» and links `/jobs/page/N/`. Each
`<article class="… noo_job … post-<id> …" data-url="<ad>">` carries the title, `job-company`,
`job-type`, `job-location` (one to four places), `time.entry-date[datetime]` (posted),
`job-date__closing` (an English date) and `job-category`. The jobs sitemap lists 118 URLs
against 234 stated and is not the inventory; `noo_resume` (CVs) is never read.

THE RECORD — an allow-list: id, url, title and employer (scrubbed of telephones and e-mail
addresses), job type, locations, posted (date), closes (ISO date, from the English date as
written), category.

THE WITNESS: the stated «of N jobs» printed beside the pages read — never this run's
denominator.

Measured for #1905, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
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

HOST = "kariera.com.cy"
LIST = "https://kariera.com.cy/jobs/"
RETRY_WAIT = 10
sleep = time.sleep
ARTICLE = re.compile(r'<article class="([^"]*\bnoo_job\b[^"]*)"[^>]*\bdata-url="(https://kariera\.com\.cy/jobs/[a-z0-9%-]+/)"[^>]*>(.*?)</article>', re.S)
POST = re.compile(r"\bpost-(\d{1,10})\b")
TITLE = re.compile(r'class="loop-item-title[^"]*"[^>]*>\s*<a [^>]*>(.*?)</a>', re.S)
COMPANY = re.compile(r'class="job-company"[^>]*>.*?<span\s*>(.*?)</span>', re.S)
JOBTYPE = re.compile(r'class="job-type"[^>]*>.*?<span>(.*?)</span>', re.S)
LOCBLOCK = re.compile(r'class="job-location"[^>]*>(.*?)</span>', re.S)
EM = re.compile(r"<em>(.*?)</em>", re.S)
POSTED = re.compile(r'<time class="entry-date" datetime="(\d{4}-\d{2}-\d{2})T')
CLOSING = re.compile(r'class="job-date__closing"[^>]*>(.*?)</span>', re.S)
CATEGORY = re.compile(r'class="job-category"[^>]*>.*?<a [^>]*>(.*?)</a>', re.S)
STATED = re.compile(r"Showing\s+\d+(?:&ndash;|–|-)\d+\s+of\s+(\d+)\s+jobs")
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
    print(f"[kariera] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(n):
    return LIST if n == 1 else f"{LIST}page/{n}/"


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html", "Accept-Language": "en"})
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


def clean(s):
    if s is None:
        return None
    s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    return s or None


def first(rx, s):
    m = rx.search(s)
    return clean(m.group(1)) if m else None


def iso(written):
    """«January 8, 2027» → 2027-01-08; anything else None (never guessed)."""
    try:
        return datetime.datetime.strptime(written or "", "%B %d, %Y").date().isoformat()
    except ValueError:
        return None


def record(classes, url, body):
    m = POST.search(classes)
    title, t1 = scrub(first(TITLE, body))
    if not m or not title:
        return None
    employer, t2 = scrub(first(COMPANY, body))
    lb = LOCBLOCK.search(body)
    places = [p for p in (clean(x) for x in EM.findall(lb.group(1))) if p] if lb else []
    posted = POSTED.search(body)
    r = {"source": "kariera", "country": "CY", "ledger_id": f"kariera:{m.group(1)}", "id": m.group(1), "url": url,
         "title": title, "employer": employer, "job_type": first(JOBTYPE, body), "locations": places or None,
         "posted": posted.group(1) if posted else None, "closes": iso(first(CLOSING, body)), "category": first(CATEGORY, body)}
    took = t1 + t2
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, stated, unread, failed, pages = set(), [], None, 0, None, 0
    for n in range(1, a.pages + 1):
        url = page_url(n)
        code, body = get(url)
        cards = ARTICLE.findall(body) if code == 200 else []
        if n == 1 and not cards:
            sleep(RETRY_WAIT)
            code, body = get(url)
            cards = ARTICLE.findall(body) if code == 200 else []
            if not cards:
                die(f"{url}: " + (f"HTTP {code}" if code != 200 else "no job card — the page changed shape") + ".")
        if code == 404:
            break                     # past the last page
        if not cards:
            failed = f"page {n}: " + (f"HTTP {code}" if code != 200 else "no job card")
            break
        pages += 1
        if stated is None:
            s = STATED.search(body)
            stated = int(s.group(1)) if s else None
        for classes, href, inner in cards:
            r = record(classes, href, inner)
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) read, {len(out)} distinct ad(s)" + (f", **{unread} unreadable**" if unread else "")
         + f" — a declared sample (--pages {a.pages}); the board states {stated if stated is not None else '(none)'} jobs, never this run's denominator"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Kariera (Cyprus) — the newest ads from its own job list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest ads, page by page")
    s_.add_argument("--pages", type=int, default=5)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
