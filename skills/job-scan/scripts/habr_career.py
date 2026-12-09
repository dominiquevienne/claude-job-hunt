#!/usr/bin/env python3
"""Хабр Карьера (`career.habr.com`, Russia): Habr's IT job board, outside the hh network,
read from the list's own server state, page by page as the list writes its pager.

  habr_career.py list [--limit N] [--pages N]

THE LIST STATES ITS COUNT AND ITS PAGES (#1964)

`/vacancies` is server-rendered; its state (`<script type="application/json"
data-ssr-state="true">`) carries `vacancies.list` (25 a page) and `vacancies.meta`
(`totalResults` 1851, `perPage` 25, `totalPages` 66 on 2026-12-09). The page writes its own
pager, `/vacancies?page=N&type=all`; the adapter reads that FORM on page 1 before asking any
page beyond it, and walks to the `totalPages` the state gives. «emitted N, the list states M».

**THE LIST SHOWS FEWER THAN IT COUNTS.** Measured 2026-12-09 16:16–16:18Z: 66 pages walked,
1 639 entries (0 repeated, 1 archived), 1 638 emitted, against `totalResults` 1851. The state's
own `totalPages` × `perPage` is 66 × 25 = 1 650, and `?page=67&type=all` answers an empty list
(`totalResults: 0`). The gap is the list's pager, and the run line says so. Nothing beyond it is
composed (no filter split to reach the rest).

THE RECORD

From each list entry: `id`, `title`, `company.title`, `locations[].title`, `remoteWork`,
`salary.formatted` (as shown, empty when none), `publishedDate.date`, `qualification`,
`employment`, `href`. **Only `KEEP` leaves** (#75). The advert pages, the résumé side
(the home page also counts résumés) and contacts are never read. 2 s between requests; no
`Crawl-delay`. **The hh network is excluded (owner, 14.09)**; this host is not part of it.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "career.habr.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/vacancies"
PAGER = "/vacancies?page={n}&type=all"           # the form the page writes (read on page 1, asserted)
STATE = re.compile(r'<script type="application/json" data-ssr-state="true">(.*?)</script>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "locations", "remote",
        "salary_as_shown", "posted", "qualification", "employment")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[habr_career] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ru,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def state(page):
    m = STATE.search(page)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except ValueError:
        return None


def record(v):
    vid = str(v["id"])
    pub = v.get("publishedDate") or {}
    sal = (v.get("salary") or {}).get("formatted") if isinstance(v.get("salary"), dict) else None
    href = v.get("href") or f"/vacancies/{vid}"
    return {"source": "habr_career", "country": "RU", "ledger_id": f"habr_career:{vid}", "id": vid,
            "url": BASE + href if href.startswith("/") else None,
            "title": (v.get("title") or "").strip() or None,
            "employer": ((v.get("company") or {}).get("title") or "").strip() or None,
            "locations": [l.get("title") for l in (v.get("locations") or []) if isinstance(l, dict) and l.get("title")],
            "remote": bool(v.get("remoteWork")),
            "salary_as_shown": (sal or "").strip() or None,
            "posted": (pub.get("date") or "")[:10] or None if isinstance(pub, dict) else None,
            "qualification": v.get("qualification"), "employment": v.get("employment")}


def cmd_list(a, get=None):
    get = get or fetch
    code, page = get(LIST)
    st = state(page) if code == 200 else None
    vac = (st or {}).get("vacancies") if isinstance(st, dict) else None
    if not isinstance(vac, dict) or not isinstance(vac.get("list"), list):
        die(f"{LIST}: HTTP {code}, no `vacancies.list` in the page's state — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    meta = vac.get("meta") or {}
    stated, total_pages = meta.get("totalResults"), int(meta.get("totalPages") or 1)
    if total_pages > 1 and htmlmod.escape(PAGER.format(n=2)) not in page and PAGER.format(n=2) not in page:
        die(f"{LIST}: the page no longer writes its pager as `{PAGER.format(n=2)}` — not composed; the markup changed.", EXIT_PARTIAL)
    last = min(total_pages, a.pages) if a.pages else total_pages
    seen, emitted, unread, raw, archived, dup = set(), 0, [], 0, 0, 0
    n = 1
    while True:
        for v in vac.get("list") or []:
            raw += 1
            if not isinstance(v, dict) or not v.get("id"):
                continue
            if v.get("archived"):
                archived += 1
                continue
            rec = record(v)
            if rec["id"] in seen or not rec["url"]:
                dup += 1
                continue
            seen.add(rec["id"])
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                last = n
                break
        n += 1
        if n > last:
            break
        url = BASE + PAGER.format(n=n)
        code, page = get(url)
        st = state(page) if code == 200 else None
        vac = (st or {}).get("vacancies") if isinstance(st, dict) else None
        if not isinstance(vac, dict):
            unread.append(url)
            note(f"{url}: HTTP {code}, no state — not read, named here")
            vac = {"list": []}
    tail = f"the list states {stated}" if stated is not None else "the list states no count"
    cap = total_pages * int(meta.get("perPage") or 25)
    if stated is None or a.limit or a.pages:
        diff = ""
    elif emitted == stated:
        diff = " — equal"
    elif emitted < stated and not unread and cap < stated:
        # measured 2026-12-09: totalResults 1851, totalPages 66 x perPage 25 = 1650, and page 67
        # answers an empty list (`totalResults: 0`) — the list SHOWS fewer than it counts
        diff = (f" — {stated - emitted} short: **the list's own pager stops at {total_pages} pages of "
                f"{meta.get('perPage') or 25} ({cap}), fewer than it counts**; what lies beyond is not shown, and not composed")
    else:
        diff = f" — {abs(stated - emitted)} {'short' if emitted < stated else 'over'} (a list that moves during the walk, or a page unread)"
    note(f"{n - 1 if n > last else n} page(s) of {total_pages}, {len(unread)} unread; {raw} list entries, {dup} repeated "
         f"on a later page, {archived} archived; **{emitted} emitted**, {tail}{diff}.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Хабр Карьера: the vacancy list, page by page as the list writes its pager, from its server state.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /vacancies to the last page its state gives")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--pages", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
