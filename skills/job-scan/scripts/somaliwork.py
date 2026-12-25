#!/usr/bin/env python3
"""Somali Work (`somaliwork.info`, Somalia): «CV-based job matching for Somalia», read through its own sitemap and each
job page's JobPosting, against the home page's own per-category counts. Issue #2775.

  somaliwork.py list [--limit N]

THE RULES (`robots.txt`, 200, 211 B, 2026-12-23): `*` may read `/`, and `/admin`, `/dashboard`, `/employer`,
`/seeker`, `/settings` and `/api/` are refused. One sitemap. No crawl delay; 2 s is ours.

THE TERMS: the home page links only a privacy policy (`/privacy`, «Last updated: 10 October 2026», read 2026-12-23 before
any list), which says nothing on robots, scraping or automated access. `none-found`.

WHY NOT `/jobs`: the list page renders «Searching…» and fills itself from `/api/`, which `robots.txt` refuses. So the
list is never asked. Instead:
1. `/` states «N open jobs» per category; their sum is the witness (9 on 2026-12-23).
2. `/sitemap.xml` (declared in `robots.txt`) lists every job page `/jobs/<24 hex>` (9 on 2026-12-23).
3. Each job page carries a JobPosting: title, `datePosted`, `employmentType`, `industry`, `jobLocation`, maybe
   `validThrough`. A job past `validThrough` is counted and not emitted; one with no `validThrough` posted more than 60
   days ago is emitted and counted as likely stale (the rule for weak boards).

`hiringOrganization` names the platform («somaliwork main») for jobs it posts itself; that name is not an employer and
is not kept.

THE RECORD: the job id (the ledger key), the job page, title, employer (when it is not the platform), place, kind,
category, posted, valid through. The description is not kept.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "somaliwork.info"
BASE = f"https://{HOST}"
HOME = f"{BASE}/"
SITEMAP = f"{BASE}/sitemap.xml"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_JOBS = 200
JOB_RE = re.compile(r"^https://somaliwork\.info/jobs/([0-9a-f]{24})$")
CATEGORY_RE = re.compile(r'(?s)href="/jobs\?category=[^"]+"[^>]*>(.*?)</a>')
OPEN_RE = re.compile(r"(\d+)\s+open\s+jobs?\b")
LDJSON_RE = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
PLATFORM_RE = re.compile(r"(?i)^somali\s*work\b|^somaliwork\b")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[somaliwork] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url not in (HOME, SITEMAP) and not JOB_RE.match(url):
        die(f"{url}: only {HOME}, {SITEMAP} and a job page are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,application/xml;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(v):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(v or "")))).strip()


def stated(page):
    """The sum of the home page's «N open jobs» per category, or None when no category says it."""
    found = [int(m) for c in CATEGORY_RE.findall(page or "") for m in OPEN_RE.findall(text(c))]
    return sum(found) if found else None


def job_urls(xml):
    out = []
    for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml or ""):
        if JOB_RE.match(loc) and loc not in out:
            out.append(loc)
    return out


def posting(page):
    for blob in LDJSON_RE.findall(page or ""):
        try:
            d = json.loads(blob)
        except ValueError:
            continue
        for x in (d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []):
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(v or ""))
    return m.group(1) if m else None


def place(p):
    loc = p.get("jobLocation")
    loc = loc[0] if isinstance(loc, list) and loc else loc
    addr = loc.get("address") if isinstance(loc, dict) else None
    return text(addr.get("addressLocality")) or None if isinstance(addr, dict) else None


def employer(p):
    org = p.get("hiringOrganization")
    name = text(org.get("name")) if isinstance(org, dict) else ""
    return None if not name or PLATFORM_RE.match(name) else name


def cmd_list(a):
    on = today()
    code, home = request(HOME)
    if code != 200:
        die(f"{HOME}: HTTP {code}", EXIT_PARTIAL)
    n = stated(home)
    if n is None:
        die(f"{HOME}: HTTP 200 but no «N open jobs» per category — the page changed shape; INDETERMINATE.", EXIT_PARTIAL)
    code, xml = request(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}", EXIT_PARTIAL)
    urls = job_urls(xml)
    if len(urls) > MAX_JOBS:
        die(f"{SITEMAP}: {len(urls)} job pages, over the {MAX_JOBS} this adapter reads one by one — not walked.", EXIT_PARTIAL)
    emitted, expired, stale, failed, bad = 0, 0, 0, [], 0
    for url in urls:
        code, page = request(url)
        if code != 200:
            failed.append(f"{url.rsplit('/', 1)[1]} ({code})")
            continue
        p = posting(page)
        title = text(p.get("title")) if p else ""
        if not title:
            bad += 1
            continue
        until, posted = day(p.get("validThrough")), day(p.get("datePosted"))
        if until and until < on.isoformat():
            expired += 1
            continue
        if not until and posted and (on - dt.date.fromisoformat(posted)).days > STALE_DAYS:
            stale += 1                       # emitted all the same, and said: the rule for weak boards
        if a.limit and emitted >= a.limit:
            continue
        jid = JOB_RE.match(url).group(1)
        print(json.dumps({"source": "somaliwork", "country": "SO", "ledger_id": f"somaliwork:{jid}", "id": jid, "url": url,
                          "title": title, "company": employer(p), "location": place(p),
                          "employment_type": text(p.get("employmentType")) or None,
                          "category": text(p.get("industry")) or None, "posted": posted, "valid_through": until},
                         ensure_ascii=False))
        emitted += 1
    word = "equal" if len(urls) == n else "NOT equal"
    note(f"{len(urls)} job page(s) in the sitemap, the home page's categories state {n} open — {word}. {emitted} emitted "
         f"({stale} with no closing date and posted more than {STALE_DAYS} days ago, likely stale), {expired} past "
         f"their closing date, {bad} without a JobPosting title, {len(failed)} failed")
    if failed:
        note("failed: " + "; ".join(failed))
    if failed or bad or len(urls) != n:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Somali Work — its sitemap's job pages, against the home page's counts. Issue #2775.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job page the sitemap lists, by its JobPosting")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
