#!/usr/bin/env python3
"""Telegrafi Jobs (`jobs.telegrafi.com`, Kosovo): the positions `/jobs` shows, then each city list
`/pune/<city>` that `/jobs` links, deduplicated by advert path.

  telegrafi_jobs.py list [--limit N]

THE RULES (#1990): Claude-User and ClaudeBot both fall under `*`, which allows `/jobs`, the city
lists and the adverts. Every URL is guarded with `agents=("claude-user",)`.

THE ROUTE

`/jobs` is server-rendered (Next.js) and shows every position as a card linking
`/companies/<org>/jobs/<slug>-<hex>` (26 from 6 employers on 2026-12-09); it writes no pager. It
links the city lists `/pune/<city>`. **On 2026-12-09 the 7 city lists added nothing beyond
`/jobs`**; the adapter reads them anyway and the run line says how many they added, so a
position shown only under a city is not lost. The category lists (`/pune?category=<uuid>`) are
other cuts of the same positions and are not read.

THE RECORD — FROM THE CARD: title, employer, place («Filter by location …»), category,
and «N ditë të mbetura» (N days left) written as `closes` = the run's day + N. No data
address is used; no advert page is opened. 2 s between requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "jobs.telegrafi.com"
BASE = f"https://{HOST}"
CARD = re.compile(r'<a class="relative group block" aria-label="[^"]*" href="(/companies/([^/"]+)/jobs/([^"/?#]+))">(.*?)</article></a>', re.S)
CITY = re.compile(r'href="(/pune/[^"?#/]+)"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "category", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[telegrafi_jobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sq,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def cards(page, today):
    out = []
    for path, org, slug, body in CARD.findall(page):
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)
        emp = re.search(r'<div class="mt-1[^"]*"><span[^>]*>(.*?)</span>', body, re.S)
        loc = re.search(r'aria-label="Filter by location ([^"]+)"', body)
        cat = re.search(r'aria-label="Filter by category ([^"]+)"', body)
        left = re.search(r"(\d+)\s+ditë të mbetura", body)
        out.append({"source": "telegrafi_jobs", "country": "XK", "ledger_id": f"telegrafi_jobs:{slug}", "id": slug,
                    "url": BASE + path, "title": text(h2.group(1)) if h2 else None,
                    "employer": (text(emp.group(1)) if emp else "") or None,
                    "place": htmlmod.unescape(loc.group(1)) if loc else None,
                    "category": htmlmod.unescape(cat.group(1)) if cat else None,
                    "closes": (today + datetime.timedelta(days=int(left.group(1)))).isoformat() if left else None,
                    "_org": org})
    return out


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    code, page = get(BASE + "/jobs")
    got = cards(page, today) if code == 200 else []
    if not got:
        die(f"{BASE}/jobs: HTTP {code}, no position card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    cities = list(dict.fromkeys(CITY.findall(page)))
    seen, orgs, emitted, added, unread = set(), set(), 0, 0, []

    def take(recs, from_city):
        nonlocal emitted, added
        for rec in recs:
            if rec["url"] in seen:
                continue
            seen.add(rec["url"])
            orgs.add(rec["_org"])
            added += from_city
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1

    take(got, False)
    for path in cities:
        code, cpage = get(BASE + path)
        if code != 200:
            unread.append(path)
            note(f"{path}: HTTP {code} — not read, named here")
            continue
        take(cards(cpage, today), True)
    note(f"/jobs shows {len(got)} position(s); {len(cities)} city list(s) read ({len(unread)} unread), adding {added}; "
         f"**{emitted} emitted** from {len(orgs)} employer(s). Category lists are not read; no total is stated.")
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Telegrafi Jobs (Kosovo): /jobs and the city lists it links.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read /jobs and each /pune/<city>")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
