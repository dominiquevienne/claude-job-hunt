#!/usr/bin/env python3
"""ZZZRS — Завод за запошљавање Републике Српске (`zzzrs.net`, Bosnia and Herzegovina): the Republika Srpska's public vacancies.

  zzzrs.py jobs [--limit N]

THE LIST IS THE APPLICATION'S OWN CALL

`/oglasi/search` («Прегледај све огласе за посао», linked from the home page)
is a Nuxt page; its own chunk builds `{PageNumber, PageSize}` (20 by default)
and calls `GET /api/v1/job/search` — JSON with `items`, `totalCount`,
`pageNumber`, `pageSize`, `totalPages` (87 adverts in 5 pages on 2026-12-08).
The adapter makes that same call, page by page, up to the `totalPages` the
host states, and reports what it read against `totalCount`.

THE ADDRESS

The application's route table declares `oglasi/job/:id()` with no login
middleware, and `/oglasi/job/<id>` served the advert whose `id` it was
(2026-12-08). It is each record's `url`.

EACH ADVERT

Title, employer (`companyName`), place(s) of work, contract, vacancies,
open-from and open-until dates. The answer carries no telephone, e-mail or
description. The host's `robots.txt` is one byte: no rules (`certain: False`).
No `Crawl-delay`; 2 s are ours.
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

HOST = "zzzrs.net"
ROOT = f"https://{HOST}"
API = f"{ROOT}/api/v1/job/search?PageNumber={{}}&PageSize={{}}"
ADVERT = f"{ROOT}/oglasi/job/{{}}"
PAGE_SIZE = 20                       # the application's own default
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1509: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zzzrs] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "application/json",
        "Accept-Language": "sr-BA,sr;q=0.9,bs;q=0.8,en;q=0.7"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def value(v):
    return v.strip() or None if isinstance(v, str) else None


def record(x):
    aid = value(x.get("id"))
    title = value(x.get("title"))
    if not aid or not UUID.match(aid) or not title:
        return None
    n = x.get("numberOfVacancies")
    opened, until = value(x.get("jobOpenFrom")), value(x.get("jobOpenUntil"))
    return {
        "source": "zzzrs", "country": "BA",
        "ledger_id": f"zzzrs:{aid}", "id": aid, "url": ADVERT.format(aid),
        "title": title,
        "employer": value(x.get("companyName")),
        "location": value(x.get("placesOfWorkNames")),
        "contract": value(x.get("contractTypeName")),
        "positions": n if isinstance(n, int) and not isinstance(n, bool) and n > 0 else None,
        "posted": opened if opened and DAY.match(opened) else None,
        "closes": until if until and DAY.match(until) else None,
        "region": "Република Српска",
    }


def cmd_jobs(a):
    seen, emitted, bad, pages, total, last, failed, n = set(), 0, 0, 0, None, None, None, 1
    while True:
        url = API.format(n, PAGE_SIZE)
        code, body = fetch(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        try:
            d = json.loads(body)
        except ValueError:
            failed = f"page {n}: {len(body)} characters that are not JSON"
            break
        if not isinstance(d, dict) or not isinstance(d.get("items"), list):
            failed = f"page {n}: no `items` list"
            break
        if total is None:
            total = d.get("totalCount") if isinstance(d.get("totalCount"), int) else None
            last = d.get("totalPages") if isinstance(d.get("totalPages"), int) else None
        pages += 1
        if not d["items"]:
            break
        for x in d["items"]:
            rec = record(x) if isinstance(x, dict) else None
            if rec is None:
                bad += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if last is None or n >= last or (a.limit and emitted >= a.limit):
            break
        n += 1
    short = (total - len(seen)) if (total is not None and not a.limit) else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read of the {last} the host states; it states {total} advert(s); "
         f"{len(seen)} distinct, {emitted} emitted, {bad} unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the host states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0 or total is None:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="The Republika Srpska's public vacancies, from ZZZRS's own search call.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the search states, page by page, against its total")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
