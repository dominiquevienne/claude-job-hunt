#!/usr/bin/env python3
"""ETcareers (`etcareers.com`, Ethiopia): a general board on the Jobboardly platform, read from its own list and pager.
Issue #2297.

  etcareers.py list [--pages N] [--limit N]

OFF BY DEFAULT: the terms of service say users agree not to «Scrape data or attempt to hack the platform» (`REFUSED`,
#2273). Nothing is sent, not even for `robots.txt`, until the user writes `boards.etcareers.terms_acknowledged: true`
(owner, Q48, 2026-12-11).

THE RULES (`robots.txt`, 2026-12-23): `*` refuses account, apply and checkout paths and EVERY filter or search query
(`?q=`, `?place=`, `?sort=`, `?type[]=`, `?city=` …). `/jobs` and `/jobs?page=N` are open, and that is all this reads.
No `Crawl-delay`: 3 s of our own.

THE LIST: `/jobs` carries 10 cards a page, newest first, and its pager is written `/jobs?page=N`; each page is read from
the link the previous one writes. The page states no total; the declared sitemap held 486 adverts on 2026-12-10, so
`--pages` (default 10, 100 adverts) bounds a run, and `0` reads to the end (about 50 pages). Every run says the bound.

A CARD: `<a href="/jobs/<slug>">` around `<h3>` the title, `<p>` the employer, the type badge, a `<span>` On-site /
Remote / Hybrid, a `<p>` place and a `<p>` date written «December 23, 2026» (the day it was posted).

THE RECORD: `etcareers:<slug>`, the advert's address, title, employer, place, type, workplace, posted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "etcareers.com"
BASE = f"https://{HOST}"
LIST = "/jobs"
DEFAULT_PAGES = 10
CARD = re.compile(r'<li>\s*<a class="block rounded-xl border"[^>]*href="(/jobs/([a-z0-9][a-z0-9-]*))">(.*?)</a>\s*</li>', re.S)
TITLE = re.compile(r"<h3\b[^>]*>(.*?)</h3>\s*<p\b[^>]*>(.*?)</p>", re.S)
SPANS = re.compile(r"<span\b[^>]*>(.*?)</span>", re.S)
PARAS = re.compile(r"<p\b[^>]*>(.*?)</p>", re.S)
DATE = re.compile(r"^([A-Z][a-z]+) (\d{1,2}), (\d{4})$")
WORKPLACE = ("On-site", "Remote", "Hybrid")
MONTHS = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"), 1)}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "type", "workplace", "posted")
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "etcareers", "host": "etcareers.com", "by": "terms", "clause": "§ 7",
           "says": "Users agree not to: […] Scrape data or attempt to hack the platform",
           "at": "https://etcareers.com/terms-of-service", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[etcareers] {msg}", file=sys.stderr)


def addressed(url):
    """Only `/jobs` and `/jobs?page=N` on this host, over https: no filter, no search, no advert."""
    u = urllib.parse.urlsplit(url)
    return (u.scheme == "https" and u.netloc == HOST and u.path == LIST and not u.fragment
            and (u.query == "" or bool(re.fullmatch(r"page=\d{1,3}", u.query))))


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url):
    """(code, body). No refusal is retried."""
    if not addressed(url):
        die(f"{url}: not the list or its pager — refused before sending", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


def posted(s):
    m = DATE.match(s or "")
    if not m or m.group(1) not in MONTHS:
        return None
    try:
        return dt.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2))).isoformat()
    except ValueError:
        return None


def cards(page):
    """[(record, None) | (None, what does not read)] for each card of the page."""
    out = []
    for path, slug, body in CARD.findall(page or ""):
        t = TITLE.search(body)
        paras = [text(p) for p in PARAS.findall(body)]
        day = next((posted(p) for p in reversed(paras) if posted(p)), None)
        if not t or not text(t.group(1)) or not day:
            out.append((None, f"{BASE}{path}"))
            continue
        spans = [text(s) for s in SPANS.findall(body[t.end():])]   # before the title: a logo's initial, never a field
        work = next((s for s in spans if s in WORKPLACE), None)
        kind = spans[0] if spans and spans[0] not in WORKPLACE else None
        rest = [p for p in paras[2:] if p and p != kind and p not in WORKPLACE and posted(p) is None]
        out.append(({"source": "etcareers", "country": "ET", "ledger_id": f"etcareers:{slug}", "id": slug,
                     "url": BASE + path, "title": text(t.group(1)), "employer": text(t.group(2)),
                     "place": rest[-1] if rest else None, "type": kind, "workplace": work, "posted": day}, None))
    return out


def next_page(page, n):
    for href in re.findall(r'href="([^"#]+)"', page or ""):
        if htmlmod.unescape(href) in (f"{LIST}?page={n}", f"{BASE}{LIST}?page={n}"):
            return f"{BASE}{LIST}?page={n}"
    return None


def cmd_list(a, get=None):
    get = get or fetch
    url, n, read, seen, unread, unreadable, emitted = BASE + LIST, 1, 0, set(), [], [], 0
    more = False
    while url:
        code, page = get(url)
        got = cards(page) if code == 200 else []
        if not got:
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            break
        read += 1
        for r, bad in got:
            if r is None:
                unreadable.append(bad)
            elif r["id"] not in seen:
                seen.add(r["id"])
                if not (a.limit and emitted >= a.limit):
                    print(json.dumps({k: r[k] for k in KEEP}, ensure_ascii=False))
                    emitted += 1
        n += 1
        url = next_page(page, n)
        if url and a.pages and read >= a.pages:
            more, url = True, None
    bound = (f"its first {read} page(s), --pages {a.pages}; the pager goes on" if more
             else f"{read} page(s), to the end of its pager")
    note(f"/jobs: {bound}. The page states no total (the sitemap held 486 adverts on 2026-12-10). {len(seen)} advert(s) "
         f"read, **{emitted} emitted.**")
    for bad in unreadable:
        note(f"a card that does not read, named here: {bad}")
    if not seen and not unreadable:
        sys.exit(EXIT_BROKEN)
    if unread or unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ETcareers — jobs in Ethiopia. Issue #2297. "
                                            "Off until boards.etcareers.terms_acknowledged: true.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest adverts, page by page")
    s.add_argument("--pages", type=int, default=DEFAULT_PAGES,
                   help=f"pages of 10 to read (default {DEFAULT_PAGES}); 0 = to the end of the pager, about 50 pages")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
