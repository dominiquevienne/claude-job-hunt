#!/usr/bin/env python3
"""Umana (`www.umana.it`, Italy) — the agency's offers: its jobs sitemap, then each advert page.

  umana.py discover [--since YYYY-MM-DD]
  umana.py search   [--since YYYY-MM-DD] [--limit N]

WHERE THE OFFERS ARE LISTED

The root links no advert (2026-10-06), and `/per-le-persone/offerte-di-lavoro/`
shows ten offers in a slider (links to a third party, `api.cving.com`) and an
EMPTY widget; its search form (`job_search.js`) only builds filter addresses.
**The enumerator is the sitemap the rules declare**: `sitemap.xml` →
`jobs-sitemap.xml`, **1 149 advert addresses with their `lastmod`** on
2026-12-08, every one `/per-le-persone/offerte-di-lavoro/<slug>/<id>/`.

EACH ADVERT

Rendered server-side, without JSON-LD: the title in `<h1>`; then «Offerte di
lavoro | <province> | <area>», the province linking
`/offerte-di-lavoro/tutti/<region>/<province>`; the text; a hidden block with
two dates, published and expiring; «Filiale UMANA di riferimento» and the
branch's own city. The description is never copied — its length is given; the
branch's postal address is the agency's, and only its city is carried.

The rules (`*`: `Disallow: /wp-admin/` and four absolute addresses of PDFs)
refuse none of these paths and set no `Crawl-delay`; 2 s are ours. About 95 KB
an advert: the whole board is some 110 MB, so `search --since` is the intended use.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.umana.it"
SITEMAP = f"https://{HOST}/jobs-sitemap.xml"
AD_PATH = re.compile(r"^/per-le-persone/offerte-di-lavoro/([^/]+)/(\d+)/?$")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
H1 = re.compile(r"(?s)<h1[^>]*>(.*?)</h1>")
PROVINCE = re.compile(r'<a class="shortlink" href="/per-le-persone/offerte-di-lavoro/tutti/([^/"]+)/([^/"]+)/?">(.*?)</a>')
AREA = re.compile(r'<a class="shortlink" href="/per-le-persone/offerte-di-lavoro/(?!tutti/)[^"]+">(.*?)</a>')
BODY = re.compile(r"(?s)</h1>(.*?)<div style=\"display:none\">")
DATES = re.compile(r'(?s)<div style="display:none">\s*(\d{4}-\d{2}-\d{2})\s*<br\s*/?>\s*(\d{4}-\d{2}-\d{2})?')
BRANCH = re.compile(r'(?s)Filiale UMANA di riferimento:</h6>\s*<strong class="address">\s*([^<]+?)\s*<br')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1081: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "umana", "host": "www.umana.it", "by": "terms", "clause": "«Condizioni d’uso del sito»",
           "says": "È altresì vietato il trasferimento, la copia, la riproduzione, la trasformazione, la pubblicazione, la "
                   "distribuzione, la memorizzazione o l’estrazione con qualsiasi mezzo, anche automatico, lo sfruttamento "
                   "economico di parte o di tutto il contenuto di questo Sito senza l’espresso consenso scritto di Umana.",
           "means": "it is also forbidden to transfer, copy, reproduce, transform, publish, distribute, store or extract by "
                   "any means, automatic ones included, or to exploit economically, part or all of the content of this site "
                   "without the express written consent of Umana",
           "at": "https://www.umana.it/condizioni-d-uso-del-sito/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[umana] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "it-IT,it;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def entries(xml):
    """[(id, url, lastmod)] of the jobs sitemap, advert addresses only."""
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        loc = html_mod.unescape(loc)
        parts = urllib.parse.urlsplit(loc)
        m = AD_PATH.match(parts.path)
        if parts.netloc == HOST and m:
            out.append((m.group(2), loc, lastmod or None))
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


def record(oid, url, lastmod, page):
    h1 = H1.search(page)
    title = text(h1.group(1)) if h1 else ""
    if not title:
        return None
    prov, area, body = PROVINCE.search(page), AREA.search(page), BODY.search(page)
    dates, branch = DATES.search(page), BRANCH.search(page)
    desc = text(body.group(1)) if body else ""
    return {
        "source": "umana", "country": "IT",
        "ledger_id": f"umana:{oid}", "id": oid, "url": url, "lastmod": lastmod,
        "title": title,
        "province": text(prov.group(3)) if prov else None,
        "region": prov.group(1) if prov and prov.group(1) != "tutte" else None,
        "area": text(area.group(1)) if area else None,
        "posted": dates.group(1) if dates else None,
        "closes": dates.group(2) if dates and dates.group(2) else None,
        "branch": text(branch.group(1)) if branch else None,
        "description_chars": len(desc),
    }


def cmd_discover(a):
    got, locs = read_sitemap()
    kept = [g for g in got if since_ok(g[2], a.since)]
    for oid, url, lastmod in kept:
        print(json.dumps({"source": "umana", "country": "IT", "ledger_id": f"umana:{oid}",
                          "id": oid, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"the jobs sitemap lists {len(got)} advert address(es) of {locs} <loc>; {len(kept)} kept"
         + (f" since {a.since}" if a.since else "") + ".")


def cmd_search(a):
    got, locs = read_sitemap()
    todo = [g for g in got if since_ok(g[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad = 0, 0, 0
    for oid, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(oid, url, lastmod, page)
        if rec is None:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"the sitemap lists {len(got)}; {len(todo)} asked" + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable title or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Umana's Italian job offers: the jobs sitemap, then each advert page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the jobs sitemap — address and lastmod, one request")
    d.add_argument("--since")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert page, filtered by --since on the lastmod or --limit")
    s.add_argument("--since")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
