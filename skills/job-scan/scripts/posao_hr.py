#!/usr/bin/env python3
"""posao.hr (`www.posao.hr`) — a Croatian generalist board, server-rendered, read on its own list to the page count its title states.

  posao_hr.py list [--limit N]

THE LIST COUNTS ITS PAGES, NOT ITS ADS

`/poslovi/` is titled «Search results (1/192)» (2026-12-07 17:30 UTC) and
`/poslovi/stranica/N/` serves the following pages, 15 cards each; the first
page also carries the featured blocks (270 distinct ads on page one). The
rules refuse `/poslovi/*/` — the facets — and re-allow `/poslovi/stranica/*`:
the pages are open, the facets never asked. No count of ads is stated
anywhere; the title's «(n/N)» is.

THE WITNESS: the pages walked against the N the title states, and the
distinct ad ids read across them (the featured ads repeat and count once).
The sitemap `sitemaps-main.xml.gz` (5 233 addresses on 2026-08-31) is not
walked: the list carries the record.

THE RECORD, FROM THE CARD: the ad id (`/oglasi/<slug>/<id>/`), title,
address, employer, place, the expiry as written («Expires in 31 days»).
The card carries no contact; the ad page is not fetched. Requests go
through `_gated` (#1607), one a second.

Measured for #1445 (opened under #1372), 2026-12-07 17:25–17:40 UTC.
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

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.posao.hr"
BASE = "https://www.posao.hr"
LIST = BASE + "/poslovi/"
PAGE = BASE + "/poslovi/stranica/{page}/"
CARD_RE = re.compile(r'<a href="(https://www\.posao\.hr/oglasi/[^"/]+/(\d+)/)"[^>]*>(.*?)</a>', re.S)
PAGES_RE = re.compile(r"<title>[^<]*\((\d+)/(\d+)\)")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards of
# the run of 2026-12-07 17:40 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


REFUSED = {"board": "posao-hr", "host": "www.posao.hr", "by": "terms", "clause": "article 10",
           "says": "All users (registered or unregistered) are prohibited from using automated means of data processing "
                   "(so-called data or web scraping, which includes any data extraction system, such as spiders, "
                   "robots, harvesting bots, crawlers and others) without the prior written approval of the Company "
                   "for: (i) collecting any user job advertisements from the Website, and/or (ii) collecting any other "
                   "content on the Website, and/or (iii) unauthorized downloading and/or publication of user "
                   "advertisements from the Website on other websites. If any user violates this obligation, the "
                   "Company is authorized to demand a contractual penalty in the amount of EUR 5,000 against that user, "
                   "and regardless of this, the Company is authorized to claim the full amount of damages due to the "
                   "termination of an existing contract or if a new contract has not been concluded due to the "
                   "violation.",
           "held": "the publisher sets a penalty of 5 000 euros against the user, and this plugin keeps the board off while its "
                   "maintainer decides what to do about it",
           "at": "https://www.posao.hr/terms-of-use/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[posao_hr] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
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
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "hr,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def field(card, cls):
    # the class sits anywhere in the attribute: «title» on page one, «normal_title title» from
    # page 16, «res_date_time_comp location» and «location res_date_time_comp» (2026-12-07)
    m = re.search(r'<div class="[^"]*\b' + cls + r'\b[^"]*">(.*?)</div>', card, re.S)
    return text(m.group(1)) if m else None


def cards(body):
    out = []
    for url, ident, c in CARD_RE.findall(body or ""):
        title = field(c, "title")
        if not title:
            continue
        out.append({
            "source": "posao_hr", "country": "HR", "ledger_id": f"posao_hr:{ident}", "id": ident,
            "url": url,
            "title": title,
            "employer": field(c, "employer"),
            "place": field(c, "location"),
            "expires": field(c, "deadline"),
        })
    return out


def cmd_list(a):
    rows, seen, raw, page, stated = [], set(), 0, 1, None
    while True:
        url = LIST if page == 1 else PAGE.format(page=page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            m = PAGES_RE.search(body)
            stated = int(m.group(2)) if m else None
        found = cards(body)
        if not found:
            if page == 1:
                die(f"{url}: HTTP 200 and no ad card — the page changed shape.", EXIT_PARTIAL)
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
        if page >= (stated or 1):
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} card(s) over {page} page(s); **{len(rows)} distinct ad id(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is None:
        note("the title states no «(n/N)» this run — no witness.")
    elif page == stated:
        note(f"{page} page(s) walked, the title states {stated} — equal (no count of ads is stated).")
    else:
        note(f"{page} page(s) walked, the title states {stated} — the walk stopped at a page without cards.")


def main():
    p = argparse.ArgumentParser(description="posao.hr — /poslovi/ and /poslovi/stranica/N/ to the page count its title states; the facets are refused and never asked.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every ad on the list")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
