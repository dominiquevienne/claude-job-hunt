#!/usr/bin/env python3
"""Kariyer KKTC (`kariyerkktc.com`) — a Northern Cyprus job board on WordPress (theme Superio), read on its own job archive against the total it states, with the date of its newest posting.

  kariyerkktc.py list [--limit N]

A DORMANT BOARD, READ AS IT IS

`/jobs/` is the theme's `job_listing` archive. On 2026-12-08 02:30 UTC it states
«Tüm 0 sonuçları gösteriliyor» — all 0 results shown — and so does
`/jobs/page/2/`. Its feed `/jobs/feed/` still carries 10 old postings; the newest
is dated 2024-09-30 (`lastBuildDate` 2024-10-15). **A run that finds nothing says
«0 open today» with the date of the newest posting the feed knows: a zero is the
board's state, not a failure (#1398); a dormant board is still a board.**

THE WALK: `/jobs/`, then `/jobs/page/N/` while a page lists postings and its
pager links the next one. A posting is a link INSIDE the listing wrapper
(`jobs-listing-wrapper`), ON THIS HOST, to `/job/<slug>/` or
`?post_type=job_listing&p=<n>`. **The menu is never read**: on 2026-10-02 it
carried eleven `/job/<slug>` links, every one to the theme vendor's demo site
(`apusthemes.com/wp-demo/superio/`), not to this board (#725).

THE WITNESS: the archive's own «results-count» against the distinct postings
read; the feed's newest `pubDate` is printed beside it.

THE RECORD: the address, its slug or post number as id, the title as the
listing gives it. No contact; no posting page is opened. Rules: open, certain.
Requests go through `_gated` (#1607). Two seconds between requests.

Measured for #725, 2026-12-08 02:30–02:40 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import email.utils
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

HOST = "kariyerkktc.com"
BASE = "https://kariyerkktc.com"
FIRST = BASE + "/jobs/"
PAGE = BASE + "/jobs/page/{n}/"
FEED = BASE + "/jobs/feed/"
MAX_PAGES = 50
POSTING = re.compile(r'<a\b[^>]*href="(https://kariyerkktc\.com/(?:job/([^"/?#]+)/?|\?post_type=job_listing&(?:amp;|#038;)?p=(\d+)))"[^>]*>(.*?)</a>', re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working. The board lists 0 postings on
# 2026-12-08: the contract names the keys a posting carries when one is listed.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kariyerkktc] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html, application/rss+xml"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def stated(body):
    """The archive's own «results-count»: its last number is the total («Tüm 0 sonuçları gösteriliyor»)."""
    m = re.search(r'<div class="results-count">(.*?)</div>', body or "", re.S)
    nums = re.findall(r"\d+", text(m.group(1)) or "") if m else []
    return int(nums[-1]) if nums else None


def listing(body):
    """The listing wrapper only — never the menu, whose job links went to the theme vendor's demo."""
    part = (body or "").split('class="jobs-listing-wrapper', 1)
    if len(part) < 2:
        return None
    return re.split(r'<(?:nav|div)[^>]*class="[^"]*(?:pagination|apus-pagination)', part[1], maxsplit=1)[0]


def postings(body):
    out, seen = [], set()
    for url, slug, num, inner in POSTING.findall(listing(body) or ""):
        ident = slug or num
        title = text(inner)
        if not ident or not title or ident in seen:
            continue
        seen.add(ident)
        out.append({"source": "kariyerkktc", "country": "CYN", "ledger_id": f"kariyerkktc:{ident}", "id": ident,
                    "url": htmlmod.unescape(url).replace("&#038;", "&"), "title": title})
    return out


def newest(feed):
    dates = []
    for d in re.findall(r"<pubDate>([^<]+)</pubDate>", feed or ""):
        try:
            dates.append(email.utils.parsedate_to_datetime(d.strip()).date().isoformat())
        except (TypeError, ValueError):
            continue
    return (max(dates), len(dates)) if dates else (None, 0)


def cmd_list(a):
    rows, seen, page, total = [], set(), 1, None
    while page <= MAX_PAGES:
        url = FIRST if page == 1 else PAGE.format(n=page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            if listing(body) is None:
                die(f"{url}: HTTP 200 and no listing wrapper — the page changed shape.", EXIT_PARTIAL)
            total = stated(body)
        found = postings(body)
        for r in found:
            if r["id"] not in seen:
                seen.add(r["id"])
                rows.append(r)
        if not found or f'href="{PAGE.format(n=page + 1)}"' not in body:
            break
        page += 1
    code, feed = get(FEED)
    last, items = newest(feed) if code == 200 else (None, 0)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    when = f"the newest posting its feed knows is dated {last} ({items} in the feed)" if last else f"its feed gave no date (HTTP {code})"
    if not rows:
        note(f"0 open today{f' among the {items} read in its feed' if items else ''} — the archive states {total if total is not None else 'no count'}; {when}. "
             "A zero is the board's state, not a failure.")
    else:
        note(f"the job archive, {page} page(s): **{len(rows)} distinct posting(s) emitted**"
             + (f" ({a.limit} printed under --limit)" if a.limit else "") + f"; {when}.")
    if total is None:
        note("no «results-count» on the archive — nothing to compare.")
    elif total != len(rows):
        note(f"{len(rows)} read against the {total} the archive states — {abs(total - len(rows))} "
             + ("short." if total > len(rows) else "more."))


def main():
    p = argparse.ArgumentParser(description="Kariyer KKTC — its job archive against the total it states, with the newest date its feed knows; a dormant board says 0.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every posting the archive lists")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
