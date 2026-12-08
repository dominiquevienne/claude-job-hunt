#!/usr/bin/env python3
"""Manfred (`www.getmanfred.com`) — Spanish tech and product offers, salary shown.

  manfred.py sitemap [--limit N]
  manfred.py jobs    [--limit N]
  manfred.py ad      --url <offer URL>

THE ENUMERATOR IS DECLARED, AND ON 2026-12-07 IT HELD ONLY LIVE OFFERS

`robots.txt` declares `sitemap-offers.xml`. On 2026-10-02 it carried 1 661
`<loc>` across six years of `lastmod` (2021 -> 2026), an archive as much as an
index (#969). **On 2026-12-07 it carried 24**, every `lastmod` in 2026, the
newest that same day. The site pruned it. Nothing here relies on that: the
sweep reads each offer's OWN status, because a sitemap records that a page
exists, never that its offer is open — and the next reading may be an archive
again.

THE STATUS IS ON THE OFFER PAGE, AND IT IS THE ONLY THING THAT DECIDES

Every offer page carries `__NEXT_DATA__` with `props.pageProps.offer`, whose
`status` read `ACTIVE` (and `active: true`) on the offers measured. **`jobs`
emits an offer only when `status == "ACTIVE"`**; any other status is counted by
name on stderr and never emitted as an opening. A page without that object is a
misreading here, not a closed offer: it is counted as unreadable, and a sweep
that reads none exits 2.

THE SALARY IS READ, NOT PRESUMED

The board's reason to exist in this repository is that its offers show a salary
— «la donnée qui manque presque partout ailleurs en Espagne». It is read from
the page's `JobPosting.baseSalary` (`minValue`, `maxValue`, `unitText`,
`currency`), measured 2026-12-07 on two offers of two employers: `37000-42000
YEAR` and `70000-100000 YEAR`, currency `€`. An offer without it says
`salary_stated: false`; no figure is ever invented.

WHAT IS NEVER CARRIED

The recruiters' contacts. The record is an allow-list of offer fields; the
description is counted (`description_chars`), not copied.

The host declares no `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import locs as sitemap_locs
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

BASE = "https://www.getmanfred.com"
SITEMAP = BASE + "/sitemap-offers.xml"
# `/ofertas-empleo/<id>/<slug>`: every `<loc>` of the sitemap on 2026-10-02 and 2026-12-07.
OFFER_RE = re.compile(r"^/ofertas-empleo/(\d+)/([^/?#]+)/?$")
NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
OPEN = "ACTIVE"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #969: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[manfred] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host declares no `Crawl-delay`; this spacing is ours, and declared as ours.
_PACE = Pace("www.getmanfred.com", own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    })
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def split_offer(url):
    """(id, slug) for an offer address on this host, or None."""
    p = urllib.parse.urlsplit(url)
    if p.netloc and p.netloc != "www.getmanfred.com":
        return None
    m = OFFER_RE.match(p.path)
    return (m.group(1), m.group(2)) if m else None


def sitemap_offers():
    """[(id, slug, url, lastmod)] from the declared offers sitemap, in its order."""
    code, body = get(SITEMAP)
    if code == 404:
        die(f"{SITEMAP}: HTTP 404 — the declared offers sitemap is gone", EXIT_GONE)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    urls = sitemap_locs(body)
    if not urls:
        die(f"{SITEMAP}: {len(body)} characters and no `<loc>`. **A reading that failed, "
            f"not an empty board** — a sitemap with no URLs does not exist.", EXIT_PARTIAL)
    lastmod = dict(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>\s*<lastmod>\s*([^<\s]+)\s*</lastmod>", body))
    out, seen, odd = [], set(), 0
    for u in urls:
        got = split_offer(u)
        if got is None:
            odd += 1
            continue
        if got[0] in seen:
            continue
        seen.add(got[0])
        out.append((got[0], got[1], u, lastmod.get(u)))
    note(f"{len(urls)} `<loc>` in {SITEMAP}; {len(out)} distinct offer(s), {odd} not of the "
         f"offer shape. **A sitemap entry is an address, not an open offer** — `jobs` reads "
         f"each page's own status.")
    return out


def offer_of(page):
    """`props.pageProps.offer` of an offer page, or None."""
    m = NEXT_DATA.search(page or "")
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
    except ValueError:
        return None
    o = (((d.get("props") or {}).get("pageProps") or {}).get("offer"))
    return o if isinstance(o, dict) else None


def cities(offer, posting):
    """The cities of the offer, in order, without repeats.

    Read first from the offer's own `locationsSummary` (`trimmedCities` + `extraCities`):
    on 2026-12-07 the JobPosting's `addressLocality` was EMPTY on the offers measured,
    which are `TELECOMMUTE`, while the summary named the city where there was one.
    """
    ls = offer.get("locationsSummary") if isinstance(offer.get("locationsSummary"), dict) else {}
    found = [c for k in ("trimmedCities", "extraCities") for c in (ls.get(k) or []) if isinstance(c, str)]
    locs = posting.get("jobLocation") or []
    if isinstance(locs, dict):
        locs = [locs]
    for loc in locs:
        addr = (loc.get("address") or {}) if isinstance(loc, dict) else {}
        c = addr.get("addressLocality") if isinstance(addr, dict) else None
        if isinstance(c, str):
            found.append(c)
    out = []
    for c in found:
        c = c.strip()
        if c and c not in out:
            out.append(c)
    return out


def record(ident, slug, url, page):
    """The emitted record, or (None, why) when the page cannot be read as an offer."""
    o = offer_of(page)
    if o is None:
        return None, "no `__NEXT_DATA__` offer object"
    found = postings(page)
    jp = found[0] if found else {}
    bs = jp.get("baseSalary") if isinstance(jp.get("baseSalary"), dict) else {}
    val = bs.get("value") if isinstance(bs.get("value"), dict) else {}
    lo, hi = val.get("minValue"), val.get("maxValue")
    org = jp.get("hiringOrganization") if isinstance(jp.get("hiringOrganization"), dict) else {}
    return {
        "source": "manfred", "country": "ES",
        "ledger_id": f"manfred:{ident}", "id": ident, "url": url, "slug": slug,
        "title": o.get("title") or jp.get("title"),
        "company": o.get("company") or org.get("name"),
        "status": o.get("status"),
        "cities": cities(o, jp),
        "location_type": jp.get("jobLocationType"),
        "remote_percent": o.get("remote") if isinstance(o.get("remote"), (int, float)) else None,
        "salary_stated": bool(lo or hi),
        "salary_min": lo, "salary_max": hi,
        "salary_unit": val.get("unitText") if (lo or hi) else None,
        "salary_currency": bs.get("currency") if (lo or hi) else None,
        "employment_type": jp.get("employmentType"),
        "posted": jp.get("datePosted"),
        "updated": o.get("updatedAt"),
        "description_chars": len(jp.get("description") or ""),
    }, None


def cmd_sitemap(a):
    rows = sitemap_offers()
    for ident, slug, url, lm in rows[: a.limit] if a.limit else rows:
        print(json.dumps({"source": "manfred", "country": "ES", "ledger_id": f"manfred:{ident}",
                          "id": ident, "url": url, "slug": slug, "lastmod": lm},
                         ensure_ascii=False))


def cmd_jobs(a):
    rows = sitemap_offers()
    todo = rows[: a.limit] if a.limit else rows
    statuses, unreadable, gone, emitted = collections.Counter(), [], 0, 0
    for ident, slug, url, _lm in todo:
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            unreadable.append((ident, f"HTTP {code}"))
            continue
        rec, why = record(ident, slug, url, page)
        if rec is None:
            unreadable.append((ident, why))
            continue
        statuses[rec["status"]] += 1
        if rec["status"] != OPEN:
            continue
        emitted += 1
        print(json.dumps(rec, ensure_ascii=False))
    note(f"{len(todo)} of {len(rows)} sitemap offer(s) read: {emitted} emitted with status "
         f"{OPEN}; statuses {dict(statuses)}; {gone} gone (404/410); {len(unreadable)} unreadable"
         + (": " + "; ".join(f"{i} ({w})" for i, w in unreadable[:5]) if unreadable else "")
         + ". **No running total is stated by this site**, so nothing external checks these figures.")
    if unreadable and not emitted:
        sys.exit(EXIT_BROKEN)
    if unreadable:
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    got = split_offer(a.url)
    if got is None:
        die(f"{a.url}: not an offer address — expected {BASE}/ofertas-empleo/<id>/<slug>")
    code, page = get(a.url)
    if code in (404, 410):
        die(f"{a.url}: HTTP {code}", EXIT_GONE)
    if code != 200:
        die(f"{a.url}: HTTP {code}. **A readable body is not an answer.**")
    rec, why = record(got[0], got[1], a.url, page)
    if rec is None:
        die(f"{a.url}: {why} — a misreading here, not a closed offer.")
    if rec["status"] != OPEN:
        note(f"status {rec['status']!r}: **this offer is not open**; emitted so the ledger can say so.")
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description="Spanish tech and product offers from Manfred, through the sitemap it "
                    "declares and each offer's own status.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sitemap", help="offer addresses, one request — never a status")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_sitemap)
    j = sub.add_parser("jobs", help="each sitemap offer read, only ACTIVE ones emitted")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one offer, with its status")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
