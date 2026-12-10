#!/usr/bin/env python3
"""Liberia HR Jobs (`liberiahrjobs.com`, Liberia) — the open adverts, from the newest advert sitemap and each advert's JobPosting. Issue #1949.

  liberiahrjobs.py list [--window DAYS] [--limit N]

THE ENUMERATION (2026-12-09)

The site is WordPress with the InWave «injob» theme. Its home page shows 36 adverts and no
pager; its «3510 Jobs» filter is the theme's `admin-ajax.php` call, which is a library's
internal call and is NOT recomposed here. The declared feeds are the blog's and one per
location. **The route is the sitemaps the rules declare** (`Allow: /`): the index
`/sitemap.xml` names `iwj_job-sitemap.xml` … `iwj_job-sitemap4.xml`, in date order (1 000 +
1 000 + 1 000 + 615 adverts, `lastmod` 2019-09-24 → 2026-12-09). The index also names candidate
sitemaps (`iwj_candidate-sitemap*.xml`, CVs): **they are never read.**

The adapter reads **the last `iwj_job-sitemap` the index names**, keeps the entries whose
`lastmod` is within `--window` days (default 60) or that carry no `lastmod`, and reads each
advert's `JobPosting`. **The window was chosen on a measurement of the WHOLE last file**
(2026-12-09 14:21:05–14:41:46Z, `--window 300`, 615 adverts read): 29 open, 586 past their
`validThrough`; the oldest open one's `lastmod` was 16 days old, one had none. 60 days is
nearly four times that (132 reads, against 615), and the repository's convention for a window.
The 29 are the 29 open adverts the home page shows.

THE RECORD — AN ALLOW-LIST

From the advert's `JobPosting`: title, employer (`hiringOrganization`), place
(`addressLocality`), `datePosted`, `validThrough`. **An advert whose `validThrough` is past is
not emitted**; one without a `JobPosting` is counted and named. Never: the description, the
application e-mail or any contact.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import label, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "liberiahrjobs.com"
INDEX = f"https://{HOST}/sitemap.xml"
JOB_SITEMAP = re.compile(r"<loc>\s*(https://liberiahrjobs\.com/iwj_job-sitemap(\d*)\.xml)\s*</loc>")
URL = re.compile(r"(?s)<url>(.*?)</url>")
LOC = re.compile(r"<loc>\s*(https://liberiahrjobs\.com/job/([a-z0-9%_-]+)/)\s*</loc>")
LASTMOD = re.compile(r"<lastmod>\s*(\d{4}-\d{2}-\d{2})")
WINDOW = 60

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "posted", "closes")

# What a `list` run must produce to count as working — measured LIVE on 2026-12-09 (see the card).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[liberiahrjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def newest_job_sitemap(index):
    found = [(int(n or 1), u) for u, n in JOB_SITEMAP.findall(index)]
    return max(found)[1] if found else None


def entries(sitemap):
    out = []
    for b in URL.findall(sitemap):
        m = LOC.search(b)
        if m:
            lm = LASTMOD.search(b)
            out.append((m.group(1), m.group(2), lm.group(1) if lm else None))
    return out


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", v) if isinstance(v, str) else None
    return m.group(1) if m else None


def plain(v):
    """The JSON-LD carries its text escaped («Legal &#038; Regulatory», «PSD Liberia (M/W) &#8211; …»)."""
    return " ".join(html_mod.unescape(v).split()) or None if isinstance(v, str) else None


def record(url, slug, page):
    jp = next(iter(postings(page)), None)
    if not isinstance(jp, dict) or not isinstance(jp.get("title"), str):
        return None
    loc = jp.get("jobLocation")
    loc = loc[0] if isinstance(loc, list) and loc else loc
    addr = loc.get("address") if isinstance(loc, dict) else None
    place = addr.get("addressLocality") if isinstance(addr, dict) else None
    return {"source": "liberiahrjobs", "country": "LR", "ledger_id": f"liberiahrjobs:{slug}", "id": slug, "url": url,
            "title": plain(jp["title"]), "employer": plain(label(jp.get("hiringOrganization"))),
            "location": plain(place),
            "posted": day(jp.get("datePosted")), "closes": day(jp.get("validThrough"))}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    code, index = get(INDEX)
    newest = newest_job_sitemap(index) if code == 200 else None
    if not newest:
        die(f"{INDEX}: HTTP {code}, no iwj_job sitemap named — the index changed; a misreading, not an empty board.", EXIT_PARTIAL)
    code, sm = get(newest)
    got = entries(sm) if code == 200 else []
    if not got:
        die(f"{newest}: HTTP {code}, no /job/ entry — a misreading, not an empty board.", EXIT_PARTIAL)
    since = (today - datetime.timedelta(days=a.window)).isoformat()
    picked = [e for e in got if e[2] is None or e[2] >= since]
    emitted = closed = nojp = 0
    unread = []
    for url, slug, _lm in picked:
        if a.limit and emitted >= a.limit:
            break
        code, page = get(url)
        if code != 200:
            unread.append(url)
            note(f"{url}: HTTP {code} — not read, named here")
            continue
        rec = record(url, slug, page)
        if rec is None:
            nojp += 1
            continue
        if rec["closes"] and rec["closes"] < today.isoformat():
            closed += 1
            continue
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    note(f"{newest.rsplit('/', 1)[-1]}: {len(got)} advert(s), {len(picked)} with lastmod within {a.window} day(s) or none; "
         f"**{emitted} emitted** (open), {closed} past their validThrough, {nojp} without a JobPosting, {len(unread)} unread. "
         "The site states no open count; adverts older than the window are not read. Never read: the candidate sitemaps.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Liberia HR Jobs: the open adverts of the newest advert sitemap, each read for its JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest advert sitemap's recent entries, open ones emitted")
    s_.add_argument("--window", type=int, default=WINDOW, help=f"read entries whose lastmod is at most this many days old (default {WINDOW})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
