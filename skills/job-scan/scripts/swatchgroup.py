#!/usr/bin/env python3
"""The Swatch Group's job adverts (`www.swatchgroup.com`) — its own sitemap, then each advert's JobPosting.

  swatchgroup.py discover [--since YYYY-MM-DD]
  swatchgroup.py search   [--since YYYY-MM-DD] [--limit N]

THE ENUMERATOR

The group's Drupal site serves `/sitemap.xml` (683 KB, not declared by the
rules): **1 137 `/en/job/<id>`** on 2026-12-08, each with its own `<lastmod>`
(624 distinct). **The sitemap keeps adverts that are gone**: `/en/job/30675`
(lastmod June) answers 404 «no longer…». So `search` reads with `--since` and
counts a 404 as gone, not as a failure.

THE ADVERT

A JSON-LD JobPosting with few fields: title (escaped twice: «&amp;amp;»),
the hiring company of the group («The Swatch Group (U.S.) Inc.»),
`datePosted`, and an address whose `addressRegion` holds postcode and place
(«33126 Miami FL») — **no country field**, so none is claimed: the group
recruits beyond Switzerland. The «Apply» link goes to the ATS, Lumesse
TalentLink (`apply5.lumessetalentlink.com/…?jobId=<opaque>`): carried as
`apply_url`, never fetched. The description is counted, never copied.

The rules refuse `/search/` and Drupal's back office, nothing under `/en/job/`;
no `Crawl-delay`, 2 s are ours.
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.swatchgroup.com"
SITEMAP = f"https://{HOST}/sitemap.xml"
APPLY = re.compile(r'href="(https://apply\d*\.lumessetalentlink\.com/apply-app/pages/application-form\?jobId=[A-Za-z0-9]+)')
AD_PATH = re.compile(r"^/en/job/(\d+)$")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1108: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "swatchgroup", "host": "www.swatchgroup.com", "by": "terms", "clause": "§ 4.2",
           "says": "Die Lizenz unterliegt den Nutzungsbedingungen und umfasst nicht die Verwendung von Daten-Mining, "
                   "Robotern oder ähnlichen Tools zur Datenerfassung und –extraktion.",
           "means": "the licence to use the site does not cover data mining, robots or similar tools to collect and extract "
                   "data",
           "at": "https://www.swatchgroup.com/de/nutzungsbedingungen", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[swatchgroup] {msg}", file=sys.stderr)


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


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "en-GB,en;q=0.9,de;q=0.8,fr;q=0.7"})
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
            out.append((m.group(1), loc, lastmod or None))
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


def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    for _ in range(3):   # the title arrives escaped twice («&amp;amp;»): until stable
        t = html_mod.unescape(s)
        if t == s:
            break
        s = t
    return re.sub(r"\s+", " ", s).strip()


def record(jid, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    apply = APPLY.search(page)
    return {
        "source": "swatchgroup", "country": None,   # the JobPosting names none, and the group recruits abroad
        "ledger_id": f"swatchgroup:{jid}", "id": jid, "url": url, "lastmod": lastmod,
        "title": text(jp.get("title")) or None,
        "employer": text(one(jp.get("hiringOrganization")).get("name")) or None,
        "place": text(addr.get("addressRegion")) or None,
        "posted": (jp.get("datePosted") or "")[:10] or None,
        "apply_url": html_mod.unescape(apply.group(1)) if apply else None,
        "description_chars": len(text(jp.get("description"))),
    }


def cmd_discover(a):
    got, locs = read_sitemap()
    kept = [g for g in got if since_ok(g[2], a.since)]
    for slug, url, lastmod in kept:
        print(json.dumps({"source": "swatchgroup", "country": None, "ledger_id": f"swatchgroup:{slug}",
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
    p = argparse.ArgumentParser(description="The Swatch Group's job adverts: its sitemap, then each advert's JobPosting.")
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
