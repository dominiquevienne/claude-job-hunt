#!/usr/bin/env python3
"""Eurofirms Spain (`jobs.eurofirms.com`) — the staffing network's own job host: its offers sitemap, then each advert's JobPosting.

  eurofirms.py discover [--since YYYY-MM-DD]
  eurofirms.py search   [--since YYYY-MM-DD] [--limit N] [--no-site-total]

WHY THIS HOST AND NOT `www.eurofirms.com` (#1025)

The corporate site, `www.eurofirms.es` and `www.eurofirms.com`, fails our
client's TLS verification: on 2026-12-18 `openssl s_client -showcerts`
showed the server sends only its own certificate (`CN=*.eurofirms.com`)
without the DigiCert intermediate that signs it («Verify return code: 21»).
A browser fetches the missing link itself; this client never does, and
verification is never weakened. **The offers are not there anyway**: «Encuentra
trabajo» leads to `jobs.eurofirms.com`, another host whose chain is whole.

THE ROUTE

`robots.txt` (64 B, 2026-12-18): `User-agent: *`, no `Disallow`, and
`Sitemap: https://jobs.eurofirms.com/sitemap.xml` — an index of 15 files, five
per locale (`es-ES`, `ca-ES`, `pt-PT`). **Only `sitemap_es-ES_offers.xml` is
read**: 1 356 `<loc>`, 1 356 distinct, `/es/es/<town>/<slug>-<NNN>-<NNNNNN>`,
each with its own `<lastmod>`, so `--since` filters before any advert is read.
The `ca-ES` file is the same offers in Catalan; `pt-PT` is Portugal, not
exercised here.

THE ADVERT

`/es/es/<town>/<slug>-<id>`, ~105 KB, with a JSON-LD JobPosting: title,
`datePosted`, `validThrough`, `hiringOrganization` («EUROFIRMS GROUP» — the
agency, never the client firm), place, region, `addressCountry: ES`,
`employmentType`, `workHours`, and `identifier.value`, **the same `NNN-NNNNNN`
as the address** (office, then number). The description is never copied:
only its length.

THE SECOND SOURCE

`/es/es/buscador-Ofertas-Empleo` states «N resultados»; on 2026-12-18 it said
1 373 against 1 356 in the sitemap, the same minute. `search` prints both.
Over plain HTTP that page is read for its count only.

No `Crawl-delay` is written; 2 s are ours. Terms: `personal-use`, read on the
group's «Aviso legal» on 2026-12-12 (the card quotes them).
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

HOST = "jobs.eurofirms.com"
OFFERS = f"https://{HOST}/sitemap_es-ES_offers.xml"
LISTING = f"https://{HOST}/es/es/buscador-Ofertas-Empleo"
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
AD_PATH = re.compile(r"^/es/es/[a-z0-9-]+/[a-z0-9-]+-(\d{3}-\d{6})$")
# «1373 resultados» — a Spanish thousands dot is allowed
SITE_COUNT_RE = re.compile(r"(\d{1,3}(?:\.\d{3})+|\d+)\s+resultados", re.I)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1089: what a `search` run must produce to count as working — measured LIVE on 2026-12-18
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[eurofirms] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "es-ES,es;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def entries(xml):
    """[(id, url, lastmod)] of the advert addresses in one offers sitemap, first seen wins."""
    out, seen = [], set()
    for loc, lastmod in URL_RE.findall(xml or ""):
        parts = urllib.parse.urlsplit(html_mod.unescape(loc))
        m = AD_PATH.match(parts.path)
        if parts.netloc == HOST and m and not parts.query and m.group(1) not in seen:
            seen.add(m.group(1))
            out.append((m.group(1), f"https://{HOST}{parts.path}", lastmod or None))
    return out


def read_offers():
    code, xml = fetch(OFFERS)
    if code != 200:
        die(f"{OFFERS}: HTTP {code}.")
    rows = entries(xml)
    if not rows:
        die(f"{OFFERS}: no address of the shape /es/es/<town>/<slug>-NNN-NNNNNN — the sitemap changed; "
            f"a misreading, not an empty board.", EXIT_PARTIAL)
    return rows


def since_ok(lastmod, since):
    return not since or (lastmod or "")[:10] >= since


def text(markup):
    markup = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", markup or "")
    markup = re.sub(r"(?s)<[^>]+>", " ", markup)
    return re.sub(r"\s+", " ", html_mod.unescape(markup)).strip()


def site_count(page):
    m = SITE_COUNT_RE.search(text(page))
    return int(m.group(1).replace(".", "")) if m else None


def record(i, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    ident = one(jp.get("identifier"))
    return {
        "source": "eurofirms", "country": (addr.get("addressCountry") or "ES").strip().upper() or "ES",
        "ledger_id": f"eurofirms:{i}", "id": i, "url": url, "lastmod": lastmod,
        "title": html_mod.unescape(jp.get("title") or "").strip() or None,
        "employer": one(jp.get("hiringOrganization")).get("name") or None,
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType") or None,
        "hours": (jp.get("workHours") or "").strip() or None,
        "reference": (ident.get("value") or None) if isinstance(ident, dict) else None,
        "description_chars": len(text(jp.get("description"))),
    }


def cmd_discover(a):
    rows = read_offers()
    kept = [r for r in rows if since_ok(r[2], a.since)]
    for i, url, lastmod in kept:
        print(json.dumps({"source": "eurofirms", "country": "ES", "ledger_id": f"eurofirms:{i}",
                          "id": i, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"{len(rows)} distinct advert address(es) in {OFFERS}, {len(kept)} kept"
         + (f" since {a.since}" if a.since else "") + ".")


def cmd_search(a):
    rows = read_offers()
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
    note(f"{len(rows)} listed in the offers sitemap, {len(todo)} asked"
         + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if not a.no_site_total:
        code, page = fetch(LISTING)
        stated = site_count(page) if code == 200 else None
        if stated is None:
            note(f"{LISTING} states no count this run (HTTP {code}) — no second source.")
        else:
            gap = stated - len(rows)
            note(f"{len(rows)} in the sitemap, the site states {stated} resultados — "
                 + ("equal." if gap == 0 else f"{abs(gap)} {'more on the site' if gap > 0 else 'more in the sitemap'}; two views of one store."))
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Eurofirms Spain: the job host's offers sitemap, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the offers sitemap — address and the advert's lastmod (1 request)")
    d.add_argument("--since")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting (~105 KB a page), filtered by --since / --limit")
    s.add_argument("--since")
    s.add_argument("--limit", type=int)
    s.add_argument("--no-site-total", action="store_true", help="skip the listing's stated count")
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
