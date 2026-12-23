#!/usr/bin/env python3
"""Port of Belize Limited, «Vacancies» (`portofbelize.com`, Belize): the port operator's own vacancy posts, read
from the WordPress category over HTTP. A single employer. Issue #2694.

  portofbelize.py list [--limit N]

THE RULES (`robots.txt`, 200, 117 B, 2026-12-22): `*` refuses only `/wp-admin/`. No crawl delay; 2 s is ours. The
request goes out under Claude-User.

THE TERMS: `/` links no terms page; «Privacy Policy» in its footer is plain text, not a link (read 2026-12-22):
`none-found`.

THE ROUTE: `/index.php/category/vacancies/` lists the posts filed under «Vacancies», each with its title, its post
page and its publication time (`<time datetime>`). The category states no count; when it has more than one page it
links `…/vacancies/page/<n>/`, and the next page read is the lowest-numbered page linked and not yet read, so no path
is composed. The post pages are not requested.

THE RECORD: the post id is its path; title, publication date and the excerpt the list shows. The posts carry no
closing date on the list, so every post is emitted with its date and the run says how old the newest and oldest are.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "portofbelize.com"
BASE = f"https://{HOST}"
LIST = "/index.php/category/vacancies/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
POST_RE = re.compile(r'(?s)<article\b[^>]*>(.*?)</article>')
TITLE_RE = re.compile(r'(?s)<h\d class="entry-title">\s*<a href="(https://portofbelize\.com(/index\.php/\d{4}/\d{2}/\d{2}/'
                      r'[a-z0-9-]+/))">(.*?)</a>')
TIME_RE = re.compile(r'<time class="entry-date" datetime="([^"]+)"')
PAGE_RE = re.compile(r'href="https://portofbelize\.com/index\.php/category/vacancies/page/(\d+)/"')
MAX_PAGES = 30
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[portofbelize] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if parts.query or not re.fullmatch(re.escape(LIST) + r"(?:page/\d+/)?", parts.path):
        die(f"{url}: only the category and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def record(block):
    """One post of the category → the record, or None when it cannot be named."""
    m = TITLE_RE.search(block)
    if not m or not text(m.group(3)):
        return None
    t = TIME_RE.search(block)
    body = re.search(r'(?s)<div class="entry-body">.*?</h\d>(.*?)</div>', block)
    return {
        "source": "portofbelize", "country": "BZ", "ledger_id": f"portofbelize:{m.group(2)}", "id": m.group(2),
        "title": text(m.group(3)), "employer": "Port of Belize Limited",
        "published": t.group(1) if t else None,
        "excerpt": (text(body.group(1)) or None) if body else None,
        "url": m.group(1),
    }


def cmd_list(a):
    url, read, linked, seen, emitted, bad, pages, current, dates = BASE + LIST, set(), set(), set(), 0, 0, 0, 1, []
    while url and pages < MAX_PAGES:
        code, page = request(url)
        pages += 1
        read.add(current)
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        for block in POST_RE.findall(page):
            r = record(block)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if r["published"]:
                dates.append(r["published"][:10])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        linked |= {int(n) for n in PAGE_RE.findall(page)}
        left = sorted(linked - read - {1})
        url, current = (f"{BASE}{LIST}page/{left[0]}/", left[0]) if left else (None, None)
    span = f"published {min(dates)} to {max(dates)}" if dates else "no publication date"
    note(f"{emitted} emitted, {bad} posts that do not read, {len(seen)} distinct over {pages} page(s); {span}; "
         f"{len(seen) - len(dates)} undated")
    note("the category and the pages it links; it states no count and its posts no closing date; no post page is read.")
    if bad or url or not seen:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Port of Belize (Belize) — the «Vacancies» posts. Issue #2694.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the category (1 request a page)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
