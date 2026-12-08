#!/usr/bin/env python3
"""Zaposlitev.info (`zaposlitev.info`) — a Slovenian job board on WordPress (WPJobBoard), read on its own job list, page after page, against the job sitemaps its rules declare.

  zaposlitevinfo.py list [--limit N] [--max-pages N]

THE LIST: `/prosta-delovna-mesta/`, then `/prosta-delovna-mesta/page/N/` while the
pager carries a «next» link (`class="next page-numbers"`). A posting is a card
`<a class="job-link custom-wpjb-card" href="https://zaposlitev.info/delo/<slug>/">`
— 15 a page; on 2026-12-08 10:18 UTC, 29 pages, 28 × 15 + 3 = 423 cards. Each card
gives the title (`wpjb-line-major`), the employer (`wpjb-sub`), the place and the
employment type (`tag location`, `tag type`), the category (its `wpjb-category-<x>`
class) and, when the card has a logo, the board's own job number in the logo's
path (`/wpjobboard/job/<n>/` — the JobPosting's `identifier` on the advert page).

THE WITNESS: the site states no count. Its rules declare `sitemap_index.xml`,
which names `job-sitemap1…N.xml`; their `/delo/<slug>/` entries (the archive
`/delo/` itself excluded) are the second, independent enumeration — 424 on
2026-12-08 against 438 the day before: **the sitemaps drop expired adverts**, and
the oldest entry still listed (lastmod 2026-10-21) has a `validThrough` of
2026-12-20 on its page. The run prints both counts and both differences, and
joins each card to its sitemap `lastmod` (`updated`).

THE RULES (456 B): `/` open to `*`; `/wp-json/`, `/?rest_route=`, `/zivljenjepis/`
and `/baza-cv/` (the CV base) refused — **none is ever requested here**; no advert
page is opened either. Requests go through `_gated` (#1607). Two seconds between
requests.

THE RECORD: id (the slug), address, title, employer, place, employment type,
category, job number when the card shows it, sitemap `lastmod`. **Never
emitted**: the card's description excerpt (`wpjb-desc`), which is free text a
poster may fill with a contact.

Measured for #1434, 2026-12-08 10:15–10:20 UTC.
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

HOST = "zaposlitev.info"
BASE = "https://zaposlitev.info"
FIRST = BASE + "/prosta-delovna-mesta/"
INDEX = BASE + "/sitemap_index.xml"
MAX_PAGES = 60
CARD = re.compile(r'<a\b[^>]*class="job-link[^"]*"[^>]*href="(https://zaposlitev\.info/delo/([^"/?#]+)/)"[^>]*>(.*?)</a>', re.S)
NEXT = re.compile(r'<a\b[^>]*class="next page-numbers"[^>]*href="(https://zaposlitev\.info/prosta-delovna-mesta/page/(\d+)/)"')
JOB_SITEMAP = re.compile(r"<loc>\s*(https://zaposlitev\.info/job-sitemap\d*\.xml)\s*</loc>")
SITEMAP_ENTRY = re.compile(r"<url>\s*<loc>\s*https://zaposlitev\.info/delo/([^<\s/?#]+)/\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?", re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the cards of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zaposlitevinfo] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html, application/xml"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def span(inner, cls):
    m = re.search(r'<span class="[^"]*\b' + re.escape(cls) + r'\b[^"]*">(.*?)</span>', inner, re.S)
    return text(m.group(1)) if m else None


def card(url, slug, inner):
    """One card, the description excerpt (`wpjb-desc`) cut off before anything is read."""
    head = inner.split('class="wpjb-desc', 1)[0]
    cat = re.search(r'\bwpjb-category-([a-z0-9-]+)', head)
    num = re.search(r'/wpjobboard/job/(\d+)/', head)
    return {
        "source": "zaposlitevinfo", "country": "SI", "ledger_id": f"zaposlitevinfo:{slug}", "id": slug,
        "url": url,
        "title": span(head, "wpjb-line-major"),
        "employer": span(head, "wpjb-sub"),
        "place": span(head, "location"),
        "employment_type": span(head, "type"),
        "category": cat.group(1) if cat else None,
        "job_number": num.group(1) if num else None,
        "updated": None,
    }


def sitemaps():
    """{slug: lastmod date} over every job sitemap the declared index names; None when unread."""
    code, body = get(INDEX)
    if code != 200:
        return None, f"the sitemap index answered HTTP {code}"
    maps = sorted(set(JOB_SITEMAP.findall(body)))
    if not maps:
        return None, "the sitemap index names no job sitemap"
    out = {}
    for u in maps:
        code, body = get(u)
        if code != 200:
            return None, f"{u} answered HTTP {code}"
        for slug, lastmod in SITEMAP_ENTRY.findall(body):
            out[slug] = (lastmod or "")[:10] or None
    return out, f"{len(maps)} job sitemap(s)"


def cmd_list(a):
    rows, seen, url, pages, repeats = [], set(), FIRST, 0, 0
    while url and pages < a.max_pages:
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if rows else EXIT_BROKEN)
        pages += 1
        found = CARD.findall(body)
        if pages == 1 and not found:
            die(f"{url}: HTTP 200 and no job card — the page changed shape.", EXIT_PARTIAL)
        for u, slug, inner in found:
            if slug in seen:
                repeats += 1
                continue
            seen.add(slug)
            rows.append(card(u, slug, inner))
        m = NEXT.search(body)
        url = m.group(1) if (m and found) else None
    sm, how = sitemaps()
    if sm is not None:
        for r in rows:
            r["updated"] = sm.get(r["id"])
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the job list, {pages} page(s): **{len(rows)} distinct posting(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + (f"; the walk stopped at --max-pages {a.max_pages} with a next page still linked" if url else "") + ".")
    if sm is None:
        note(f"no witness: {how}.")
        return
    only_list, only_map = seen - set(sm), set(sm) - seen
    note(f"the site states no count; its {how} list {len(sm)} advert(s) — "
         + ("the same set." if not only_list and not only_map else
            f"{len(only_list)} listed but not in the sitemaps, {len(only_map)} in the sitemaps but not listed."))


def main():
    p = argparse.ArgumentParser(description="Zaposlitev.info (Slovenia) — its job list page by page, against the job sitemaps its rules declare; no description, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every posting the job list shows")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
