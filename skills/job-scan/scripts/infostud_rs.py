#!/usr/bin/env python3
"""Poslovi Infostud (`poslovi.infostud.com`, Serbia) — the national board's whole list, page by page. Issue #1948.

  infostud_rs.py list [--pages N] [--limit N]

THE LIST IS SERVER-RENDERED IN `__NEXT_DATA__`

`/oglasi-za-posao` (2026-12-09) carries `props.pageProps.initialSearchResults`:
`totalPrimaryItems` (2 596 at 14:05Z, 2 599 at 14:1xZ), `jobs.primary` — 30 a page — and
`jobs.hotSlot`, 3 promoted ads that repeat primary ads found on other pages (none of them is
on page 1's primary list). **Only `primary` is read**; a hot-slot ad is reached on its own page.
The pager is written by the page (`?page=2`, `?page=3`, `?page=4`, `?page=87`): the walk goes
to the highest page number the first page writes, and the stated total is printed beside the
distinct ids read — equal, or by how much.

The rules (4 152 B) are `*` with `Disallow: /?*` on the bare root only; `/oglasi-za-posao` and
its `?page=N` are allowed, certain, no `Crawl-delay` — 2 s are ours. No challenge is served to
the client (0 marker on two reads of each page, ab, 14:05Z).

THE RECORD — AN ALLOW-LIST

`id`, `title`, `companyName`, `location`, `expirationDate` and `onlineViewDate` (both
`dd.mm.yyyy`), `url`, `salary` (a string when written), the category's English name, and the
hybrid / remote / fieldwork flags. **An ad whose `expirationDate` is past is not emitted.**
Never: `textAdSnippet`, `jobSummary`, `applicationDeliveryMethod`, `debugData`, or anything
not named in KEEP.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "poslovi.infostud.com"
LIST = f"https://{HOST}/oglasi-za-posao"
NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
PAGE = re.compile(r"https://poslovi\.infostud\.com/oglasi-za-posao\?page=(\d+)")
AD = re.compile(r"^https://poslovi\.infostud\.com/posao/[^/?#]+/[^/?#]+/(\d+)$")
DMY = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "posted", "closes",
        "salary_text", "category", "hybrid", "remote", "fieldwork")

# What a `list` run must produce to count as working — measured LIVE on 2026-12-09 (see the card).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "infostud-rs", "host": "poslovi.infostud.com", "by": "terms", "clause": "«Smernice», the list of what is not allowed",
           "says": "bilo koje automatsko korišćenje sistema, kao što je, ali ne ograničavajući se na korišćenje skripti za "
                   "slanje slika ili video zapisa",
           "means": "any automated use of the system, such as, but not limited to, using scripts to send pictures or videos",
           "at": "https://nalog.infostud.com/privatnost-uslovi#uslovi-koriscenja", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[infostud_rs] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def iso(dmy):
    m = DMY.match((dmy or "").strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def results(page):
    """`initialSearchResults`, or None when the page does not carry it."""
    m = NEXT.search(page)
    if not m:
        return None
    try:
        r = json.loads(m.group(1))["props"]["pageProps"]["initialSearchResults"]
    except (ValueError, KeyError, TypeError):
        return None
    return r if isinstance(r, dict) and isinstance((r.get("jobs") or {}).get("primary"), list) else None


def record(j):
    url = j.get("url") if isinstance(j.get("url"), str) else ""
    m = AD.match(url)
    if not m or not isinstance(j.get("title"), str) or not j["title"].strip():
        return None
    cat = j.get("primaryCategory") if isinstance(j.get("primaryCategory"), dict) else {}
    sal = j.get("salary")
    return {"source": "infostud_rs", "country": "RS", "ledger_id": f"infostud_rs:{m.group(1)}", "id": m.group(1),
            "url": url, "title": j["title"].strip(), "employer": (j.get("companyName") or None),
            "location": (j.get("location") or None), "posted": iso(j.get("onlineViewDate")),
            "closes": iso(j.get("expirationDate")), "salary_text": sal.strip() if isinstance(sal, str) and sal.strip() else None,
            "category": cat.get("englishName") or cat.get("name"), "hybrid": j.get("hybridWork"),
            "remote": j.get("workFromHome"), "fieldwork": j.get("fieldwork")}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.date.today()).isoformat()
    code, first = get(page_url(1))
    r = results(first) if code == 200 else None
    if r is None:
        die(f"{LIST}: HTTP {code}, no `__NEXT_DATA__` search results — the page changed; a misreading, not an empty board.",
            EXIT_PARTIAL)
    stated = r.get("totalPrimaryItems")
    last = max([int(n) for n in PAGE.findall(first)] or [1])
    if a.pages:
        last = min(last, a.pages)
    seen, bad, closed, unread = {}, 0, 0, []
    stopped = False
    for n in range(1, last + 1):
        if a.limit and len(seen) >= a.limit:
            stopped, last = True, n - 1
            break
        if n > 1:
            code, body = get(page_url(n))
            r = results(body) if code == 200 else None
            if r is None:
                unread.append(n)
                note(f"{page_url(n)}: HTTP {code}, no search results — page not read, named here")
                continue
        for j in r["jobs"]["primary"]:
            rec = record(j) if isinstance(j, dict) else None
            if rec is None:
                bad += 1
            elif rec["id"] not in seen:
                seen[rec["id"]] = rec
    emitted = 0
    for rec in seen.values():
        if rec["closes"] and rec["closes"] < today:
            closed += 1
            continue
        if a.limit and emitted >= a.limit:
            break
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    walked = f"{last} page(s) walked" + (" (--pages)" if a.pages else "") + (", stopped by --limit — not a shortfall" if stopped else "")
    if isinstance(stated, int):
        gap = "equal" if len(seen) == stated else (f"{stated - len(seen)} short" if len(seen) < stated else f"{len(seen) - stated} over")
        cmp_ = f"{len(seen)} distinct read, the site states {stated} (totalPrimaryItems) — {gap}"
    else:
        cmp_ = f"{len(seen)} distinct read, no total stated"
    note(f"{cmp_}; {walked}, {len(unread)} unread, {bad} unreadable item(s); **{emitted} emitted**, {closed} past their "
         "expirationDate and not emitted. The list is read through a moving window: a shortfall can be ads published "
         "or withdrawn during the walk. Never emitted: textAdSnippet, jobSummary, application fields.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Poslovi Infostud (Serbia): the national board's list, from the __NEXT_DATA__ each page carries.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the list to the last page it writes")
    s_.add_argument("--pages", type=int, help="stop after this many pages")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
