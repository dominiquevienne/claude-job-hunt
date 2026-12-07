#!/usr/bin/env python3
"""JobKorea (`www.jobkorea.co.kr`) — Korea's largest private board (204 155 postings named by the country page), read through its own keyword search. Readable by query, NOT whole.

  jobkorea.py list --keyword <words> [--max-pages N] [--limit N]

THE RULES NAME US; THE BOARD IS TOO LARGE TO SWEEP

The rules (4 974 B) give `Claude-User` its own group: `/` open, account,
login and recruiter paths refused; `/Search/`, `/recruit/joblist` and the
posting pages `/Recruit/GI_Read/<n>` open, certain. The board is read like
Saramin's (#1472), a question at a time: `/Search/?stext=<words>&
tabType=recruit&Page_No=N` states its own total — «총 2,114 건» for
`python` at 17:00 UTC (the page title says 2 116 the same second; the
in-page figure is taken) — and serves 20 cards a page (Next.js, a
`CardJob` component each).

**Its output never claims the board**: every run prints «a keyword's view
of JobKorea, not the board», walks to `--max-pages` (25 by default: 500
cards) and names what lies beyond.

THE WITNESS: the search's «총 N 건» against the distinct postings read
(`GI_Read/<n>`), the part beyond the cap named.

THE RECORD, FROM THE CARD: the posting id, title, the posting's address
(`/Recruit/GI_Read/<n>`, without the search's tracking query), employer,
place, and the card's other conditions as written (sectors, career,
education, contract, deadline). The posting page is not fetched; the card
carries no contact. Requests go through `_gated` (#1607), one a second.

Measured for #1471 (opened under #1376), 2026-12-07 16:58–17:10 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import math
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

HOST = "www.jobkorea.co.kr"
BASE = "https://www.jobkorea.co.kr"
SEARCH = BASE + "/Search/"
PER_PAGE = 20
MAX_PAGES = 25
CARD_MARK = 'data-sentry-component="CardJob"'
TOTAL_RE = re.compile(r"총\s*([\d,]+)\s*건(?!의)")
READ_RE = re.compile(r'<a href="https://www\.jobkorea\.co\.kr/Recruit/GI_Read/(\d+)[^"]*"[^>]*>(.*?)</a>', re.S)
SPAN_RE = re.compile(r"<span[^>]*>([^<]{1,120})</span>")
NOISE = {"스크랩", "즉시지원", "홈페이지 지원"}

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards of
# one keyword search (2026-12-07 17:05 UTC, `python`). Readable by query, not whole.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobkorea] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "ko,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def cards(body):
    out = []
    for c in (body or "").split(CARD_MARK)[1:]:
        anchors = [(i, text(t)) for i, t in READ_RE.findall(c)]
        named = [(i, t) for i, t in anchors if t]
        if not named:
            continue
        ident, title = named[0]
        employer = named[1][1] if len(named) > 1 else None
        spans = [s for s in (text(x) for x in SPAN_RE.findall(c)) if s and s not in NOISE]
        # the spans run: [badge], title, employer, place, sectors, conditions…
        after = spans[spans.index(employer) + 1:] if employer in spans else []
        out.append({
            "source": "jobkorea", "country": "KR", "ledger_id": f"jobkorea:{ident}", "id": ident,
            "url": f"{BASE}/Recruit/GI_Read/{ident}",
            "title": title,
            "employer": employer,
            "place": after[0] if after else None,
            "conditions": after[1:],
        })
    return out


def search_url(keyword, page):
    return SEARCH + "?" + urllib.parse.urlencode({"stext": keyword, "tabType": "recruit", "Page_No": page})


def th(n):
    return f"{n:,}".replace(",", " ")


def cmd_list(a):
    if not (a.keyword or "").strip():
        die("--keyword is required: JobKorea is read by query, never whole.")
    rows, seen, stated, page, pages = [], set(), None, 1, None
    while True:
        url = search_url(a.keyword, page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            # the title says «총 2,116건의 검색결과»; the in-page figure is «총 2,114 건» — `(?!의)` takes the latter
            m = TOTAL_RE.search(text(body) or "")
            stated = int(m.group(1).replace(",", "")) if m else None
            pages = min(math.ceil((stated or 0) / PER_PAGE), a.max_pages)
        found = cards(body)
        new = 0
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
            new += 1
        if not found or not new or page >= (pages or 1):
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"a keyword's view of JobKorea, not the board: «{a.keyword}» — {page} page(s) read, "
         f"**{th(len(rows))} distinct posting(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is None:
        note("the search states no «총 N 건» this run — no witness.")
    elif stated == len(rows):
        note(f"{th(len(rows))} read, the search states {th(stated)} — equal.")
    elif stated > len(rows) and page >= a.max_pages:
        note(f"{th(len(rows))} read of the {th(stated)} the search states — {th(stated - len(rows))} beyond --max-pages {a.max_pages}, not read.")
    else:
        note(f"{th(len(rows))} read, the search states {th(stated)} — {th(abs(stated - len(rows)))} "
             + ("short" if stated > len(rows) else "more than it states") + "; the list moves while it is walked.")


def main():
    p = argparse.ArgumentParser(description="JobKorea — its own keyword search, the search's «총 N 건» as witness. Readable by query, never whole.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the postings one keyword search returns")
    s.add_argument("--keyword", required=True)
    s.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
