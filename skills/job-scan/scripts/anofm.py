#!/usr/bin/env python3
"""ANOFM — Romania's public employment service (`mediere.anofm.ro`), read through the JSON its own vacancy page posts to, page after page, against the total the same API returns.

  anofm.py list [--limit N] [--max-pages N]

THE PAGE: `www.anofm.ro/locuri-de-munca-vacante/` sends to the application
`mediere.anofm.ro/app/module/mediere/jobs`. That page embeds the first 20 rows and two
figures (`totalJobs`, `totalPositions`), then posts `{current, rowCount, sort}` as JSON to
`/api/entity/vw_public_job_posting`, which answers `{rows, total}`. Its own page-size
selector offers 20, 50, 100 and 250; the walk asks 250 a page, newest first
(`created_at desc`, the page's default sorter) — about 36 requests on 2026-12-08.

THE RULES: `mediere.anofm.ro/robots.txt` answers 404 — no rules, certain (#283);
`www.anofm.ro` allows everything but `/wp-admin/`.

THE WITNESS: the `total` the API returns (8 785 offers on 2026-12-08; 40 881 positions
stated beside it). The run compares the distinct rows read with that total and says
which is larger. The weekly press release counts positions («35.763 locuri de muncă»,
02.12.2026), a different unit — never compared.

THE RECORD: id, address (`/app/module/mediere/job/<id>` — never opened), title (the
occupation, with the apprenticeship qualification when there is one), employer,
positions, place (`Județ > town > locality` as given — no street), expires, minimum
pay. **The list carries no contact, and no advert page is opened.** Requests go through
`_gated` (#1607). Two seconds between requests.

Measured for #1785, 2026-12-08 16:04–16:07 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "mediere.anofm.ro"
BASE = "https://mediere.anofm.ro"
API = BASE + "/api/entity/vw_public_job_posting"
PAGE_SIZE = 250
MAX_PAGES = 80

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[anofm] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def post(url, payload):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), data=json.dumps(payload).encode(),
                                 headers={"User-Agent": UA, "Accept": "application/json",
                                          "Content-Type": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except ValueError:
        return 200, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def record(row):
    title = row.get("occupation")
    if row.get("apprentice_qualification_id") and row.get("apprentice_qualification_name"):
        title = f"{title} - {row['apprentice_qualification_name']}"
    pay = row.get("minimum_salary")
    return {
        "source": "anofm", "country": "RO", "ledger_id": f"anofm:{row['id']}", "id": str(row["id"]),
        "url": f"{BASE}/app/module/mediere/job/{row['id']}",
        "title": title,
        "employer": row.get("employer_name"),
        "positions": row.get("open_positions"),
        "place": row.get("address_locality_name"),
        "expires": row.get("job_expiry_date"),
        "pay_min": float(pay) if pay not in (None, "") else None,
        "currency": "RON" if pay not in (None, "") else None,
    }


def cmd_list(a):
    kept, seen, page, total, repeats = [], set(), 0, None, 0
    while page < a.max_pages:
        page += 1
        code, data = post(API, {"current": page, "rowCount": PAGE_SIZE, "sort": {"created_at": "desc"}})
        if code != 200 or not isinstance(data, dict) or not isinstance(data.get("rows"), list):
            die(f"{API}: HTTP {code}, no `rows` — the API changed shape or refused.",
                EXIT_PARTIAL if kept else EXIT_BROKEN)
        if total is None:
            total = data.get("total")
        new = 0
        for row in data["rows"]:
            if not isinstance(row, dict) or "id" not in row:
                continue
            if row["id"] in seen:
                repeats += 1
                continue
            seen.add(row["id"])
            kept.append(record(row))
            new += 1
        if not new or (isinstance(total, int) and len(seen) >= total):
            break
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the vacancy API, {page} page(s) of {PAGE_SIZE}: **{len(kept)} distinct offer(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "") + ".")
    if isinstance(total, int):
        if len(kept) == total:
            note(f"the API's own `total` is {total} — read in full.")
        elif len(kept) < total:
            note(f"the API's own `total` is {total} — **{total - len(kept)} fewer read**"
                 + (f" (the walk stopped at --max-pages {a.max_pages})" if page >= a.max_pages else "") + ".")
        else:
            note(f"the API's own `total` is {total} — {len(kept) - total} MORE read than it states (the list grew under the walk).")
    else:
        note("the API returned no `total` — nothing to compare" + ("; a zero here has no witness." if not kept else "."))   # #2366
    if total == 0 and not kept:
        note(stated_zero("the API's `total` is 0"))   # #2366


def main():
    p = argparse.ArgumentParser(description="ANOFM (Romania) — the public employment service's vacancy API, every offer against its own total; no advert page, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every offer, 250 a page, newest first")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
