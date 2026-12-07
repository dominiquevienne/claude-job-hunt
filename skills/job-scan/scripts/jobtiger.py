#!/usr/bin/env python3
"""JobTiger (`www.jobtiger.bg`) — Bulgaria's second large generalist, read on its own list against its own count.

  jobtiger.py list [--limit N]

THE LIST COUNTS ITSELF, IN WINDOWS-1251

`/obiavi-za-rabota/` states «1319 активни обяви от 100 компании»
(2026-12-07 17:10 UTC) and serves 12 cards a page, paged by
`?ln=2&_page=N` to page 110. The body is windows-1251, declared in its
headers — `_decode.decode_body` honours it (read as UTF-8 the titles are
mojibake). The walk follows the pager to the last page it links.

THE RULES: `*` open (`/jobs`, `/CV`, `/searchCV`, the `keyword=` queries
and the click-through scripts refused). A separate group names `ClaudeBot`
(and `meta-externalagent`) with `Crawl-Delay: 10`; **`Claude-User` is not
named**, so the `*` group decides what is open (a named ClaudeBot group
does not bind Claude-User, decision of 2026-09-07). **The pace is the
ClaudeBot group's**: the repo's guard reads its `Crawl-Delay: 10` for our
client and `_pace` honours it — 110 pages, about 18 minutes a run. The
conservative reading is kept.

THE WITNESS: the list's own «N активни обяви» against the distinct
postings read. The job sitemap `sitemap_jobs_0.xml` (1 229 addresses on
06:45 UTC) is not walked: the list carries the record.

THE RECORD, FROM THE CARD (`a.jt-card`): the posting id (the number in
`/obiavi-za-rabota/<slug>-<id>-<n>`), title, address, employer, place, the
card's date («07.12.2026» → ISO). The card carries no contact; the posting
page is not fetched. Requests go through `_gated` (#1607).

Measured for #1482 (opened under #1364), 2026-12-07 17:05–17:20 UTC.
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

HOST = "www.jobtiger.bg"
BASE = "https://www.jobtiger.bg"
LIST = BASE + "/obiavi-za-rabota/"
CARD_RE = re.compile(r'<a href="(/obiavi-za-rabota/[a-z0-9-]+?-(\d+)-\d+)" class="jt-card"[^>]*>(.*?)</a>', re.S)
STATED_RE = re.compile(r"(\d[\d\s ]*)\s*активни\s+обяви")
PAGE_RE = re.compile(r"[?&]_page=(\d+)")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards of
# the run of 2026-12-07 17:20 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobtiger] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "bg,en;q=0.5"})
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
    m = re.fullmatch(r"\s*(\d{1,2})\.(\d{1,2})\.(\d{4})\s*", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def cards(body):
    out = []
    for path, ident, c in CARD_RE.findall(body or ""):
        title = re.search(r'<h3 class="jt-card__title">(.*?)</h3>', c, re.S)
        comp = re.search(r'<div class="jt-card__company">(.*?)</div>', c, re.S)
        loc = re.search(r'<div class="jt-card__location">(.*?)</div>', c, re.S)
        date = re.search(r'<div class="date">(.*?)</div>', c, re.S)
        out.append({
            "source": "jobtiger", "country": "BG", "ledger_id": f"jobtiger:{ident}", "id": ident,
            "url": BASE + path,
            "title": text(title.group(1)) if title else None,
            "employer": text(comp.group(1)) if comp else None,
            "place": text(loc.group(1)) if loc else None,
            "posted": iso(text(date.group(1))) if date else None,
        })
    return out


def last_page(body):
    pages = [int(n) for n in PAGE_RE.findall(htmlmod.unescape(body or ""))]
    return max(pages) if pages else 1


def cmd_list(a):
    rows, seen, raw, page, last, stated = [], set(), 0, 1, 1, None
    while True:
        url = LIST if page == 1 else f"{LIST}?ln=2&_page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            m = STATED_RE.search(text(body) or "")
            stated = int(re.sub(r"\D", "", m.group(1))) if m else None
        last = max(last, last_page(body))
        found = cards(body)
        if not found:
            if page == 1:
                die(f"{url}: HTTP 200 and no card — the page changed shape (or the charset was not honoured).", EXIT_PARTIAL)
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
        if page >= last:
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} card(s) over {page} of the {last} page(s) the pager links; **{len(rows)} distinct posting(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is None:
        note("the list states no «N активни обяви» this run — no witness.")
    elif stated == len(rows):
        note(f"{len(rows)} read, the list states {stated} — equal.")
    else:
        note(f"{len(rows)} read, the list states {stated} — {abs(stated - len(rows))} "
             + ("short" if stated > len(rows) else "more than it states") + "; the list moves while it is walked.")


def main():
    p = argparse.ArgumentParser(description="JobTiger — /obiavi-za-rabota/ walked to the last page its pager links (windows-1251 honoured); «N активни обяви» is the witness.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every active posting on the list")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
