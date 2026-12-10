#!/usr/bin/env python3
"""RecruitIreland (`www.recruitireland.com`, Ireland), the Irish Times group's board: `/search/jobs`
and the `?query=&page=N` pager it writes, followed until no page names a new one.

  recruitireland.py list [--limit N]

THE RULES (#2011): both tokens fall under `*`, which allows `/search/jobs` and the adverts. Never
asked: `/account/…` (save, sign-in), `/employer/…`, CV pages — refused in `gate()` before any
request. Every URL is guarded with `agents=("claude-user",)`. **5 s between requests**: at 2 s the host
answered HTTP 429 on pages 15 and 16 (2026-12-09 20:10Z). A 429 page is named as unread and not retried;
the run exits partial (6).

THE ROUTE: the list prints «N jobs found» and 15 cards a page, each a block whose `onclick` names
the advert `/company/<slug>/job/<slug>-<id>`, and writes its pager `?query=&page=N` (to 22 on
2026-12-09). The walk follows the pages written; no number is composed. Adverts are read from the
list only.

THE RECORD comes from the card, each field next to the icon the board gives it: place
(`icon-location`), workplace (`icon-building`), hours (`icon-briefcase`), salary as shown
(`icon-money`), age as shown (`icon-calendar`, «1 hour ago»); the employer is the logo's `alt`.
Every advert a page shows carries a «save» link (`/account/job/<id>/save`, never followed); an id
there that no card yields is counted and named, so a card shape the pattern misses is never silent.
**The pages show fewer adverts than the heading states**: on 2026-12-09 20:13Z, 308 distinct across
the 22 pages against «321 jobs found», every one of them read. The run line prints both.
**The excerpt (`line-clamp-2`) is never emitted** (#75). The board writes no close date, and it keeps
old adverts listed: on 2026-12-09, 97 of 308 were shown as 3 to 9 months old. **So an advert posted more than
`--max-age` days ago (60 by default) is counted apart and not emitted.** «N weeks ago» counts as 7N days, its
most recent reading; «N months ago» as 30N+29, so «1 month» is emitted and «2 months» is not. An age that does
not read is emitted and counted.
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
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.recruitireland.com"
BASE = f"https://{HOST}"
LIST = BASE + "/search/jobs"
NEVER = ("/account/", "/employer/", "/cv")
CARD = re.compile(r'<div class="rounded bg-2-grey-50 p-5[^"]*" onclick="window\.location\.href = \'([^\']+)\' ">(.*?)'
                  r'(?=<div class="rounded bg-2-grey-50 p-5|\Z)', re.S)
ICONS = (("location", "icon-location"), ("workplace_as_shown", "icon-building"), ("hours_as_shown", "icon-briefcase"),
         ("salary_as_shown", "icon-money"), ("posted_as_shown", "icon-calendar"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "workplace_as_shown",
        "hours_as_shown", "salary_as_shown", "posted_as_shown")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[recruitireland] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if any(parts.path.startswith(x) for x in NEVER):
        die(f"{url}: never asked (#2011)", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)   # 2 s drew HTTP 429 on pages 15 and 16 (2026-12-09 20:10Z)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en-IE"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def age_days(shown):
    """«2 weeks ago» → 14; None when no age reads."""
    m = re.fullmatch(r"(?:an?|(\d+))\s+(second|minute|hour|day|week|month|year)s?\s+ago", (shown or "").strip().lower())
    if not m:
        return 0 if (shown or "").strip().lower() in ("just now", "today") else None
    n = int(m.group(1) or 1)
    return {"second": 0, "minute": 0, "hour": n // 24, "day": n, "week": 7 * n, "month": 30 * n + 29, "year": 365 * n}[m.group(2)]


def stated(page):
    m = re.search(r"<span>\s*([\d,]+)\s+jobs? found\s*</span>", page)
    return int(m.group(1).replace(",", "")) if m else None


def cards(page):
    out = []
    for url, block in CARD.findall(page):
        m = re.fullmatch(r"https://www\.recruitireland\.com/company/[^/]+/job/[^/]*?-(\d+)", url)
        t = re.search(r'<h2[^>]*>\s*<a href="' + re.escape(url) + r'">(.*?)</a>', block, re.S)
        if not m or not t:
            out.append(None)
            continue
        rec = {"id": m.group(1), "url": url, "title": text(t.group(1)) or None}
        alt = re.search(r'<img [^>]*alt="([^"]*)"', block)
        rec["employer"] = text(alt.group(1)) if alt and alt.group(1).strip() else None
        for key, icon in ICONS:
            f = re.search(r'<i class="' + icon + r'[^"]*"></i>\s*<span[^>]*>(.*?)</span>', block, re.S)
            rec[key] = (text(f.group(1)) or None) if f else None
        out.append(rec)
    return out


def pages_named(page):
    return {int(n) for n in re.findall(r'href="https://www\.recruitireland\.com/search/jobs\?query=&amp;page=(\d+)"', page)}


def cmd_list(a, get=None):
    get = get or fetch
    seen, emitted, dup, missed, unread, count, shown_all = set(), 0, 0, 0, [], None, set()
    old, undated = 0, 0
    todo, done = [1], set()
    while todo:
        n = todo.pop(0)
        done.add(n)
        url = LIST if n == 1 else f"{LIST}?query=&page={n}"
        code, page = get(url)
        got = cards(page) if code == 200 else []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            continue
        if n == 1:
            count = stated(page)
        todo = sorted(set(todo) | (pages_named(page) - done))
        # every advert the page shows has a «save» link; one the card pattern did not read is counted
        shown = set(re.findall(r"/account/job/(\d+)/save", page))
        shown_all |= shown
        unseen = sorted(shown - {c["id"] for c in got if c})
        # a broken card and its unread save link are ONE advert: the page's count is the larger of the two
        missed += max(len(unseen), sum(1 for c in got if c is None))
        if unseen:
            note(f"{url}: {len(unseen)} advert(s) shown (save link) but not read as a card: {', '.join(unseen)}")
        for c in got:
            if c is None:
                continue                  # counted above, once
            if c["id"] in seen:
                dup += 1
                continue
            seen.add(c["id"])
            age = age_days(c["posted_as_shown"])
            undated += age is None
            if age is not None and age > a.max_age:
                old += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            rec = dict(c, source="recruitireland", country="IE", ledger_id=f"recruitireland:{c['id']}")
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    note(f"{len(done)} page(s) read as the pager wrote them, {len(unread)} unread; {len(seen)} distinct ({dup} repeated), "
         f"{missed} card(s) that do not read; the pages SHOW {len(shown_all)} distinct advert(s) (save links); "
         f"{old} posted more than {a.max_age} days ago, set aside; {undated} with no readable age (emitted); "
         f"**{emitted} emitted**, the page states «{count} jobs found».")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="RecruitIreland: /search/jobs and the pager it writes.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /search/jobs and every ?query=&page=N it writes")
    s_.add_argument("--max-age", type=int, default=60, help="the board writes no close date: adverts posted more than N days ago are counted, not emitted (60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
