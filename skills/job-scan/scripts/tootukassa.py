#!/usr/bin/env python3
"""Töötukassa (`www.tootukassa.ee`) — Estonia's public employment service, read through the job-offer sitemap its rules name: one record per offer, the title taken from the offer's own address.

  tootukassa.py list [--limit N]

THE ONLY OPEN ROUTE: the list page `/et/toopakkumised` and every offer page are an
Angular shell (140 797 B, no offer in the markup, no JSON-LD); the data comes from
`/web/graphql`, which `Disallow: /web/` refuses in writing — for every route, a tab
included. The rules name `Sitemap: /web/joboffers/sitemap.xml` and open it with
`Allow: /web*/sitemap.xml`: an index of pages (`?page=1..3` on 2026-12-08), each `<url>`
one offer in Estonian with its English and Russian alternates.

THE RECORD: id, address (the Estonian one), `title` — **the words of the address's slug**
(«turvatootaja» for «turvatöötaja»: ASCII, diacritics lost, as the site wrote it), and
`lastmod`, the sitemap's date (not a publication date). No employer, no place: the
sitemap carries none, and the page that would is behind the refused API. **No offer page
is opened.**

THE WITNESS: none — the sitemap states no total. On 2026-12-08 it held 1 394 offers.
The rules ask 10 seconds between requests (`Crawl-delay: 10`): the run is the index and
its pages, about 40 seconds. Requests go through `_gated` (#1607).

Measured for #1791, 2026-12-08 16:23–16:27 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.tootukassa.ee"
BASE = "https://www.tootukassa.ee"
INDEX = BASE + "/web/joboffers/sitemap.xml"
PAGE = re.compile(r"<loc>\s*(https://www\.tootukassa\.ee/web/joboffers/sitemap\.xml\?page=\d+)\s*</loc>")
URL = re.compile(r"<url>(.*?)</url>", re.S)
OFFER = re.compile(r"<loc>\s*https://www\.tootukassa\.ee/et/toopakkumised/([a-z0-9-]+?)-(\d+)\s*</loc>")
LASTMOD = re.compile(r"<lastmod>\s*(\d{4}-\d{2}-\d{2})")
MAX_PAGES = 50

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the records of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[tootukassa] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=10.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/xml"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def offers(body):
    out = []
    for m in URL.finditer(body or ""):
        o = OFFER.search(m.group(1))
        if not o:
            continue
        lm = LASTMOD.search(m.group(1))
        out.append({
            "source": "tootukassa", "country": "EE", "ledger_id": f"tootukassa:{o.group(2)}", "id": o.group(2),
            "url": f"{BASE}/et/toopakkumised/{o.group(1)}-{o.group(2)}",
            "title": o.group(1).replace("-", " "),
            "lastmod": lm.group(1) if lm else None,
        })
    return out


def cmd_list(a):
    code, body = get(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}")
    pages = list(dict.fromkeys(PAGE.findall(body or "")))
    if not pages:
        die(f"{INDEX}: HTTP 200 and no sitemap page — the index changed shape.", EXIT_PARTIAL)
    kept, seen = [], set()
    for i, url in enumerate(pages[:MAX_PAGES]):
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if kept else EXIT_BROKEN)
        for r in offers(body):
            if r["id"] not in seen:
                seen.add(r["id"])
                kept.append(r)
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the job-offer sitemap, {min(len(pages), MAX_PAGES)} of {len(pages)} page(s): **{len(kept)} distinct offer(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + "; the title is the address's slug (ASCII, diacritics lost); no employer, no place.")
    note("the sitemap states no total — nothing to compare" + ("; a zero here has no witness." if not kept else "."))   # #2366


def main():
    p = argparse.ArgumentParser(description="Töötukassa (Estonia) — the public employment service's job-offer sitemap; title from the address, no offer page, no employer, no place.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every offer the sitemap names")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
