#!/usr/bin/env python3
"""Wenak, وظائف فلسطين (`www.wenak.ps/jobs`) — the jobs section of a Palestinian classifieds site, read on its server-rendered list, page after page, up to the last page its pager names.

  wenak.py list [--limit N] [--max-pages N]

THE LIST: `/jobs`, then `/jobs?page=N` — «وظائف فلسطين», server-rendered. Each row
`div.job-row-v9#job-<id>` gives the employer (the row's link text), the field, the
place (a governorate, «عن بعد» for remote), the posting date and, when the poster set
one, the deadline («اخر موعد للتقديم» / «Deadline»). **The title is printed only in
the row's own share links** — the mail subject «وينك من زمان - <title>»; it is read
there and nowhere else. The address is `/job/<id>.html`. On 2026-12-08 14:40–14:43 UTC:
**31 + 25 rows on 2 pages, 56 distinct**, dated 2026-10-08 to 2026-12-08.

THE WITNESS: the page states no count. The run prints the pages its pager named, the
pages read, the rows read and the repeats met — a pager that stops naming pages shows
as fewer pages, never as a larger list.

THE RECORD: id, address, title, employer, field, place, posted, deadline (ISO dates as
printed). **The description is never emitted** — posters write phone numbers and
addresses into it — and **no advert page is opened**. Rules: `User-agent: *` with an
empty `Disallow:` — open, certain. Requests go through `_gated` (#1607). Two seconds
between requests.

Measured for #1769, 2026-12-08 14:40–14:43 UTC.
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

HOST = "www.wenak.ps"
BASE = "https://www.wenak.ps"
LIST = BASE + "/jobs"
MAX_PAGES = 50
ROW = re.compile(r'<div class="job-row-v9[^"]*"\s+id="job-(\d+)">')
TITLE = re.compile(r"[?&](?:amp;)?su=وينك من زمان - (.*?)&(?:amp;)?body=", re.S)  # `&` bare (the page today) or escaped
EMPLOYER = re.compile(r'class="company-name">(.*?)</a>', re.S)
DETAIL = re.compile(r'<i class="([^"]+)"></i>\s*<span>(.*?)</span>', re.S)
DEADLINE = re.compile(r"(?:اخر موعد للتقديم|Deadline)\s*:\s*</strong>\s*(\d{4}-\d{2}-\d{2})")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PAGES = re.compile(r'href="https://www\.wenak\.ps/jobs\?page=(\d+)"')

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[wenak] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def rows(body):
    """One record per row; each row is read only up to the next row's opening tag."""
    out = []
    found = list(ROW.finditer(body or ""))
    for i, m in enumerate(found):
        block = body[m.end():found[i + 1].start() if i + 1 < len(found) else len(body)]
        vid = m.group(1)
        t = TITLE.search(block)
        e = EMPLOYER.search(block)
        det = {cls: text(v) for cls, v in DETAIL.findall(block)}
        posted = det.get("far fa-calendar-alt")
        d = DEADLINE.search(block)
        out.append({
            "source": "wenak", "country": "PS", "ledger_id": f"wenak:{vid}", "id": vid,
            "url": f"{BASE}/job/{vid}.html",
            "title": text(t.group(1)) if t else None,
            "employer": text(e.group(1)) if e else None,
            "field": det.get("fas fa-briefcase"),
            "place": det.get("fas fa-map-marker-alt"),
            "posted": posted if posted and DATE.match(posted) else None,
            "deadline": d.group(1) if d else None,
        })
    return out


def cmd_list(a):
    kept, seen, page, last, repeats = [], set(), 0, 1, 0
    while page < a.max_pages:
        page += 1
        url = LIST if page == 1 else f"{LIST}?page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if kept else EXIT_BROKEN)
        found = rows(body)
        if page == 1 and not found and 'class="job-listings"' not in (body or ""):
            die(f"{url}: HTTP 200 and no job list — the page changed shape.", EXIT_PARTIAL)
        last = max([last] + [int(n) for n in PAGES.findall(body or "")])
        new = 0
        for r in found:
            if r["id"] in seen:
                repeats += 1
                continue
            seen.add(r["id"])
            kept.append(r)
            new += 1
        if not new or page >= last:
            break
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the jobs section, {page} page(s) read of {last} its pager named: **{len(kept)} distinct advert(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + (f"; the walk stopped at --max-pages {a.max_pages}" if page >= a.max_pages and page < last else "") + ".")
    untitled = sum(1 for r in kept if not r["title"])
    if untitled:
        note(f"{untitled} row(s) carry no title in their share links — emitted with `title: null`, never guessed.")
    note("the page states no count — nothing to compare" + ("; a zero here has no witness." if not kept else "."))   # #2366


def main():
    p = argparse.ArgumentParser(description="Wenak (Palestine) — the jobs section of the classifieds site, page by page; no advert page, no description, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every advert the jobs section shows")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
