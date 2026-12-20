#!/usr/bin/env python3
"""Simoon CV (`simoon-cv.com`) — a country page's own offers, a DECLARED SAMPLE: 200 of the total it states.

  simooncv.py jobs [--pays niger] [--limit N]

WHAT THE PAGE SERVES, AND WHAT IT DOES NOT

`/emplois/pays/<pays>` is a Next.js page whose server payload carries
`offresInitiales`, 200 offers, and `totalOffres` (711 for Niger on 2026-12-07
and 2026-12-08). The rest is fetched by the browser from `/api/`, and the
rules refuse `/api/` to every robot (bound 1): **it is never asked**.
`?page=2` serves the same 200 and `/2` is a 404 (2026-12-07, #1571). So this
adapter reads the 200 the page serves, and says so on every run, in every
record (`listing_scope`) and here.

**Which 200 is NOT established.** On 2026-12-08, 95 of the 200 carried no
publication date (`$undefined` in the payload), and the 105 dated ones were not
in date order (25 rises between consecutive dated offers): they are not «the
newest 200», and a daily run
does not see every new offer.

THE ADDRESS

The page links only some of its offers (20 of 200 on 2026-12-08), and an
address is never composed from a title. The site's own offer sitemaps
(`/sitemap-offres.xml`, six members, 29 944 addresses for every country on
2026-12-08) name each offer as `/emplois/offre/<slug>-<uuid>`: all 200 of
Niger's were there. They are read once a run, and an offer they do not name is
emitted with the country page as its `url` and counted.

EACH OFFER

Title, employer (`company`), place, contract, domain, publication date. The
description is a reference into another part of the payload and is neither
copied nor carried. No `Crawl-delay` is declared; 2 s are ours.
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

HOST = "simoon-cv.com"
ROOT = f"https://{HOST}"
SITEMAP = f"{ROOT}/sitemap-offres.xml"
PAYS = re.compile(r"^[a-z][a-z-]*$")
# The country code of each slug EXERCISED live; any other slug is read, with `country: null`,
# never a guessed code. Niger 2026-12-07 (#1571); Congo-Brazzaville 2026-12-08.
ISO = {"niger": "NE", "congo-brazzaville": "CG", "gabon": "GA", "burkina-faso": "BF",
       "guinee": "GN", "togo": "TG", "mali": "ML", "cameroun": "CM"}
PUSH = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")
OFFER_LOC = re.compile(r"^https://simoon-cv\.com/emplois/offre/[^/?#]*-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$")
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
UNDEFINED = "$undefined"
SERVED = 200          # what the page carries, measured 2026-12-07 and 2026-12-08

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1571: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every offer emitted. **SCOPE: a DECLARED
# SAMPLE — the 200 offers the country page serves of the N it states (711 for Niger); the
# rest is behind `Disallow: /api/` and never asked; which 200 is not established.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[simooncv] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    # Asked first, and refused even if the rules ever opened it: the rest of the list is
    # behind `/api/`, refused to every robot on 2026-12-07, and this adapter never goes there.
    if parts.path.startswith("/api/"):
        die(f"{url}: `/api/` — refused by the host's rules to every robot; never asked.", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml",
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def payload(page):
    """The page's server payload: every `self.__next_f.push([1,"…"])` string, decoded and joined."""
    out = []
    for c in PUSH.findall(page):
        try:
            out.append(json.loads('"' + c + '"'))
        except ValueError:
            return None
    return "".join(out)


def offers(page):
    """(offers, stated total) — `(None, None)` when the payload does not carry them."""
    p = payload(page)
    if not p:
        return None, None
    i = p.find('"offresInitiales":')
    if i < 0:
        return None, None
    try:
        arr, end = json.JSONDecoder().raw_decode(p, i + len('"offresInitiales":'))
    except ValueError:
        return None, None
    t = re.search(r'"totalOffres":(\d+)', p[end:end + 200])
    return (arr if isinstance(arr, list) else None), (int(t.group(1)) if t else None)


def value(v):
    return None if v in (None, "", UNDEFINED) else str(v).strip() or None


def addresses(sitemap_index):
    """{uuid: offer address} from the site's own offer sitemaps, and the members that failed."""
    code, idx = fetch(sitemap_index)
    if code != 200:
        return {}, [f"{sitemap_index}: HTTP {code}"]
    out, failed = {}, []
    for member in LOC.findall(idx):
        code, xml = fetch(member)
        if code != 200:
            failed.append(f"{member}: HTTP {code}")
            continue
        for loc in LOC.findall(xml):
            m = OFFER_LOC.match(loc)
            if m:
                out[m.group(1)] = loc
    return out, failed


def record(o, where, scope):
    oid = value(o.get("id"))
    title = value(o.get("title"))
    if not oid or not UUID.match(oid) or not title:
        return None
    return {
        "source": "simooncv", "country": None,
        "ledger_id": f"simooncv:{oid}", "id": oid,
        "url": where.get(oid),
        "title": title,
        "employer": value(o.get("company")),
        "location": value(o.get("location")),
        "contract": value(o.get("contractType")),
        "domain": value(o.get("domain")),
        "posted": value(o.get("publicationDate")),
        "listing_scope": scope,
    }


def cmd_jobs(a):
    if not PAYS.match(a.pays):
        die(f"--pays {a.pays!r}: the country slug as the site writes it (niger …).")
    page_url = f"{ROOT}/emplois/pays/{a.pays}"
    code, page = fetch(page_url)
    if code != 200:
        die(f"{page_url}: HTTP {code}.")
    items, stated = offers(page)
    if items is None:
        die(f"{page_url}: no `offresInitiales` in the page's payload — the page changed; "
            f"a misreading, not an empty board.", EXIT_PARTIAL)
    scope = (f"a DECLARED SAMPLE: the {len(items)} offers {page_url} serves of the {stated} it states; "
             f"the rest is behind `Disallow: /api/` and never asked; which {len(items)} is not established")
    where, failed = addresses(SITEMAP)
    seen, emitted, bad, unaddressed, undated = set(), 0, 0, 0, 0
    for o in items:
        rec = record(o, where, scope) if isinstance(o, dict) else None
        if rec is None:
            bad += 1
            continue
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        if not rec["url"]:
            rec["url"] = page_url
            unaddressed += 1
        if not rec["posted"]:
            undated += 1
        rec["country"] = ISO.get(a.pays)
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{len(items)} offer(s) served of {stated} the page states — **a declared sample: the rest is "
         f"behind `Disallow: /api/`, never asked, and which {len(items)} is not established**; "
         f"{len(seen)} distinct, {emitted} emitted, {bad} unreadable, {undated} without a date, "
         f"{unaddressed} not named by the site's sitemaps (the country page given as their url)"
         + (f"; sitemap reads FAILED: {'; '.join(failed)}" if failed else "") + ".")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or unaddressed or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Simoon CV offers from a country page — the 200 it serves, a declared sample.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the offers the country page serves, against the total it states")
    j.add_argument("--pays", default="niger")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
