#!/usr/bin/env python3
"""Careers.sl (`careers.sl`, Sierra Leone): the jobs the site's own list asks for, through the
same plain GET its page sends — `api.careers.sl/v1/search/listings?listingType=job`.

  careers_sl.py list [--limit N]

THE ROUTE (#1985, read in the site's own code by ab and validated by the pilot, 2026-12-09)

`/jobs` is a client-rendered shell; both `/` and `/jobs` name `<meta name="careers-api-base"
content="https://api.careers.sl">`, and the list's own chunk calls `GET /v1/search/listings`,
20 a page, offset `(N-1)*20`. In the site's client, `searchListings` asks for auth only when
personalising (`auth: false` otherwise, so no `Authorization`), and the App Check header is
attached only to methods other than GET and HEAD. **So the GET carries no header but our own
identity** — no token, no App Check, never the client's random `X-Careers-Request-Id`.
`api.careers.sl/robots.txt` answers 404: a certain absence of rules.

The walk sends `?listingType=job&limit=20&offset=N` from 0 until the answer carries no
`nextOffset`, and prints «emitted N» next to the answer's `estimatedTotalHits` (32 on the
page's «32 jobs», 2026-12-09 16:03Z).

WHAT IS SET ASIDE: the site also lists tenders (`/tenders`) and quick jobs (`/quick-jobs`); this
adapter asks for `listingType=job` only and never for the others.

THE RECORD — AND WHAT `orgSnapshot` CARRIES

Each hit carries `id`, `slug`, `title`, `summary`, `listingType`, `contractType`, `categories`,
`districts`, `publishedAt`, `deadlineAt`, `expiresAt`, `orgSnapshot`, `applyMode`, … .
**`orgSnapshot` carries `name`, `logoUrl`, `sector`, `verified`** (measured on every hit,
2026-12-09) — no contact; only `name` is emitted. **`summary` is the advert's own prose (it can
name an e-mail or a telephone) and is never emitted** (#75): only `KEEP` leaves. Dates are
epoch milliseconds, written as UTC days (Sierra Leone is UTC+0). A hit past its `deadlineAt` (or
`expiresAt`) is not emitted. The URL is the site's own `https://careers.sl/job/<slug>`.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

API = "https://api.careers.sl/v1/search/listings"
SITE = "https://careers.sl"
PAGE = 20

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "districts", "categories",
        "contract", "apply_mode", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[careers_sl] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace("api.careers.sl", own=2.0)


def fetch(url):
    """The plain GET the site's list sends: our identity, and no other header."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def page_url(offset):
    return f"{API}?listingType=job&limit={PAGE}&offset={offset}"


def day(ms):
    try:
        return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc).date().isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def record(h):
    slug = h.get("slug")
    org = h.get("orgSnapshot") if isinstance(h.get("orgSnapshot"), dict) else {}
    closes = day(h.get("deadlineAt")) or day(h.get("expiresAt"))
    return {"source": "careers_sl", "country": "SL", "ledger_id": f"careers_sl:{h.get('id')}", "id": h.get("id"),
            "url": f"{SITE}/job/{urllib.parse.quote(slug)}" if slug else None,
            "title": (h.get("title") or "").strip() or None, "employer": (org.get("name") or "").strip() or None,
            "districts": h.get("districts") or [], "categories": h.get("categories") or [],
            "contract": h.get("contractType"), "apply_mode": h.get("applyMode"),
            "posted": day(h.get("publishedAt")), "closes": closes, "_type": h.get("listingType")}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.datetime.now(datetime.timezone.utc).date()).isoformat()
    offset, stated, seen, emitted, expired, other, pages = 0, None, set(), 0, 0, {}, 0
    while True:
        url = page_url(offset)
        code, body = get(url)
        try:
            d = json.loads(body) if code == 200 else None
        except ValueError:
            d = None
        if not isinstance(d, dict) or not isinstance(d.get("hits"), list):
            if pages == 0:
                die(f"{url}: HTTP {code}, no `hits` — the API changed or refused; a misreading, not an empty board.", EXIT_PARTIAL)
            note(f"{url}: HTTP {code}, no `hits` — not read, named here")
            sys.exit(EXIT_PARTIAL)
        pages += 1
        if stated is None:
            stated = d.get("estimatedTotalHits")
        for h in d["hits"]:
            rec = record(h) if isinstance(h, dict) else None
            if not rec or not rec["id"] or rec["id"] in seen or not rec["url"]:
                continue
            seen.add(rec["id"])
            if rec["_type"] != "job":
                other[rec["_type"]] = other.get(rec["_type"], 0) + 1
                continue
            if rec["closes"] and rec["closes"] < today:
                expired += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                break
        nxt = d.get("nextOffset")
        if (a.limit and emitted >= a.limit) or not isinstance(nxt, int) or nxt <= offset:
            break
        offset = nxt
    diff = "" if a.limit or stated is None else (" — equal" if len(seen) == stated else f" — {abs(stated - len(seen))} {'short' if len(seen) < stated else 'over'}")
    note(f"{pages} page(s) of {PAGE}, {len(seen)} distinct hit(s), the API states {stated}{diff}; {expired} past their deadline, "
         f"set aside by the API's own `listingType`: {', '.join(f'{k} {v}' for k, v in other.items()) or 'none'}; **{emitted} emitted**. Tenders and quick jobs are never asked.")
    if not emitted:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Careers.sl: the jobs, through the plain GET the site's list sends.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /v1/search/listings?listingType=job until no nextOffset")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
