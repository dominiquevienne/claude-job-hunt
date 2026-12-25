#!/usr/bin/env python3
"""Cake (`www.cake.me`, formerly CakeResume) — a hiring platform for Taiwan and its neighbours: its public job list,
page by page, from the list's own payload (#2299).

  cake_me.py list [--pages N] [--limit N]

THE ROUTE: `/` links `/jobs`; `/jobs` links its own pager `/jobs?page=N`. The list is server-rendered (Next.js) and its
`__NEXT_DATA__` holds the page's adverts (`jobSearch.entityByPathId`, in the order of `viewsByFilterKey[…].pageMap`) and a
`pagination` object (2026-12-24: 22 a page, `total_pages` 50, `total_entries` 1100). **1100 = 50 × 22 exactly: it is the
search engine's ceiling, not a count** — a run says what it read against it and calls it a ceiling. A run stops at the
first of: the last page `pagination` names, a page with no advert not already read, or `--pages` (10 by default).

THE RECORD (the list's payload only — no advert page is opened): id (`<company>/<job>`), address, title, employer, the
places as printed in English, the country of the employer's page (TW, ID, VN, HK, JP… — the list is regional, never one
country), salary (min, max, currency, period, as given), job type, seniority, openings, and the day the advert last changed.

THE TEXTS (both quoted on `shared/boards/cake-me.md`): the terms forbid automated tools «Without the Platform's written
consent» and forbid AI training on the data; `robots.txt` says in words «AI crawlers allowed on public content, but not on
member profiles or resumes». **The more permissive text applies** (owner, Q52; pilot's ruling of 2026-12-24 for this
board): on by default. If that sentence goes from `robots.txt`, the board is to be turned off.

NAME (Q41): `ClaudeBot` has a group (`/me/`, `/resumes/`, `/s--`, `/*.json` refused); `Claude-User` falls under an empty
`*`, the more permissive of the two — the guard is asked for it and the request goes under it. **The intent of the AI group
is honoured anyway**: those four paths are refused here before any request, and nothing but the list is ever asked.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "country"), "sweep": ("list",)}

HOST = "www.cake.me"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
AGENTS = ("claude-user",)            # Q41: the more permissive of our two names here, and the one we send
NEVER = ("/me/", "/resumes/", "/s--")   # the AI group's refusals (and `.json`), honoured although Claude-User is not in it

_PACE = Pace(HOST, own=2.0)          # ClaudeBot's group writes Crawl-delay: 1; ours is stricter


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cake-me] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def is_list(url):
    m = re.fullmatch(re.escape(LIST) + r"(?:\?page=([1-9]\d{0,3}))?", url or "")
    return m is not None and (m.group(1) is None or int(m.group(1)) >= 2)


def never(url):
    path = urllib.parse.urlsplit(url or "").path
    return any(path.startswith(p) for p in NEVER) or path.endswith(".json")


def gate(url):
    """The AI group's paths first (never asked, whatever the rules say for our name), then the rules, then the address."""
    if never(url):
        die(f"{url}: a member profile, a resume or a .json — never sent (robots.txt refuses it to AI crawlers)", EXIT_REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the job list — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def payload(body):
    """`(ids in page order, entities, pagination)` from `__NEXT_DATA__`, or None when the page carries no job search."""
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', body or "", re.S)
    if not m:
        return None
    try:
        js = json.loads(m.group(1))["props"]["pageProps"]["initialState"]["jobSearch"]
        view = js["viewsByFilterKey"][js["activeFilterKey"]]
    except (ValueError, KeyError, TypeError):
        return None
    ids = [i for _, pg in sorted(view.get("pageMap", {}).items(), key=lambda kv: int(kv[0])) for i in pg]
    return ids, js.get("entityByPathId") or {}, view.get("pagination") or {}


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(s or "")).strip() or None


def record(e):
    """The advert as the list gives it, or None when a field the record needs is missing."""
    company = e.get("page") or {}
    path, cpath, title, employer = e.get("path"), company.get("path"), text(e.get("title")), text(company.get("name"))
    if not (path and cpath and title and employer and company.get("country")):
        return None
    places = [p.get("en") for p in e.get("locationsWithLocale") or [] if isinstance(p, dict) and p.get("en")]
    s = e.get("salary") or {}
    salary = {k: s.get(k) for k in ("min", "max", "currency", "type")} if s.get("min") or s.get("max") else None   # a currency alone is no salary
    ident = f"{cpath}/{path}"
    return {"source": "cake-me", "ledger_id": f"cake-me:{ident}", "id": ident,
            "url": f"{BASE}/companies/{cpath}/jobs/{path}", "title": title, "employer": employer,
            "place": places[0] if places else None, "places": places, "country": company["country"], "salary": salary,
            "job_type": e.get("jobType"), "seniority": e.get("seniorityLevel"), "openings": e.get("numberOfOpenings"),
            "updated": (e.get("contentUpdatedAt") or "")[:10] or None}


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, ceiling, why, n = [], set(), 0, None, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        got = payload(body)
        if got is None or (n == 1 and not got[0]):
            die(f"{url}: HTTP 200, no job search in the page's payload — the page changed.")
        ids, ents, pag = got
        ceiling = pag.get("total_entries") if ceiling is None else ceiling
        new = 0
        for i in ids:
            if i in seen:
                continue
            seen.add(i)
            new += 1
            r = record(ents.get(i) or {})
            if r is None:
                broken += 1
            else:
                out.append(r)
        last = pag.get("total_pages")
        if not new:
            why = "a page with no advert not already read"
            break
        if isinstance(last, int) and n >= last:
            why = f"the last page the list names ({last})"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} advert(s) read on {n} page(s); the list's total_entries is {ceiling if ceiling is not None else 'absent'}"
         f" (a ceiling of the search, not a count); stopped at {why}" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} advert(s) did not read (no address, title, employer or country).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Cake (Taiwan and neighbours): the public job list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the job list, page by page")
    s_.add_argument("--pages", type=int, default=10, help="stop after this many pages (default 10; the list names 50)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
