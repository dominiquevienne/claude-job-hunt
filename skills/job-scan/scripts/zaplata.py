#!/usr/bin/env python3
"""Zaplata (`www.zaplata.bg`) — Bulgaria's second national generalist (since 2004), read on its category lists, each against its own count.

  zaplata.py list [--limit N]

EVERY CATEGORY COUNTS ITSELF; THE SEARCH IS REFUSED

The rules refuse `/search/` (and `/printadvert/`) to everyone, so the search
is never used. The category lists the rules declare in
`sitemaps/sitemap-categories.xml` (36 categories and 6 IT tags on 2026-12-07)
are served whole, 20 cards a page, `?page=N` while the page links the next,
and each states its own total in an `AggregateOffer` (`offerCount` 387 for
«Производство» at 15:45 UTC). An advert's address carries its category
(`/<category>/<city>/<id>/<slug>/`), so the categories partition the board;
the IT tags are subsets, read for their own witness and deduplicated.

THE WITNESS, TWO OF THEM: each list's `offerCount` against the distinct
adverts it yielded (lists that part are named), and the advert sitemap
(`sitemaps/sitemap-ads-1.xml`, 1 642 addresses that minute) against the
distinct adverts read across all lists.

THE RECORD, FROM THE CARD: the advert id, title, address, employer and its
board page, city, the salary as written («от 1150 до 1250 € бруто»), the
category, the card's age («днес»). The card carries no contact; the advert
page is not fetched. Every request goes through `_gated` (#1607). No
`Crawl-delay` is written: one request a second is ours.

Measured for #1483 (opened under #1364), 2026-12-07 15:40–15:58 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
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

HOST = "www.zaplata.bg"
BASE = "https://www.zaplata.bg"
CATEGORIES = BASE + "/sitemaps/sitemap-categories.xml"
ADS = BASE + "/sitemaps/sitemap-ads-1.xml"
LOC_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")
ITEM_RE = re.compile(r'<item data-page="\d+">(.*?)</item>', re.S)
AD_RE = re.compile(r"https://www\.zaplata\.bg/([a-z0-9-]+)/([a-z0-9-]+)/(\d+)/[a-z0-9-]*/?")
OFFERS_RE = re.compile(r'"offerCount"\s*:\s*"?(\d+)"?')

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards
# of the run of 2026-12-07 15:55 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zaplata] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml;q=0.9", "Accept-Language": "bg,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def cards(body):
    out = []
    for it in ITEM_RE.findall(body or ""):
        t = re.search(r'<div class="title"[^>]*>\s*<a href="([^"]+)">(.*?)</a>', it, re.S)
        m = AD_RE.match(t.group(1)) if t else None
        if not m:
            continue
        comp = re.search(r'<div class="company">\s*<a href="([^"]+)">(.*?)</a>', it, re.S)
        city = re.search(r'<div class="city">(.*?)</div>', it, re.S)
        sal = re.search(r'<div class="salary">(.*?)</div>', it, re.S)
        place, _, age = (text(city.group(1)) or "").partition(" / ") if city else ("", "", "")
        ident = m.group(3)
        out.append({
            "source": "zaplata", "country": "BG", "ledger_id": f"zaplata:{ident}", "id": ident,
            "url": t.group(1),
            "title": text(t.group(2)),
            "employer": text(comp.group(2)) if comp else None,
            "employer_url": comp.group(1) if comp else None,
            "place": place or None,
            "age": age or None,
            "salary": text(sal.group(1)) if sal else None,
            "category": m.group(1),
        })
    return out


END404 = []


def walk(url):
    """(cards, stated offerCount, pages read) for one category list."""
    got, stated, page = [], None, 1
    while True:
        u = url if page == 1 else f"{url}?page={page}"
        code, body = get(u)
        if code == 404 and page > 1:
            # the last page can link one page past its end, which answers 404 (`/it/?page=4`, 2026-12-07)
            END404.append(u)
            break
        if code != 200:
            die(f"{u}: HTTP {code}", EXIT_PARTIAL)
        if page == 1:
            m = OFFERS_RE.search(body)
            stated = int(m.group(1)) if m else None
        found = cards(body)
        if not found:
            break
        got += found
        if f"?page={page + 1}" not in body:
            break
        page += 1
    return got, stated, page


def th(n):
    return f"{n:,}".replace(",", " ")


def cmd_list(a):
    code, xml = get(CATEGORIES)
    if code != 200:
        die(f"{CATEGORIES}: HTTP {code}")
    lists = [u for u in dict.fromkeys(LOC_RE.findall(xml)) if re.fullmatch(r"https://www\.zaplata\.bg/[a-z0-9-]+/", u)]
    if not lists:
        die(f"{CATEGORIES}: HTTP 200 and no category — the sitemap changed shape.", EXIT_PARTIAL)
    rows, seen, parted, pages = [], set(), [], 0
    for url in lists:
        got, stated, n = walk(url)
        pages += n
        ids = {c["id"] for c in got}
        if stated is not None and stated != len(ids):
            parted.append(f"{url.rsplit('/', 2)[1]} {len(ids)}/{stated}")
        for c in got:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(lists)} list(s) over {pages} page(s); **{th(len(rows))} distinct advert(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if END404:
        note(f"{len(END404)} list(s) linked one page past their end, which answered 404 — taken as the end: " + ", ".join(END404[:5]) + ".")
    if parted:
        note(f"{len(parted)} list(s) whose own offerCount parts from what they yielded: " + ", ".join(parted[:10]) + ".")
    else:
        note("every list yielded exactly its own offerCount.")
    code, ads = get(ADS)
    if code == 200:
        listed = {m.group(3) for m in AD_RE.finditer(ads)}
        note(f"the advert sitemap lists {th(len(listed))}; {th(len(listed & seen))} of them read, "
             f"{th(len(seen - listed))} read and not in it, {th(len(listed - seen))} in it and not read.")


def main():
    p = argparse.ArgumentParser(description="Zaplata — the category lists the rules declare, each against its own offerCount; the advert sitemap as second witness. /search/ is refused and never used.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every advert, category by category")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
