#!/usr/bin/env python3
"""Staffsanté (`www.staffsante.fr`, France) — health-sector jobs: the jobs sitemap, then each advert's JobPosting.

  staffsante.py discover [--since YYYY-MM-DD]
  staffsante.py search   [--since YYYY-MM-DD] [--limit N]

THE ENUMERATOR

The rules are Rails' untouched default (99 B, no group, no refusal) and declare
no sitemap; `/sitemap.xml` exists anyway and names
`sitemaps/staffsante/jobs_sitemap.xml` — **11 230 adverts on 2026-12-08**, each
with its own `lastmod` (242 distinct days), at
`/offres-emploi-de-<métier>/<id>-<slug>` (113 without the trade:
`/offres-emploi/<id>-<slug>`). The list path `/offres-emploi` answers
404 (2026-12-08); the root names category and region pages instead.

THE ADVERT

Server-rendered with a JSON-LD JobPosting: title, employer, place and region,
`datePosted`, `validThrough`, `employmentType`, `educationRequirements`, and a
salary where stated. ~135 KB a page: `search` is meant with `--since`. The
description and the `skills` HTML are never copied.

No `Crawl-delay` exists to read; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.staffsante.fr"
SITEMAP = f"https://{HOST}/sitemaps/staffsante/jobs_sitemap.xml"
# `/offres-emploi-de-<métier>/<id>-<slug>` — and 113 of 11 230 without the trade, `/offres-emploi/<id>-<slug>` (2026-12-08)
# … and 42 whose slug carries no number at all («synergie-care-infirmier-…-hauts-de-seine»): the slug is then the key
# … and 15 with underscores in the slug («…_h-f_pole-enfance-anneux»)
AD_PATH = re.compile(r"^/offres-emploi(?:-de-[a-z0-9-]+)?/(((\d+)-)?[\w-]+)$")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1129: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[staffsante] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def entries(xml):
    """[(slug, url, lastmod)] of the offers sitemap, advert addresses only."""
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        loc = html_mod.unescape(loc)
        parts = urllib.parse.urlsplit(loc)
        m = AD_PATH.match(parts.path)
        if parts.netloc == HOST and m:
            out.append((m.group(3) or m.group(1), loc, lastmod or None))
    return out


def read_sitemap():
    code, xml = fetch(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}.")
    got = entries(xml)
    locs = xml.count("<loc>")
    if not got:
        die(f"{SITEMAP}: {locs} <loc>, no advert address — the sitemap changed; a misreading, not an empty board.", EXIT_PARTIAL)
    return got, locs


def since_ok(lastmod, since):
    return not since or (lastmod or "")[:10] >= since


def record(slug, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    # `jobLocation` is a LIST here, and its first Place names only the region (2026-12-08):
    # the first Place that names a town is the one read.
    places = jp.get("jobLocation") if isinstance(jp.get("jobLocation"), list) else [jp.get("jobLocation")]
    addrs = [p.get("address") for p in places if isinstance(p, dict) and isinstance(p.get("address"), dict)]
    addr = next((x for x in addrs if (x.get("addressLocality") or "").strip()), addrs[0] if addrs else {})
    sal = one(jp.get("baseSalary"))
    val = one(sal.get("value"))
    lo, hi = val.get("minValue"), val.get("maxValue")
    has_salary = isinstance(lo, (int, float)) or isinstance(hi, (int, float))
    return {
        "source": "staffsante", "country": "FR",
        "ledger_id": f"staffsante:{slug}", "id": slug, "url": url, "lastmod": lastmod,
        "title": (jp.get("title") or "").strip() or None,
        "employer": (one(jp.get("hiringOrganization")).get("name") or None),
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType"),
        "salary_min": lo if isinstance(lo, (int, float)) else None,
        "salary_max": hi if isinstance(hi, (int, float)) else None,
        "salary_currency": sal.get("currency") if has_salary else None,
        "salary_period": val.get("unitText") if has_salary else None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def cmd_discover(a):
    got, locs = read_sitemap()
    kept = [g for g in got if since_ok(g[2], a.since)]
    for slug, url, lastmod in kept:
        print(json.dumps({"source": "staffsante", "country": "FR", "ledger_id": f"staffsante:{slug}",
                          "id": slug, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"the jobs sitemap lists {len(got)} advert address(es) of {locs} <loc>; {len(kept)} kept"
         + (f" since {a.since}" if a.since else "") + ".")


def cmd_search(a):
    got, locs = read_sitemap()
    todo = [g for g in got if since_ok(g[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad = 0, 0, 0
    for slug, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(slug, url, lastmod, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"the sitemap lists {len(got)}; {len(todo)} asked" + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="French health-sector jobs from Staffsanté: the jobs sitemap, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the offers sitemap — address and lastmod, one request")
    d.add_argument("--since")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting, filtered by --since on the lastmod or --limit (an advert is ~135 KB)")
    s.add_argument("--since")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
