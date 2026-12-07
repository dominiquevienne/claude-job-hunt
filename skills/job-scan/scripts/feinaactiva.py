#!/usr/bin/env python3
"""Feina Activa (`feinaactiva.gencat.cat`) — the Servei d'Ocupació de Catalunya's public job board.

  feinaactiva.py jobs [--limit N]
  feinaactiva.py ad   --reference <FA… or 11 digits>

THE LISTING IS PUBLIC SINCE THE SITE WAS REBUILT

On 2026-10-05 the Angular bundle (`main.1fee695726017481.js`) and 21 of its 22
lazy chunks named 138 `/api/` paths and no public offer listing, and the
declared sitemap answered 404 (#973). On 2026-12-07 the site serves a NEW build
(`main-BRHNQKKE.js`), its declared sitemap answers 200 (an index of 295 offer
sitemaps), and its search module calls **`GET /api/offers/list`** — the same call
the search page makes, without an account. It answers JSON with `total`,
`offset`, `limit` and `included`; the page is 1-based and the interface asks
for 20 (`limit=50` answered HTTP 400). The sweep orders by `reference`, not by
the interface's `date` — see `SWEEP_ORDER`. 5 888 offers stated on 2026-12-07: 295
pages of 20, which is the number of offer sitemaps.

**The board states its own total**, so `jobs` reports what it read against it.

THE ADDRESS IS THE REFERENCE, NOT THE ID

The public page is `/search/offers/detail/<reference>` (the interface writes
`isAdmin ? externalId : reference`), and `/api/offers/<reference>` is its
detail; `/api/offers/<externalId>` answers 404.

THE EMPLOYER IS THE NAME THE PUBLIC PAGE SHOWS

`offerDetail.business.name` is what the detail page's heading shows a visitor;
`hasName` gates only the «other offers by this business» link (read in the
bundle, 2026-12-07), so it does not hide the name.

WHAT IS NEVER CARRIED

The free-text conditions («Altres …») and the description are counted, not
copied: free text is where a recruiter's contact lands. The conditions the
board phrases itself — `Contracte`, `Jornada`, `Salari` — are carried as text.

The host declares no `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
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

HOST = "feinaactiva.gencat.cat"   # the APEX: `www.` serves no rules (see the card)
BASE = "https://" + HOST
LIST = BASE + "/api/offers/list"
PAGE_SIZE = 20                    # what the interface asks; 50 answered HTTP 400
# forms read on 5 525 offers, 2026-12-07: FA+8 digits (3 575), FA+8+O+1..4 digits (1 492), 11 digits (458)
REFERENCE = re.compile(r"^(?:FA\d{8}(?:O\d+)?|\d{11})$")
CARRIED_CONDITIONS = ("Contracte", "Jornada", "Salari")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #973: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[feinaactiva] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host declares no `Crawl-delay`; this spacing is ours, and declared as ours.
_PACE = Pace(HOST, own=2.0)


def get_json(url):
    """(code, parsed or None)."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/json",
        "Accept-Language": "ca-ES,ca;q=0.9,es;q=0.8,en;q=0.7",
    })
    try:
        with _gated.urlopen(req, timeout=60) as r:
            text = decode_body(r.read(), r.headers)[0]
            code = r.getcode()
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")
    try:
        return code, json.loads(text)
    except ValueError:
        return code, None


def iso(ms):
    if isinstance(ms, (int, float)) or (isinstance(ms, str) and ms.isdigit()):
        return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc).date().isoformat()
    if isinstance(ms, str) and re.match(r"^\d{4}-\d{2}-\d{2}", ms):
        return ms[:10]
    return None


def record(item):
    """The record for one `included` entry, or None when it carries no reference."""
    od = item.get("offerDetail") or {}
    ref = item.get("reference") or od.get("reference")
    if not isinstance(ref, str) or not ref.strip():
        return None
    ref = ref.strip()
    content = item.get("content") or {}
    biz = od.get("business") or item.get("business") or {}
    name = biz.get("name") if isinstance(biz, dict) else None
    conds = [c for c in (od.get("conditions") or []) if isinstance(c, str)]
    carried = {w.lower(): next((c for c in conds if c.startswith(w)), None) for w in CARRIED_CONDITIONS}
    return {
        "source": "feinaactiva", "country": "ES",
        "ledger_id": f"feinaactiva:{ref}", "id": ref, "external_id": item.get("externalId"),
        "url": f"{BASE}/search/offers/detail/{urllib.parse.quote(ref)}",
        "title": od.get("title") or content.get("title"),
        "employer": name.strip() if isinstance(name, str) and name.strip() else None,
        "location": od.get("location") or content.get("place") or None,
        "status": item.get("status"),
        "open": item.get("isOpenInscription"),
        "posted": iso(item.get("publishedAt") or od.get("publishedAt")),
        "closes": iso(od.get("closesAt")),
        "positions": od.get("positions") if isinstance(od.get("positions"), int) else None,
        "contract": carried["contracte"], "workday": carried["jornada"], "salary_text": carried["salari"],
        "special_care": item.get("isSpecialCare"),
        "other_conditions_count": sum(1 for c in conds if not c.startswith(CARRIED_CONDITIONS)),
        "description_chars": len(od.get("description") or ""),
    }


# **The interface sorts by `date`, and a sweep must not.** Under `sort=date` a page of 20
# carried ONE `publishedAt` (2026-12-07): with a key that ties that much, page boundaries
# under an offset are not stable, and a full sweep read 5 888 stated as 5 525 distinct with
# 363 repeated — 0 unreadable, so nothing looked wrong. `reference` is unique, and the list
# honours it (page 100 read sorted, and identical twice).
SWEEP_ORDER = {"sort": "reference", "order": "desc"}


def page_url(page):
    return LIST + "?" + urllib.parse.urlencode(dict(SWEEP_ORDER, page=page, limit=PAGE_SIZE))


def cmd_jobs(a):
    seen, emitted, unreadable, status = set(), 0, [], collections.Counter()
    total, page, pages_read = None, 1, 0
    while True:
        url = page_url(page)
        code, data = get_json(url)
        if code != 200 or not isinstance(data, dict) or not isinstance(data.get("included"), list):
            unreadable.append((page, f"HTTP {code}" if code != 200 else "not the list envelope"))
            if page == 1:
                break
            page += 1
            if total is not None and (page - 1) * PAGE_SIZE >= total:
                break
            continue
        pages_read += 1
        if total is None:
            total = data.get("total")
            if not isinstance(total, int):
                die(f"{url}: the list states no `total` — a misreading, not an empty board", EXIT_PARTIAL)
        items = data["included"]
        for it in items:
            rec = record(it)
            if rec is None:
                status["no reference"] += 1
                continue
            if rec["id"] in seen:
                status["repeated across pages"] += 1
                continue
            seen.add(rec["id"])
            status[rec["status"] or "no status"] += 1
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                break
        if (a.limit and emitted >= a.limit) or not items or page * PAGE_SIZE >= total:
            break
        page += 1
    note(f"{pages_read} page(s) of {PAGE_SIZE} read; the board states {total} offer(s); {emitted} "
         f"emitted; {dict(status)}; {len(unreadable)} page(s) unreadable"
         + (": " + "; ".join(f"page {p} ({w})" for p, w in unreadable[:5]) if unreadable else "")
         + (f". **{total - emitted} fewer than the board states** — offers withdrawn while the "
            f"list was read, or an order that is not total" if not a.limit and total and emitted < total else "") + ".")
    if unreadable and not emitted:
        sys.exit(EXIT_BROKEN)
    if unreadable:
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    ref = a.reference.strip()
    if not REFERENCE.match(ref):
        die(f"{ref}: not a reference — expected FA + 8 digits (optionally O + digits) or 11 digits "
            f"(the public address's last segment)")
    url = f"{BASE}/api/offers/{urllib.parse.quote(ref)}"
    code, data = get_json(url)
    if code in (404, 410):
        die(f"{url}: HTTP {code}", EXIT_GONE)
    if code != 200 or not isinstance(data, dict):
        die(f"{url}: HTTP {code}, no JSON object. **A readable body is not an answer.**")
    item = {"reference": data.get("reference") or ref, "offerDetail": data, "status": data.get("status"),
            "isOpenInscription": data.get("isOpenInscription"), "publishedAt": data.get("publishedAt"),
            "externalId": data.get("externalId"), "isSpecialCare": data.get("isSpecialCare")}
    print(json.dumps(record(item), ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description="Catalan public-employment offers from Feina Activa, through the list its own search page calls.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every published offer, newest first, against the total the board states")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one offer by its reference")
    d.add_argument("--reference", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
