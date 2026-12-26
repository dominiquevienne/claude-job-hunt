#!/usr/bin/env python3
"""Randstad Canada and Randstad Argentina — the agency's public job lists (#2906, #2953).

  randstad_bluex.py jobs --site ca|ar [--max-pages N] [--limit N]

THE LIST

Both sites run the same Randstad platform. The list (`www.randstad.ca/jobs/`,
`www.randstad.com.ar/trabajos/`) is server-rendered and **carries its own search result as data**:
`window.__ROUTE_DATA__ = {"searchResults": {"hits": {"total": N, "hits": [...]}}}`, an
Elasticsearch answer with 30 hits per page. Each hit's `_id` is the number that ends the ad's
link (`/jobs/<slug>_<city>_<_id>/`), and its `_source` holds the title (`JobInformation.Title`),
the contract (`JobInformation.JobType`), the place (`JobLocation.City`/`Region`) and the
creation date (`JobDates.DateCreated`). The page links its next page in a `seoPager` block as
`<path>page-N/`; the adapter follows only a page the current page links. No login, key or token.

Measured 2026-12-26 on one list page per site, the only pages fetched while building this
adapter: `randstad.ca` stated `hits.total` 3328 («3328 jobs found for you»), 30 hits, 30 ad
links whose numbers are exactly the 30 `_id`s; `randstad.com.ar` stated 383 («383 trabajos
encontrados para vos»), the same shape. **No adapter run was made against either host.**

AN AGENCY BOARD: the client employer is never named. `JobIdentity.CompanyName` and
`ClientInformation.ClientName` held a Randstad entity on all 60 hits measured («Randstad Canada»,
«Randstad Argentina», «Randstad Professionals»), so `employer` is null and `agency` carries it.

`url` is the ad link the list page itself carries, never one built from the slug. A hit whose
link is not on the page is counted as unread. No description is carried; an e-mail address or a
telephone number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): the page cap reached while a next page is still linked, a list page after the
first that did not answer 200, a hit with no title or no link on the page, or a walk that ended
with fewer ads than the total the site stated by more than one page (a list that moved under us
is normal by a few ads, not by a page). A first page with no `__ROUTE_DATA__` hit is a
misreading, never an empty board.

The rules (2026-12-25/26): both `robots.txt` open `/` to `*`, and refuse search parameters
(`/*search=`), filter segments (`/*/km-`, `/*/sa-`, …) and `/*/apply/`; the list path and its
`page-N/` pages are permitted with `certain: True`. No `Crawl-delay`: the 2 s are ours, and the
gate asks before every request. Terms: `no-clause` on both (see the cards).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

SITES = {
    "ca": {"host": "www.randstad.ca", "path": "/jobs/", "country": "CA",
           "lang": "en-CA,en;q=0.9,fr-CA;q=0.8", "name": "Randstad Canada"},
    "ar": {"host": "www.randstad.com.ar", "path": "/trabajos/", "country": "AR",
           "lang": "es-AR,es;q=0.9", "name": "Randstad Argentina"},
}
PAGE_CAP = 120          # randstad.ca stated 3328 ads at 30 a page on 2026-12-26: 111 pages
PER_PAGE = 30
ROUTE_KEY = "window.__ROUTE_DATA__ = "

# Argentina's plan has 7-digit numbers (#1829): a bare one is withheld on both sites.
PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d", seven=True)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every ad emitted.
# **SCOPE: every hit of every list page the walk reaches, up to --max-pages.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[randstad_bluex] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def fetch(url, lang="en;q=0.9"):
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    pace = _PACES.setdefault(host, Pace(host, own=2.0))
    pace.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": lang})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def route_data(html):
    """`window.__ROUTE_DATA__` → (stated total, hits), or (None, None) when it is not there."""
    i = (html or "").find(ROUTE_KEY)
    if i < 0:
        return None, None
    try:
        d, _ = json.JSONDecoder(strict=False).raw_decode(html, i + len(ROUTE_KEY))
        h = d["searchResults"]["hits"]
        total = h.get("total")
        if isinstance(total, dict):          # Elasticsearch 7 writes {"value": N, ...}
            total = total.get("value")
        return (total if isinstance(total, int) else None), list(h.get("hits") or [])
    except (ValueError, KeyError, TypeError, AttributeError):
        return None, None


def ad_links(html, path):
    """{number: link} for every ad the page links as `<path><slug>_<number>/`."""
    out = {}
    for link, num in re.findall(r'href="(' + re.escape(path) + r'[^"/?#]+_(\d+)/)"', html or ""):
        out.setdefault(num, link)
    return out


def links_page(html, path, n):
    return f'href="{path}page-{n}/"' in (html or "")


def page_url(site, n):
    s = SITES[site]
    return f"https://{s['host']}{s['path']}" + ("" if n == 1 else f"page-{n}/")


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def _txt(v):
    return re.sub(r"\s+", " ", str(v)).strip() if isinstance(v, (str, int)) and str(v).strip() else None


def record(hit, links, site):
    """One hit → a record, or None when it has no title or its link is not on the page."""
    s = SITES[site]
    src = hit.get("_source") or {}
    num = str(hit.get("_id") or "")
    info = src.get("JobInformation") or {}
    title = _txt(info.get("Title")) or _txt((src.get("BlueXJobData") or {}).get("Title"))
    if not title or not re.fullmatch(r"\d+", num) or num not in links:
        return None
    loc = src.get("JobLocation") or {}
    place = ", ".join(x for x in (_txt(loc.get("City")), _txt(loc.get("Region"))) if x) or None
    posted = _txt((src.get("JobDates") or {}).get("DateCreated"))
    return declare({
        "source": f"randstad-{site}",
        "country": s["country"],
        "ledger_id": f"randstad-{site}:{num}", "id": num,
        "url": f"https://{s['host']}{links[num]}",
        "title": scrub(title),
        # An agency board: the client is never named (60 of 60 hits on 2026-12-26).
        "employer": None, "employer_named": False,
        "agency": _txt((src.get("JobIdentity") or {}).get("CompanyName")) or s["name"],
        "location": place,
        "contract": _txt(info.get("JobType")),
        "posted": posted if posted and re.fullmatch(r"\d{4}-\d{2}-\d{2}", posted) else None,
        "published_by": s["name"],
    })


def cmd_jobs(a, get=None):
    site = a.site
    s = SITES[site]
    get = get or (lambda u: fetch(u, s["lang"]))
    cap = a.max_pages or PAGE_CAP
    seen, partial, stated, unread, emitted, n = set(), [], None, 0, 0, 1
    first_ids = None
    while True:
        url = page_url(site, n)
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"list page {n} answered {code}")
            break
        total, hits = route_data(body)
        if not hits:
            if n == 1:
                die(f"{url}: no hit in `window.__ROUTE_DATA__` from {len(body or '')} characters — a "
                    f"misreading, not an empty board.", EXIT_PARTIAL)
            partial.append(f"list page {n} carried no hit")
            break
        if stated is None:
            stated = total
        ids = {str(h.get("_id")) for h in hits}
        if first_ids is None:
            first_ids = ids
        elif ids == first_ids:
            # A page past the end that serves page 1 again (the Swiss site does) is not new ads.
            note(f"page {n} repeats page 1: the walk stops there.")
            break
        links = ad_links(body, s["path"])
        for h in hits:
            num = str(h.get("_id"))
            if num in seen:
                continue
            seen.add(num)
            r = record(h, links, site)
            if r is None:
                unread += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            break
        if not links_page(body, s["path"], n + 1):
            break
        if n >= cap:
            partial.append(f"page cap {cap} reached with page {n + 1} still linked")
            break
        n += 1
    if unread:
        partial.append(f"{unread} hit(s) with no title or no link on the page")
    walked_all = not a.limit and not partial
    if walked_all and isinstance(stated, int) and stated - len(seen) > PER_PAGE:
        partial.append(f"{len(seen)} ads read against {stated} stated")
    note(f"{emitted} ad(s) emitted from {s['host']}. {len(seen)} read on {n} list page(s), "
         f"against {stated if stated is not None else 'no'} stated by the site.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Randstad Canada / Argentina: the public job list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every ad on the public list")
    j.add_argument("--site", required=True, choices=sorted(SITES))
    j.add_argument("--max-pages", type=int, help=f"a safety budget (default {PAGE_CAP})")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
