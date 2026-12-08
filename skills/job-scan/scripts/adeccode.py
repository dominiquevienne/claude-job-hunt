#!/usr/bin/env python3
"""Adecco Germany (`jobs.de.adecco.com`) — the German front's own job host: its sitemaps, then each advert's JobPosting.

  adeccode.py discover [--since YYYY-MM-DD] [--files N]
  adeccode.py search   [--since YYYY-MM-DD] [--files N] [--limit N]

WHY NOT `adecco.py`

The other Adecco fronts (France, Norway, Finland, Italy) are files of
`www.adecco.com/jobsindex.xml`, `sitemap-jobs-<country>-<lang>.xml`. **That index
lists 60 files on 2026-12-08 — Austria and Switzerland in German, and no
Germany.** The German front, `www.adecco.com/de-de`, sends «Alle Jobs» to
another host, `jobs.de.adecco.com`, whose rules allow everything and name
`Claude-User` with `Allow: /` (473 B, 2026-12-08), and declare
`/sitemap.xml`: four pages of `sitemap-jobs.xml` (`?p=2` … `?p=4`) and a
`sitemap-job-search.xml` of search pages, not read.

THE ADVERT

`/<slug>/` at the root, ~95 KB, with a JSON-LD JobPosting: title, employer
(«Adecco Personaldienstleistungen GmbH» — the agency), reference
(«JN -102026-1187307»), place, region, postcode, `datePosted`,
`validThrough`, `employmentType`, salary currency, trade. **Each `<lastmod>` is
the advert's** (83 distinct days in the first file), so `--since` filters before
any advert is read. The description is never copied.

No `Crawl-delay` is written; 2 s are ours.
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

HOST = "jobs.de.adecco.com"
INDEX = f"https://{HOST}/sitemap.xml"
JOB_FILE = re.compile(r"^/sitemap-jobs\.xml$")      # `sitemap-job-search.xml` lists search pages, not adverts
CHILD = re.compile(r"(?s)<sitemap>\s*<loc>\s*([^<\s]+)\s*</loc>")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
AD_PATH = re.compile(r"^/([a-z0-9][a-z0-9-]*)/$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1089: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[adeccode] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "de-DE,de;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def entries(xml):
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        parts = urllib.parse.urlsplit(html_mod.unescape(loc))
        m = AD_PATH.match(parts.path)
        if parts.netloc == HOST and m and not parts.query:
            out.append((m.group(1), f"https://{HOST}{parts.path}", lastmod or None))
    return out


def read_sitemaps(files=None):
    """[(id, url, lastmod)] over the sitemap-jobs pages; (rows, children read, children declared, failures)."""
    code, idx = fetch(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}.")
    kids = [html_mod.unescape(k) for k in CHILD.findall(idx)]
    kids = [k for k in kids if JOB_FILE.match(urllib.parse.urlsplit(k).path)]
    if not kids:
        die(f"{INDEX}: no <sitemap> child — the index changed; a misreading, not an empty board.", EXIT_PARTIAL)
    todo = kids[:files] if files else kids
    rows, seen, failed = [], set(), []
    for k in todo:
        c, xml = fetch(k)
        got = entries(xml) if c == 200 else []
        if c != 200 or not got:
            failed.append(f"{k.rsplit('/', 2)[-2]}: HTTP {c}" + ("" if c != 200 else ", no advert address"))
            continue
        for r in got:
            if r[0] not in seen:
                seen.add(r[0])
                rows.append(r)
    return rows, len(todo), len(kids), failed


def since_ok(lastmod, since):
    return not since or (lastmod or "")[:10] >= since


def record(i, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    return {
        "source": "adeccode", "country": "DE",
        "ledger_id": f"adeccode:{i}", "id": i, "url": url, "lastmod": lastmod,
        "title": html_mod.unescape(jp.get("title") or "").strip() or None,
        "employer": one(jp.get("hiringOrganization")).get("name") or None,
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType") or None,
        "reference": (one(jp.get("identifier")).get("value") or None) if isinstance(one(jp.get("identifier")), dict) else None,
        "trade": jp.get("relevantOccupation") or None, "category": jp.get("occupationalCategory") or None,
        "salary_currency": jp.get("salaryCurrency") or None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def _scope(n_read, n_declared, failed):
    return (f"{n_read} of the {n_declared} job sitemap page(s) read"
            + (f"; {len(failed)} FAILED ({', '.join(failed[:3])})" if failed else ""))


def cmd_discover(a):
    rows, n_read, n_declared, failed = read_sitemaps(a.files)
    kept = [r for r in rows if since_ok(r[2], a.since)]
    for i, url, lastmod in kept:
        print(json.dumps({"source": "adeccode", "country": "DE", "ledger_id": f"adeccode:{i}",
                          "id": i, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"{_scope(n_read, n_declared, failed)}; {len(rows)} distinct advert address(es), {len(kept)} kept"
         + (f" since {a.since}" if a.since else "") + ".")
    if not rows:
        sys.exit(EXIT_BROKEN)
    if failed:
        sys.exit(EXIT_PARTIAL)


def cmd_search(a):
    rows, n_read, n_declared, failed = read_sitemaps(a.files)
    todo = [r for r in rows if since_ok(r[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad = 0, 0, 0
    for i, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(i, url, lastmod, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{_scope(n_read, n_declared, failed)}; {len(rows)} listed, {len(todo)} asked"
         + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Adecco Germany: the job host's sitemaps, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the job sitemaps — address and the advert's lastmod")
    d.add_argument("--since")
    d.add_argument("--files", type=int, help="read only the first N job sitemap pages")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting (~95 KB a page), filtered by --since / --limit")
    s.add_argument("--since")
    s.add_argument("--files", type=int, help="read only the first N job sitemap pages")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
