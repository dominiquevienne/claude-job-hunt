#!/usr/bin/env python3
"""PickJobs (`pick.jobs`) — a regional board, read on its Croatian list to the page count the list itself returns.

  pickjobs.py list [--limit N]

THE LIST PAGES ITSELF THROUGH ITS OWN XHR

`/hr/poslovi` serves 14 cards and a pager whose links call `gotoFeedPage(n)`,
which asks the SAME path with `?page=n&last_page=0` and an XHR header: the
answer is JSON, `{"html", "pagination", "page", "total_pages"}` — 412 pages
on 2026-12-07 22:15 UTC. The walk asks that route from page 1 to the
`total_pages` page 1 returns. One promoted ad («adTypeAdvanced») is shown on
every page and counts once.

THE RULES: 410 bytes, `*` open on `/` (only `/dev/` refused), `ClaudeBot`
named with `Allow: /`; no crawl delay. One request a second.

THE WITNESS: the pages walked against the `total_pages` the list states, and
the distinct ad ids read. The Croatian job sitemap (`/sitemap/hr/job-posts.xml`,
5 753 addresses at 22:07 UTC) is printed beside it, uncompared by default:
whether expired ads stay in it is not measured (its `lastmod` stops at
2026-11-19 and carries `-0001` dates).

THE RECORD, FROM THE CARD (`div.jobPostItem`): the ad id (`/hr/poslovi/<category>/<slug>-<id>`),
title, address, employer, category, place, the closing date («Otvoren do 17.12.2026» → ISO).
The card carries no contact — the employer's profile link is not kept and
the ad page is not fetched. Requests go through `_gated` (#1607).

Only the Croatian instance (`/hr/`) is exercised; the board also serves
`/rs/`, `/me/`, `/de/`, `/at/` and others, not read here.

Measured for #1449 (opened under #1372), 2026-12-07 22:06–22:20 UTC.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "pick.jobs"
BASE = "https://pick.jobs"
LIST = BASE + "/hr/poslovi"
SITEMAP = BASE + "/sitemap/hr/job-posts.xml"
ITEM_SPLIT = re.compile(r'<div class="ui-block jobPostItem\b')
LINK_RE = re.compile(r'href="(?:https://pick\.jobs)?(/hr/poslovi/[^"/]+/[^"/]+-(\d+))"')

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards of
# the run of 2026-12-07 22:20 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[pickjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url, xhr=False):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept-Language": "hr,en;q=0.5",
               "Accept": "application/json" if xhr else "text/html, application/xml"}
    if xhr:
        headers["X-Requested-With"] = "XMLHttpRequest"
    req = urllib.request.Request(wire_url(url), headers=headers)
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def iso(d):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def cards(fragment):
    out = []
    for block in ITEM_SPLIT.split(fragment or "")[1:]:
        link = LINK_RE.search(block)
        title = re.search(r'<h2 class="adItemTitle">(.*?)</h2>', block, re.S)
        if not link or not title:
            continue
        employer = re.search(r'<h6 class="title">(.*?)</h6>', block, re.S)
        category = re.search(r'<span class="category">(.*?)</span>', block, re.S)
        place = re.search(r'iconLocation">\s*<span>(.*?)</span>', block, re.S)
        until = re.search(r'iconTime">\s*<span>(.*?)</span>', block, re.S)
        path, ident = link.groups()
        out.append({
            "source": "pickjobs", "country": "HR", "ledger_id": f"pickjobs:{ident}", "id": ident,
            "url": BASE + path,
            "title": text(title.group(1)),
            "employer": text(employer.group(1)) if employer else None,
            "category": text(category.group(1)) if category else None,
            "place": text(place.group(1)) if place else None,
            "expires": iso(text(until.group(1))) if until else None,
        })
    return out


def page(n):
    url = f"{LIST}?page={n}&last_page=0"
    code, body = get(url, xhr=True)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL if n > 1 else EXIT_BROKEN)
    try:
        d = json.loads(body)
    except ValueError:
        die(f"{url}: HTTP 200 and not JSON — the list's XHR route changed shape.", EXIT_PARTIAL if n > 1 else EXIT_BROKEN)
    return d


def sitemap_count():
    code, body = get(SITEMAP)
    return body.count("<loc>") if code == 200 else None


def cmd_list(a):
    rows, seen, raw, n, stated = [], set(), 0, 1, None
    while True:
        d = page(n)
        if n == 1:
            try:
                stated = int(d.get("total_pages"))
            except (TypeError, ValueError):
                stated = None
        found = cards(d.get("html"))
        if not found:
            if n == 1:
                die(f"{LIST}?page=1: JSON with no ad card — the card changed shape.", EXIT_PARTIAL)
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
        if n >= (stated or 1):
            break
        n += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} card(s) over {n} page(s); **{len(rows)} distinct ad id(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + " — the Croatian instance only.")
    if stated is None:
        note("the list returned no `total_pages` this run — no witness.")
    elif n == stated:
        note(f"{n} page(s) walked, the list states {stated} — equal.")
    else:
        note(f"{n} page(s) walked, the list states {stated} — the walk stopped at a page without cards.")
    sm = sitemap_count()
    note(f"the Croatian job sitemap holds {sm} address(es) — printed, not compared (whether expired ads stay in it is not measured)."
         if sm is not None else "the Croatian job sitemap did not answer 200 — not printed.")


def main():
    p = argparse.ArgumentParser(description="PickJobs — /hr/poslovi through the XHR route its pager calls, to the total_pages it returns; Croatian instance only.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every ad on the Croatian list")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
