#!/usr/bin/env python3
"""Pacific Island Jobs (`www.pacificislandjobs.com`) — a regional board for the Pacific islands, read on the one list its own front page fetches.

  pacificislandjobs.py list [--limit N]

ONE CALL, THE WHOLE LIST

The site is a Next.js shell: the HTML carries no offer. Its home page chunk
(`pages/index-….js`) fetches `GET /api/jobs` with no parameter, and that answers
the whole list as JSON — 6 offers on 2026-12-08 00:40 UTC. There is no paging
and no country filter: each offer names its location as written («Fiji»,
«Tuvalu», «New York, United States of America»). The card files this board
under Vanuatu (#1588); on 2026-12-08 none of the six was there — **a run says
how many name Vanuatu, and a zero is the board's state, not a failure**. The
rules path answers 200 with something that is not rules (`certain: False`):
open. One request.

THE WITNESS: the length of the list against the distinct ids read.

THE RECORD: the id (`_id`), title, address (`/jobs/<slug>`), employer, the
location as written, the closing date, and the job type sentence as written.
No contact is in the list; the offer page is not fetched. Requests go through
`_gated` (#1607).

Measured for #1588 (opened under #1387), 2026-12-08 00:36–00:42 UTC.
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

HOST = "www.pacificislandjobs.com"
BASE = "https://www.pacificislandjobs.com"
API = BASE + "/api/jobs"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the six offers
# of 2026-12-08 00:40 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "location"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[pacificislandjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def fetch():
    gate(API)
    _PACE.wait()
    req = urllib.request.Request(wire_url(API), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        die(f"{API}: HTTP {e.code}")
    except (urllib.error.URLError, OSError, ValueError) as e:
        die(f"{API}: {type(e).__name__}: {e}")


def record(o):
    ident = str(o.get("_id") or "")
    slug = (o.get("slug") or "").strip()
    return {
        "source": "pacificislandjobs", "country": None, "ledger_id": f"pacificislandjobs:{ident}", "id": ident,
        "url": f"{BASE}/jobs/{urllib.parse.quote(slug)}" if slug else None,
        "title": (o.get("title") or "").strip() or None,
        "employer": (o.get("employer") or "").strip() or None,
        "location": (o.get("location") or "").strip() or None,
        "closing": (o.get("closingDate") or "")[:10] or None,
        "job_type": (o.get("jobType") or "").strip() or None,
    }


def cmd_list(a):
    data = fetch()
    if not isinstance(data, list):
        die(f"{API}: HTTP 200 and not a list — the API changed shape.", EXIT_PARTIAL)
    rows, seen = [], set()
    for o in data:
        if not isinstance(o, dict) or not o.get("_id") or str(o["_id"]) in seen:
            continue
        seen.add(str(o["_id"]))
        rows.append(record(o))
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    vu = sum(1 for r in rows if "vanuatu" in (r["location"] or "").lower())
    note(f"the whole list in one call: {len(data)} item(s), **{len(rows)} distinct offer(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + f"; {vu} name Vanuatu"
         + (" — the board's state today, not a failure." if not vu else "."))
    if not data:
        note(stated_zero("the API answers an empty list"))   # #2366


def main():
    p = argparse.ArgumentParser(description="Pacific Island Jobs — the one list its front page fetches (/api/jobs), whole, each offer's location as written.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every offer the board lists")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
