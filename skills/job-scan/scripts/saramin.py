#!/usr/bin/env python3
"""Saramin (`www.saramin.co.kr`) — one of Korea's two largest boards, read through its own keyword search. Readable by query, NOT whole.

  saramin.py list --keyword <words> [--max-pages N] [--limit N]

A BOARD TOO LARGE TO SWEEP, READ ONE QUESTION AT A TIME

No route gives the whole board with its own count (measured 2026-12-07
16:1x UTC): the two declared sitemaps hold salary, report and company pages
and no posting; `/zf_user/jobs/list/domestic` serves 78 promoted postings
and loads its list by JavaScript; the search without a keyword states
«총 0건». **With a keyword the search states its own total** — «총 2,635건»
for `python` at 16:40 UTC — and serves 40 cards a page,
`recruitPage=N&recruitPageCount=40`, newest first (`recruitSort=reg_dt`).

So this adapter answers a question, never the board: the run walks the
pages of one search, up to `--max-pages` (25 by default: 1 000 cards), and
says how many of the search's total it read. **Its output never claims the
board**: every run prints «a keyword's view of Saramin, not the board». The
78 promoted postings of `/domestic` are not read and are no witness.

THE WITNESS: the search's own «총 N건» against the distinct postings read
(`rec_idx`), the difference named — the cap, or the list moving.

THE RECORD, FROM THE CARD: the posting id (`rec_idx`), title, the posting's
address (`/zf_user/jobs/relay/view?rec_idx=<n>`, without the search's
tracking query), employer, place, career, education, contract, sectors,
registration date («등록일 26/12/07» → ISO), deadline as written («채용시»:
until filled). The posting page is not fetched; the card carries no
contact. Rules (2 849 B) open `/zf_user/search/recruit` to `*`; requests go
through `_gated` (#1607), one a second.

Measured for #1472 (opened under #1376), 2026-12-07 16:10–16:50 UTC.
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

HOST = "www.saramin.co.kr"
BASE = "https://www.saramin.co.kr"
SEARCH = BASE + "/zf_user/search/recruit"
PER_PAGE = 40
MAX_PAGES = 25
CARD_SPLIT_RE = re.compile(r'<div class="item_recruit"[^>]*\bvalue="(\d+)"')
TOTAL_RE = re.compile(r"총\s*([\d,]+)\s*건")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards of
# one keyword search (2026-12-07 16:45 UTC, `python`). Readable by query, not whole: a run answers
# a keyword, and says so; no run claims the board.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[saramin] {msg}", file=sys.stderr)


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
        with _gated.urlopen(req, timeout=90) as r:   # 2.4 MB pages; 60 s timed out once (16:52 UTC)
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def spans(markup):
    return [t for t in (text(x) for x in re.findall(r"<span[^>]*>(.*?)</span>", markup or "", re.S)) if t]


def cards(body):
    out = []
    parts = CARD_SPLIT_RE.split(body or "")
    # [before, id1, body1, id2, body2, ...]
    for ident, c in zip(parts[1::2], parts[2::2]):
        t = re.search(r'<h2 class="job_tit">\s*<a[^>]*title="([^"]*)"', c, re.S)
        corp = re.search(r'<strong class="corp_name">(.*?)</strong>', c, re.S) or re.search(r'class="corp_name">(.*?)</(?:strong|div)>', c, re.S)
        cond = re.search(r'<div class="job_condition">(.*?)</div>', c, re.S)
        sector = re.search(r'<div class="job_sector">(.*?)</div>', c, re.S)
        day = re.search(r"등록일\s*(\d{2})/(\d{2})/(\d{2})", c)
        deadline = re.search(r'<span class="date">(.*?)</span>', c, re.S)
        cs = spans(cond.group(1)) if cond else []
        place = " ".join(x for x in cs[:1] + [s for s in cs[1:2] if not re.search(r"경력|신입|졸|무관", s)]) if cs else None
        out.append({
            "source": "saramin", "country": "KR", "ledger_id": f"saramin:{ident}", "id": ident,
            "url": f"{BASE}/zf_user/jobs/relay/view?rec_idx={ident}",
            "title": htmlmod.unescape(t.group(1)).strip() if t else None,
            "employer": text(corp.group(1)) if corp else None,
            "place": place or None,
            "conditions": cs,
            "sectors": [s for s in (text(x) for x in re.findall(r"<a[^>]*>(.*?)</a>", sector.group(1), re.S)) if s] if sector else [],
            "posted": f"20{day.group(1)}-{day.group(2)}-{day.group(3)}" if day else None,
            "deadline": text(deadline.group(1)) if deadline else None,
        })
    return out


def search_url(keyword, page):
    q = {"searchword": keyword, "searchType": "search", "recruitPage": page, "recruitPageCount": PER_PAGE, "recruitSort": "reg_dt"}
    return SEARCH + "?" + urllib.parse.urlencode(q)


def th(n):
    return f"{n:,}".replace(",", " ")


def cmd_list(a):
    if not (a.keyword or "").strip():
        die("--keyword is required: without one the search states «총 0건» — Saramin is read by query, never whole.")
    rows, seen, stated, page, pages = [], set(), None, 1, None
    while True:
        url = search_url(a.keyword, page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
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
    note(f"a keyword's view of Saramin, not the board: «{a.keyword}» — {page} page(s) read, "
         f"**{th(len(rows))} distinct posting(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is None:
        note("the search states no «총 N건» this run — no witness.")
    elif stated == len(rows):
        note(f"{th(len(rows))} read, the search states {th(stated)} — equal.")
    elif stated > len(rows) and page >= a.max_pages:
        note(f"{th(len(rows))} read of the {th(stated)} the search states — {th(stated - len(rows))} beyond --max-pages {a.max_pages}, not read.")
    else:
        note(f"{th(len(rows))} read, the search states {th(stated)} — {th(abs(stated - len(rows)))} "
             + ("short" if stated > len(rows) else "more than it states") + "; the list moves while it is walked.")


def main():
    p = argparse.ArgumentParser(description="Saramin — its own keyword search, the search's «총 N건» as witness. Readable by query, never whole.")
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
