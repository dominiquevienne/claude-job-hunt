#!/usr/bin/env python3
"""Kaarobar.net (`www.kaarobar.net`, Afghanistan): the root's advert list and the `?page=N` pager
it writes, walked until no page names a further one; expired adverts counted, never emitted.

  kaarobar.py list [--limit N]

THE RULES (#1995): no group of the rules file applies to Claude-User or ClaudeBot, so nothing is
refused. Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE

`/` shows 15 cards `<li class="_li">`, each linking `/jobs/<id>/<slug>` and `/companies/<slug>`,
and a pager `?page=2 … 16`. Each page names the pages around it; the walk follows what the pages
write and stops when none names a page not yet read. No page number is composed.

THE DATES: a card writes its close date by hand, in more than one order — `2026-12-17`,
`2026-2-09`, `30-12-2025` — and sometimes impossibly (`2505-08-27` on 2026-12-09). Year-first
and day-first are both read; **a year outside [last year, this year + 3] is unreadable**, and
such an advert is counted and not emitted, as is one whose close date has passed. The deep pages
still list adverts closed a year ago.

THE OVERLAP (#1995): the advert pages carry their description in `class="acbar-jd__rich"`, markup
of ACBAR's own job pages, and Wazifaha (`wazifaha.py`) uses the same URL shapes with other ids.
Neither board names the other's id, so **no `same_as`**; the overlap measured on titles and
employers is stated in the card.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "www.kaarobar.net"
BASE = f"https://{HOST}"
CARD = re.compile(r'<li class="_li">(.*?)(?=<li class="_li">|</ul>\s*</div>|\Z)', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "company_url", "location",
        "gender", "posted_as_shown", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kaarobar] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def close_date(shown, today):
    """`2026-12-17`, `2026-2-09`, `30-12-2025` → a date; an impossible one, or a year outside
    [last year, this year + 3], → None."""
    s = (shown or "").strip()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    y, mo, d = (m.group(1), m.group(2), m.group(3)) if m else (None, None, None)
    if not m:
        m = re.fullmatch(r"(\d{1,2})-(\d{1,2})-(\d{4})", s)
        if not m:
            return None
        d, mo, y = m.groups()
    if not today.year - 1 <= int(y) <= today.year + 3:
        return None
    try:
        return datetime.date(int(y), int(mo), int(d))
    except ValueError:
        return None


def cards(page):
    out = []
    for block in CARD.findall(page):
        t = re.search(r'<a href="(/jobs/(\d+)/[^"]+)">\s*<h6[^>]*>(.*?)</h6>', block, re.S)
        if not t:
            out.append(None)
            continue
        loc = re.search(r'title="Location">([^<]*)</span>', block)
        when = re.search(r'fa-calendar"></i>\s*([^|<]*?)\s*(?:\||<)', block)
        gender = re.search(r'fa-user"></i>\s*([^<|]*?)\s*(?:\||<)', block)
        emp = re.search(r'<a href="(/companies/[^"]+)"[^>]*>(.*?)</a>', block, re.S)
        ago = re.search(r'class="text-primary">([^<]*)</span>', block)
        out.append({"id": t.group(2), "url": BASE + t.group(1), "title": text(t.group(3)) or None,
                    "employer": text(emp.group(2)) if emp else None,
                    "company_url": BASE + emp.group(1) if emp else None,
                    "location": text(loc.group(1)) if loc else None,
                    "gender": text(gender.group(1)) if gender else None,
                    "posted_as_shown": text(ago.group(1)) if ago else None,
                    "closes_as_shown": text(when.group(1)) if when else None})
    return out


def pages_named(page):
    return {int(n) for n in re.findall(r'href="\?page=(\d+)"', page)}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    seen, emitted, dup, expired, undated, missed, unread = set(), 0, 0, 0, [], 0, []
    todo, done, newest = [1], set(), None
    while todo:
        n = todo.pop(0)
        done.add(n)
        url = BASE + "/" if n == 1 else f"{BASE}/?page={n}"
        code, page = get(url)
        got = cards(page) if code == 200 else []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            continue
        for p in sorted(pages_named(page) - done - set(todo)):
            todo.append(p)
        todo.sort()
        for c in got:
            if c is None:
                missed += 1
                continue
            if c["id"] in seen:
                dup += 1
                continue
            seen.add(c["id"])
            d = close_date(c["closes_as_shown"], today)
            if d is None:
                undated.append(c["closes_as_shown"])
                continue
            if d < today:
                expired += 1
                continue
            newest = max(newest or 0, int(c["id"]))
            if a.limit and emitted >= a.limit:
                continue
            rec = dict(c, source="kaarobar", country="AF", ledger_id=f"kaarobar:{c['id']}", closes=d.isoformat())
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    note(f"{len(done)} page(s) read as the pager wrote them, {len(unread)} unread; {len(seen)} distinct advert(s) "
         f"({dup} repeated), {missed} card(s) without a readable title; set aside: {expired} past their close date, "
         f"{len(undated)} with an unreadable one ({', '.join(repr(x) for x in undated[:5])}{' …' if len(undated) > 5 else ''}); "
         f"**{emitted} emitted**, newest id {newest or 'none'}.")
    note("No `same_as`: Wazifaha uses the same URL shapes with other ids, and neither board names the other's.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Kaarobar.net (Afghanistan): the root's list and the pager it writes.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk / and every ?page=N the pages write")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
