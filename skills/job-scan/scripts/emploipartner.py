#!/usr/bin/env python3
"""EmploiPartner (Algeria) — the offers listed in the site's declared jobs sitemap (#2930).

  emploipartner.py jobs [--limit N]

THE LIST IS THE SITEMAP

The search page `/fr/jobs/search` is a React Router page whose offers are fetched in the browser;
its HTML carries none. `robots.txt` declares `Sitemap: https://www.emploipartner.com/sitemap.xml`,
an index of four files, one of them `sitemap.jobs.xml`: each `<url>` is an offer
`/fr/jobs/<id>/<slug>` with its `<lastmod>` (pilot's ruling of 2026-12-26, Q-c: read the
declared sitemap, CVs filtered).

Measured 2026-12-26: the index (03:41:22Z, 476 B) names `sitemap.static`, `sitemap.jobs`,
`sitemap.companies` and `sitemap.blog`; `sitemap.jobs.xml` (03:41:34Z, 40 876 B) lists **300**
offers, `lastmod` 2026-12-22 to 2026-12-24. 300 is a round number: the file may hold only the
newest offers. **No adapter run was made against the host.**

THE TITLE COMES FROM THE ADDRESS: the sitemap carries no title, so `title` is the slug in words
(«charge-des-moyens-generaux-62» → «charge des moyens generaux»; the trailing counter the site
adds to repeated slugs is dropped), without accents, and the record says `title_from_address:
true`. The offer's page holds the real title; the adapter does not read it. `posted` is not
known: `lastmod` is carried as `changed`. An address outside `/fr/jobs/<id>/` (a CV, a company)
is never emitted.

PARTIAL (exit 6): a jobs sitemap that fails, or an entry that is not an offer address. An index
that names no jobs sitemap, or a jobs sitemap with no entry, is a misreading.

The rules (2026-12-25): `robots.txt` refuses only `/uploads/` to `*`. No `Crawl-delay`; the
adapter paces itself at 2 s and makes two requests. Terms: `no-clause` (see the card).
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.emploipartner.com"
BASE = f"https://{HOST}"
INDEX = f"{BASE}/sitemap.xml"           # as `robots.txt` declares it
SOURCE_NAME = "EmploiPartner"

LOC = re.compile(r"<loc>\s*([^<]+?)\s*</loc>")
URL = re.compile(r"<url>(.*?)</url>", re.S)
LASTMOD = re.compile(r"<lastmod>\s*(\d{4}-\d{2}-\d{2})")
JOBS_MAP = re.compile(r"^https://www\.emploipartner\.com/sitemap\.jobs[^/]*\.xml$")
OFFER = re.compile(r"^https://www\.emploipartner\.com/fr/jobs/(\d+)/([a-z0-9-]+)$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every offer address of the declared jobs sitemap.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[emploipartner] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _pace.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/xml,text/xml"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def words(slug):
    """The slug in words, the site's trailing counter for repeated slugs dropped."""
    s = re.sub(r"-\d+$", "", slug) or slug
    return re.sub(r"-+", " ", s).strip()


def record(loc, lastmod):
    m = OFFER.match(loc)
    if not m:
        return None
    title = words(m.group(2))
    if not title:
        return None
    return {
        "source": "emploipartner",
        "country": "DZ",
        "ledger_id": f"emploipartner:{m.group(1)}", "id": m.group(1),
        "url": loc,
        "title": title,
        "title_from_address": True,
        "employer": None,
        "changed": lastmod,
        "published_by": SOURCE_NAME,
    }


def cmd_jobs(a, get=fetch):
    code, index = get(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}")
    maps = [u for u in dict.fromkeys(LOC.findall(index or "")) if JOBS_MAP.match(u)]
    if not maps:
        die(f"{INDEX}: no jobs sitemap named — a misreading.", EXIT_PARTIAL)
    partial, seen, unread, emitted, entries = [], set(), 0, 0, 0
    for url in maps:
        code, body = get(url)
        if code != 200:
            partial.append(f"{url} answered HTTP {code}")
            continue
        for block in URL.findall(body or ""):
            lm, dm = LOC.search(block), LASTMOD.search(block)
            if not lm:
                continue
            entries += 1
            r = record(lm.group(1), dm.group(1) if dm else None)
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
    if not entries and not partial:
        die(f"{', '.join(maps)}: no entry — a misreading, not an empty board.", EXIT_PARTIAL)
    if unread:
        partial.append(f"{unread} entr(y/ies) not an offer address")
    note(f"{emitted} offer(s) emitted, {len(seen)} distinct in {len(maps)} jobs sitemap(s); titles are read "
         f"from the addresses. The sitemap may hold only the newest offers.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="EmploiPartner (Algeria): the offers of the declared jobs sitemap.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer address of the jobs sitemap")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
