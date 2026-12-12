#!/usr/bin/env python3
"""MojeDelo (`www.mojedelo.com`) — Slovenia's largest private job board (Styria digital marketplaces), read on the search API its own search page calls, page after page, against the total that API states.

  mojedelo.py list [--limit N] [--max-pages N]

THE LIST: `GET https://api.mojedelo.com/job-ads-search?pageSize=20&startFrom=N` —
the call `/iskanje-zaposlitve` makes itself (read in the bundle, then seen in a
tab, 2026-12-08). It answers `data.items` (20 a page) and `data.total` (3 379 on
2026-12-08 12:10 UTC). The walk follows `startFrom` until a page brings no new
advert or `total` is reached.

THE HEADERS: the API answers 400 «Tenant header missing» without `tenantId`,
`channelId` and `languageId`. The app takes them from its public configuration
`api.mojedelo.com/uploaded-files/config/www.mojedelo.com/jb.globals.js`
(`window.globalsConfig.appConfig`), served to every visitor. They are routing
identifiers, not keys; **they are re-read from that file on every run, never
written here.** A reCAPTCHA badge sits on the search page; the bundle reads a
`recaptchaToken` before the call but never sends it, and no token is ever
produced or sent here.

THE ADDRESS IS NOT COMPOSED (pilot's decision, 2026-12-08, #1435): an item
carries no address. The page builds `/oglas/<slug>/<id>`, the slug produced from
the title by the `slugify` library of its vendor chunk (`{lower, strict}`, traced
on 2026-12-08). But over HTTP the site serves the same 5 323-byte shell on every
path with no `/oglas/` link — the links only exist after the JavaScript has run
— so a composed address could never be checked against what the site serves on
a given day, and an SPA answers 200 to any path. **`url` is therefore the search
page; the advert is found there by its title and employer.** Do not «repair»
this by composing the slug.

THE WITNESS: `data.total`, compared with the distinct adverts read.

THE RECORD: id, board number (`jbqId`), title, employer (or the anonymised
name), town, region, country, categories, start date, work modes, ad type.
**Never emitted**: `adSummary` (free text a poster may fill with a contact). No
advert page is opened, no contact is read. Rules: `/job-ads-search` and the
config file are open, certain. Requests go through `_gated` (#1607). Two seconds
between requests.

Measured for #1435, 2026-12-08 12:08–12:10 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "api.mojedelo.com"
CONFIG = "https://api.mojedelo.com/uploaded-files/config/www.mojedelo.com/jb.globals.js"
LIST = "https://api.mojedelo.com/job-ads-search?pageSize={n}&startFrom={start}"
SEARCH_PAGE = "https://www.mojedelo.com/iskanje-zaposlitve"
PAGE_SIZE = 20
MAX_PAGES = 400
GLOBALS = re.compile(r"window\.globalsConfig\s*=\s*(\{.*\})\s*;?\s*$", re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the items of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mojedelo] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url, headers=None):
    gate(url)
    _PACE.wait()
    h = {"User-Agent": UA, "Accept": "application/json, text/javascript"}
    h.update(headers or {})
    req = urllib.request.Request(wire_url(url), headers=h)
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def routing(body):
    """The three routing headers the app sends, from its public configuration; None when absent."""
    m = GLOBALS.search((body or "").strip())
    if not m:
        return None
    try:
        app = json.loads(m.group(1)).get("appConfig") or {}
    except ValueError:
        return None
    h = {"tenantId": app.get("tenantId"), "channelId": app.get("jbChannelId"),
         "languageId": app.get("defaultLanguageId")}
    return h if all(isinstance(v, str) and v for v in h.values()) else None


def name(o):
    return (o or {}).get("translation") or (o or {}).get("name") if isinstance(o, dict) else None


def record(it):
    """One advert; `adSummary` is never read into the record."""
    town = it.get("town") or {}
    region = ((town.get("municipality") or {}).get("region")) or ((it.get("regions") or [None])[0])
    company = it.get("company") or {}
    anon = it.get("anonymizedCompany")
    employer = company.get("name") or (anon.get("name") if isinstance(anon, dict) else anon)
    return {
        "source": "mojedelo", "country": ((it.get("country") or {}).get("countryCode")) or "SI",
        "ledger_id": f"mojedelo:{it['id']}", "id": it["id"],
        "board_number": it.get("jbqId"),
        "url": SEARCH_PAGE,
        "title": (it.get("title") or "").strip() or None,
        "employer": (employer or "").strip() or None,
        "place": name(town),
        "region": name(region),
        "categories": [name(c) for c in it.get("jobCategories") or [] if name(c)],
        "start_date": (it.get("startDate") or "")[:10] or None,
        "work_modes": [name(w) or w for w in it.get("workModes") or []],
        "ad_type": (it.get("jobAdType") or {}).get("key"),
    }


def cmd_list(a):
    code, body = get(CONFIG)
    if code != 200:
        die(f"{CONFIG}: HTTP {code} — the routing headers could not be read.", EXIT_BROKEN)
    headers = routing(body)
    if not headers:
        die(f"{CONFIG}: HTTP 200 and no tenantId / jbChannelId / defaultLanguageId — the configuration changed shape.", EXIT_BROKEN)
    rows, seen, total, pages, repeats, start = [], set(), None, 0, 0, 0
    while pages < a.max_pages:
        url = LIST.format(n=PAGE_SIZE, start=start)
        code, body = get(url, headers)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if rows else EXIT_BROKEN)
        pages += 1
        try:
            data = json.loads(body).get("data") or {}
        except ValueError:
            die(f"{url}: HTTP 200 and no JSON — the API changed shape.", EXIT_PARTIAL if rows else EXIT_BROKEN)
        items = data.get("items")
        if not isinstance(items, list):
            die(f"{url}: HTTP 200 and no `data.items` — the API changed shape.", EXIT_PARTIAL if rows else EXIT_BROKEN)
        if pages == 1:
            total = data.get("total") if isinstance(data.get("total"), int) else None
        new = 0
        for it in items:
            if not isinstance(it, dict) or not it.get("id"):
                continue
            if it["id"] in seen:
                repeats += 1
                continue
            seen.add(it["id"])
            rows.append(record(it))
            new += 1
        start += PAGE_SIZE
        if not new or (total is not None and start >= total):
            break
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the search API, {pages} page(s) of {PAGE_SIZE}: **{len(rows)} distinct advert(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + (f"; the walk stopped at --max-pages {a.max_pages}" if pages >= a.max_pages and total is not None and start < total else "") + ".")
    note(f"`url` is the search page {SEARCH_PAGE} — no advert address is composed (#1435).")
    if total is None:
        note("the API stated no total — nothing to compare" + ("; a zero here has no witness." if not rows else "."))   # #2366
        return
    if total == 0 and not rows:
        note(stated_zero("the API's `total` is 0"))   # #2366
    note(f"the API states {total} advert(s); {len(rows)} read — "
         + ("equal." if total == len(rows) else f"{abs(total - len(rows))} " + ("short." if total > len(rows) else "more.")))


def main():
    p = argparse.ArgumentParser(description="MojeDelo (Slovenia) — the search API its own page calls, against the total it states; no advert page, no summary, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every advert the search API lists")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
