#!/usr/bin/env python3
"""South Korea, Wanted (`www.wanted.co.kr`) — the IT-leaning board: **a sample**, the first 20 cards of `/wdlist`, the one
page of its list that is open to us (#1473).

  wanted.py list [--limit N]

OFF BY DEFAULT: the publisher refuses automated collection in writing (terms, below). Nothing is sent, not even for the
rules, until the user writes `boards.wanted.terms_acknowledged: true` in their own config (owner, Q46/Q48).

WHY A SAMPLE (measured 2026-12-24): `/wdlist` now server-renders 20 job cards (it rendered none on 2026-12-08). It prints
no count, no pager and no link to a further page; the rest of the list is loaded as the reader scrolls, from `/api/`,
which `robots.txt` refuses in writing (`Disallow: /api/`), as it refuses `/search`. **So a run reads ONE page, and says
every time that it read the first 20 of a list it cannot page.** `/api/` and `/search` are refused here before any
request, whatever the user's config says, and no advert page is opened.

THE RECORD (the card's own attributes and text): id (the position id), address `/wd/<id>`, title, employer, the company
id, the category id, the employment type as Wanted spells it (`regular`, `intern`…), the place and the experience asked
as printed («서울 종로구 · 경력 4-6년»), the referral reward as printed, country KR.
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
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "www.wanted.co.kr"
BASE = f"https://{HOST}"
LIST = f"{BASE}/wdlist"
AGENTS = ("claude-user",)
NEVER = ("/api/", "/search")     # refused in writing by robots.txt; the list's other pages live there

REFUSED = {"board": "wanted", "host": "www.wanted.co.kr", "by": "terms", "clause": "제19조 7",
           "says": "\"회원\"은 \"회사\"의 사전 허락 없이 자동화된 수단(예: 매크로 프로그램, 로봇(봇), 스파이더, 스크래퍼 등)을 "
                   "이용하여 … 서비스에 게재된 다른 회원의 아이디(ID), 게시물 등을 수집하거나 … 시도하지 않아야 한다",
           "means": "without the company's prior leave, a member may not use automated means (macro programs, robots, "
                    "spiders, scrapers) to collect the IDs, posts and the like that other members have put on the service.",
           "note": "article 19 (the member's duties), item 7; article 21 gives general damages for a breach, and no sum is "
                   "stated",
           "at": "https://www.wanted.co.kr/terms", "read": "2026-12-24"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[wanted] {msg}", file=sys.stderr)


def never(url):
    path = urllib.parse.urlsplit(url or "").path
    return any(path == p.rstrip("/") or path.startswith(p) for p in NEVER)   # prefixes, as robots.txt reads them


def gate(url):
    """Off by default first, then the two refused paths, then the rules, then the one address this sample asks."""
    _refusal.stop(REFUSED)
    if never(url):
        die(f"{url}: under `/api/` or `/search`, refused in writing by robots.txt — never sent", EXIT_REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if url != LIST:
        die(f"{url}: not `/wdlist`, the one page this sample reads — never sent", EXIT_REFUSED)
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


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


CARD = re.compile(r'<div data-cy="job-card"[^>]*>(.*?)</li>', re.S)


def attr(blk, name):
    m = re.search(rf'data-{name}="([^"]*)"', blk)
    return text(m.group(1)) if m else None


def span(blk, cls):
    m = re.search(rf'<span class="[^"]*{cls}[^"]*">(.*?)</span>', blk, re.S)
    return text(m.group(1)) if m else None


def cards(body):
    """`[(id, record | None)]` in page order."""
    out = []
    for blk in CARD.findall(body or ""):
        href = re.search(r'<a href="/wd/(\d{1,12})"', blk)
        pid = attr(blk, "position-id")
        title = attr(blk, "position-name") or span(blk, "JobCard__body__position")
        employer = attr(blk, "company-name") or span(blk, "CompanyNameWithLocationPeriod__company")
        if not (href and pid == href.group(1) and title and employer):
            out.append((href.group(1) if href else None, None))
            continue
        where = span(blk, "CompanyNameWithLocationPeriod__location")
        place, _, experience = (where or "").partition(" · ")
        out.append((pid, {
            "source": "wanted", "ledger_id": f"wanted:{pid}", "id": pid, "url": f"{BASE}/wd/{pid}", "title": title,
            "employer": employer, "company_id": attr(blk, "company-id"), "category_id": attr(blk, "job-category-id"),
            "employment_type": attr(blk, "position-employment-type"), "place": place or None, "experience": experience or None,
            "reward": span(blk, "JobCard__thumb__reward__text"), "country": "KR",
        }))
    return out


def cmd_list(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    got = cards(body)
    if not got:
        die(f"{LIST}: HTTP 200, no job card — the page changed.")
    rows, broken, seen = [], 0, set()
    for ident, r in got:
        if ident is not None and ident in seen:
            continue
        if ident is not None:
            seen.add(ident)
        if r is None:
            broken += 1
        else:
            rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(rows)} advert(s): the first {len(got)} of a list it can't page — the rest loads from /api/, which "
         f"robots.txt refuses; no count is stated" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no address, id, title or employer).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="South Korea, Wanted: a sample of 20 adverts (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first page of /wdlist, the only one open")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
