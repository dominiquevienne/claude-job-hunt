#!/usr/bin/env python3
"""Õpetajate Leht, töökuulutused (`www.opleht.ee`, Estonia): the school and kindergarten posts of Estonia's teachers' weekly. Issue #2280.

  opleht.py list [--limit N]

**OFF BY DEFAULT.** The site's terms refuse in writing the use of its content for «sisu kraapimist või
reprodutseerimist» (scraping or reproducing the content) without written consent
(`shared/boards/opleht.md`, `REFUSED`). The script stops before any request, and `checked_run.py`
answers «off», until the user writes `boards.opleht.terms_acknowledged: true`. The adapter was written
from one reading of the list's two pages, under the owner's decision of 2026-12-14 (Q56), on
2026-12-22 at 10:35:11–10:35:13Z.

THE LIST: `/tookuulutused/` («Pakun Tööd», the employers' side), then `/tookuulutused/page/N/` as long
as the page links the next one. It states its total, «Leiti 33 tulemust», on every page; 20 posts a
page. **The other side, «otsin tööd», is people seeking work: never read.** Each post is a
`div.post-item`: the school's name and address `/work/<slug>/`, its publication time, its county
(`maakond`) and the posts it offers (`amet`), as filter labels.

THE RECORD: id (the slug), address, title (the posts offered, or the school when it names none),
employer (the school), place (the county), posted. **No post page is opened.**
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.opleht.ee"
BASE = f"https://{HOST}"
LIST = f"{BASE}/tookuulutused/"
PAGE_URL = re.compile(r"https://www\.opleht\.ee/tookuulutused/(?:page/([2-9]|[1-9]\d)/)?")
MAX_PAGES = 20

ITEM_START = '<div class="post-item '
TITLE = re.compile(r'<h2[^>]*class="wp-block-post-title[^"]*"[^>]*>\s*<a href="(https://www\.opleht\.ee/work/([a-z0-9-]+)/)"[^>]*>(.*?)</a>', re.S)
WHEN = re.compile(r'<time datetime="(\d{4}-\d\d-\d\d)T')
TERMS_BLOCK = re.compile(r'class="taxonomy-terms-filter-block terms-(maakond|amet)[^"]*"(.*?)</ul>', re.S)
TERM = re.compile(r'class="taxonomy-terms-filter-link[^"]*"[^>]*>\s*([^<]+?)\s*</a>', re.S)
STATED = re.compile(r'Leiti\s*<strong>(\d+)</strong>\s*tulemust')
SIDE = re.compile(r'<h1[^>]*>\s*Pakun Tööd\s*</h1>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

REFUSED = {"board": "opleht", "host": "www.opleht.ee", "by": "terms", "clause": "Kasutustingimused",
           "says": "sisu kraapimist või reprodutseerimist",
           "means": "scraping or reproducing the content, without the publisher's written consent",
           "at": "https://www.opleht.ee/kasutustingimused/", "read": "2026-12-10"}

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# reading of 2026-12-22.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[opleht] {msg}", file=sys.stderr)


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(n):
    return LIST if n == 1 else f"{LIST}page/{n}/"


def fetch(url):
    if not PAGE_URL.fullmatch(url):
        die(f"{url}: not a page of the employers' list — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "et,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def posts(body):
    """`[row or None]` of the page's posts, in order; one that does not read is `None`, so it is counted."""
    out = []
    for chunk in (body or "").split(ITEM_START)[1:]:
        t = TITLE.search(chunk)
        if not t:
            out.append(None)
            continue
        terms = {k: [text(x) for x in TERM.findall(v)] for k, v in TERMS_BLOCK.findall(chunk)}
        school, roles = text(t.group(3)), [r for r in terms.get("amet", []) if r]
        w = WHEN.search(chunk)
        out.append({
            "source": "opleht", "country": "EE", "ledger_id": f"opleht:{t.group(2)}", "id": t.group(2),
            "url": t.group(1), "title": ", ".join(roles) or school, "employer": school,
            "place": ", ".join(p for p in terms.get("maakond", []) if p) or None,
            "posted": w.group(1) if w else None,
        })
    return out


def cmd_list(a, get=fetch):
    _refusal.stop(REFUSED)          # before any request, the rules file's included
    rows, seen, broken, stated, n = [], set(), 0, None, 0
    for n in range(1, MAX_PAGES + 1):
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        if not SIDE.search(body or ""):
            die(f"{url}: not the «Pakun Tööd» side — the page changed; the job-seekers' side is never read.")
        s = STATED.search(body or "")
        stated = int(s.group(1)) if s else stated
        found = posts(body)
        if n == 1 and not found and stated != 0:
            die(f"{url}: HTTP 200 and no post read — the page changed shape.")
        for r in found:
            if r is None:
                broken += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                rows.append(r)
        if f'href="/tookuulutused/page/{n + 1}/"' not in (body or ""):
            break
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(rows)} post(s) read on {n} page(s)"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f", against the {stated} the list states." if stated is not None else "; the list stated no total."))
    if broken:
        note(f"{broken} post block(s) did not read and were skipped.")
    if stated is not None and len(rows) < stated:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Õpetajate Leht (Estonia): the teachers' weekly's posts — off by default, its terms refuse scraping in writing.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the employers' posts, page after page")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
