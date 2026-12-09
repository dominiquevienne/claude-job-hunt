#!/usr/bin/env python3
"""Hanploi (France) — the jobs board for disabled workers, through the results route its own root links.

  hanploi.py jobs [--limit N]

WHICH HOST, AND WHY

`www.hanploi.com/offers/search` states «**776** Offre(s) proposée(s)» and shows
sixteen offers; its pager writes `?page=2` … `?page=49` and **the host ignores
it** — 49 pages, the same 16 ids 49 times, with or without the session cookie
(2026-12-08). Its form's own route, `GET /offers/search/results` with the form's
own fields at their defaults (`offer_search[full_text]` empty; `graduation`,
`experience`, `company_id`, `region` = `all`), answers **HTTP 500** on www.

The root links the same route on **`hanploi.thransition.com`** (the platform's
host, named in the root's own markup), and there it pages: «776 Offre(s)
proposée(s)», page 2 differs from page 1, page 49 carries the last 8
(48 × 16 + 8 = 776) — 2026-12-08. That host's rules are the same untouched
Rails default (98 B, no group, no refusal). `jobs` reads that route with the
form's defaults, page by page, against the stated total.

EACH CARD

`<div id="offer_item_<id>">`: `.offer_title`, `.offer_company`,
`.offer_localisation`, `.offer_date` (dd/mm/yyyy), and the kind of offer written
as the icon's tooltip («Offre site recruteur», «Offre inclusiv+»). The record's
`url` is `/offers/search/<id>`. No free text is carried, so no contact can be.

No `Crawl-delay` exists to read; 2 s are ours.

WHY A FULL RUN IS SHORT, AND WHY IT IS NOT OURS TO FIX

Measured 2026-12-08 13:34:51–13:36:30Z, all 50 pages read once: 784 slots served, 729 distinct
ids, 53 served more than once, so about 55 offers never served by any page. **Every repeat sits
on a page boundary, and has the same date as its neighbours.** The server sorts by date only
and pages by offset; offers sharing a date have no tie-breaker, so each page's query may order a
tie differently and an offer can fall on both sides of a boundary while its neighbour falls on
neither. Pages fetched twice came back identical, so it is not request-to-request noise. The form
has no sort field and its selects serve only «all», so there is nothing to partition on without
inventing values. The run exits 6, counts the repeats and names this cause (#1130).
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "hanploi.thransition.com"
RESULTS = f"https://{HOST}/offers/search/results"
DETAIL = f"https://{HOST}/offers/search/{{}}"
# the page's own search form, every field at its own default — «all offers»
FORM = [("offer_search[full_text]", ""), ("offer_search[graduation]", "all"), ("offer_search[experience]", "all"),
        ("offer_search[company_id]", "all"), ("offer_search[region]", "all")]
PAGE_SIZE = 16                       # what the site's own pager steps by
TOTAL = re.compile(r"(\d[\d\s.]*)\s*Offre\(s\) propos")
CARD_SPLIT = re.compile(r'<div id="offer_item_(\d+)" class="offer_list_item_container">')
TITLE = re.compile(r'(?s)<div class="offer_title">(.*?)</div>')
COMPANY = re.compile(r'(?s)<div class="offer_company">(.*?)</div>')
PLACE = re.compile(r'(?s)<div class="offer_localisation">(.*?)</div>')
DATE = re.compile(r'<div class="offer_date">\s*(\d{2})/(\d{2})/(\d{4})\s*</div>')
KIND = re.compile(r'class="svg_icon_list[^"]*"[^>]*title="([^"]+)"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1130: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hanploi] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    q = urllib.parse.urlencode(FORM + ([("page", str(n))] if n > 1 else []))
    return f"{RESULTS}?{q}"


def cards(page):
    """[(id, record or None)] for each offer card of a results page."""
    out = []
    bits = CARD_SPLIT.split(page)
    for i in range(1, len(bits) - 1, 2):
        oid, body = bits[i], bits[i + 1]
        title = TITLE.search(body)
        if not title or not text(title.group(1)):
            out.append((oid, None))
            continue
        company, place, date, kind = COMPANY.search(body), PLACE.search(body), DATE.search(body), KIND.search(body)
        out.append((oid, {
            "source": "hanploi", "country": "FR",
            "ledger_id": f"hanploi:{oid}", "id": oid, "url": DETAIL.format(oid),
            "title": text(title.group(1)),
            "employer": (text(company.group(1)) or None) if company else None,
            "location": (text(place.group(1)) or None) if place else None,
            "posted": f"{date.group(3)}-{date.group(2)}-{date.group(1)}" if date else None,
            "kind": html_mod.unescape(kind.group(1)) if kind else None,
        }))
    return out


def cmd_jobs(a):
    seen, emitted, bad, repeated, pages, total, failed, n = set(), 0, 0, 0, 0, None, None, 1
    while True:
        url = page_url(n)
        code, page = fetch(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if total is None:
            t = TOTAL.search(text(page))
            if not t:
                die(f"{url}: no «N Offre(s) proposée(s)» — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
            total = int(re.sub(r"\D", "", t.group(1)))
        pages += 1
        got = cards(page)
        if not got:
            failed = f"page {n}: no card"
            break
        new = 0
        for oid, rec in got:
            if rec is None:
                bad += 1
                continue
            if oid in seen:
                repeated += 1
                continue
            seen.add(oid)
            new += 1
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if n > 1 and not new:
            failed = f"page {n}: nothing new — the pager is being ignored"
            break
        if n * PAGE_SIZE >= total or (a.limit and emitted >= a.limit):
            break
        n += 1
    short = (total or 0) - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read; the list states {total}; {len(seen)} distinct, {emitted} emitted, "
         f"{repeated} repeated across pages, {bad} card(s) unreadable" + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the list states.**" if short > 0 else ".")
         + (" The repeats are the host's ordering (#1130): it sorts by date only and pages by offset, so offers "
            "sharing a date can be served on both sides of a page boundary while a neighbour is served on neither."
            if repeated and short > 0 else ""))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Hanploi's job offers, through the platform's own paged results route.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the results state, page by page, against their total")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
