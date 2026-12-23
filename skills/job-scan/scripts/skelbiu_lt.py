#!/usr/bin/env python3
"""Lithuania, Skelbiu.lt (`m.skelbiu.lt`, the country's large classifieds site) — its job offers, «Siūlo darbą», page by
page, against the count the list states (#2295).

  skelbiu_lt.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated means in writing (terms § 8.2.3), and § 8.2.2 forbids using the content
for text and data mining or for AI systems (below). Nothing is sent, not even for the rules, until the user writes
`boards.skelbiu-lt.terms_acknowledged: true` in their own config (owner, Q46/Q48/Q51); the warning says both clauses.

THE ROUTE: `/skelbimai/paslaugos-darbas/siulo-darba/`, then `…/siulo-darba/<N>` — the address its own `rel="next"`
gives. 24 cards a page; the list states its count («6 884 skelbimai» on 2026-12-23). **Only page 1 was read**: the
pager's shape is taken from the page's own `rel="next"` and pager links, and a run that finds no card on a page says
so rather than counting it a zero. A run stops at the first of: no `rel="next"`, the stated count reached, a page with
no card not already read, or `--pages`; and it says which.

THE RECORD (the card only — no advert page is opened): id, address (`/skelbimai/<slug>-<id>.html`), title, the
poster's name when the card prints one (a firm or a person; null otherwise), place, the salary as printed, the day or
age as printed («prieš 2 d.», «gruodžio 18 d.» — the card gives no year and none is invented), whether the card is a
paid bold one, country LT.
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
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place"), "sweep": ("list",)}

HOST = "m.skelbiu.lt"
LIST = f"https://{HOST}/skelbimai/paslaugos-darbas/siulo-darba/"
AGENTS = ("claude-user",)            # the name we send; neither ours is named, so the `*` group answers

REFUSED = {"board": "skelbiu-lt", "host": "m.skelbiu.lt", "by": "terms", "clause": "§ 8.2.3",
           "says": "nenaudoti automatizuotų priemonių, įskaitant interneto robotais (angl. bots), duomenų nuskaitymo "
                   "(angl. scraping), indeksavimo ar bet kokio kito tipo kompiuterinėmis programomis, skirtomis "
                   "kopijuoti, apdoroti, analizuoti, saugoti ar perkelti Svetainių turinį",
           "means": "the user undertakes not to use automated means, including internet robots (bots), data scraping, "
                    "indexing or any other kind of computer program meant to copy, process, analyse, store or move "
                    "the Sites' content.",
           "note": "among the user's undertakings (§ 8.2); § 8.2.2 also forbids reproducing, copying or using the "
                   "content for text and data mining or for building, training, improving, testing or analysing "
                   "artificial intelligence systems; no penalty is stated",
           "at": "https://m.skelbiu.lt/taisykles/bendrosios-salygos", "read": "2026-12-23"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[skelbiu-lt] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}{n}"


def is_list(url):
    m = re.fullmatch(re.escape(LIST) + r"([1-9]\d{0,3})?", url or "")
    return m is not None and (m.group(1) is None or int(m.group(1)) >= 2)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the job-offer list — never sent", EXIT_REFUSED)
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


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def stated(body):
    m = re.search(r'<div class="items-count"><span>([\d\s\u00a0]{1,12})</span>\s*skelbim', body or "")
    return int(re.sub(r"\D", "", m.group(1))) if m and re.sub(r"\D", "", m.group(1)) else None


def has_next(body, n):
    path = urllib.parse.urlsplit(page_url(n + 1)).path
    return re.search(r'<link rel="next" href="' + re.escape(path) + r'"\s*/?>', body or "") is not None


def line_parts(line):
    """«[poster, ]place, day» → (poster or None, place, day). The last item is the day or age, the one before it the place;
    whatever comes first is the poster's name (which may itself hold a comma)."""
    items = [x.strip() for x in (line or "").split(", ")]
    if len(items) < 2 or not all(items):
        return None, None, None
    return (", ".join(items[:-2]) or None), items[-2], items[-1]


START = re.compile(r'<a href="/skelbimai/([a-z0-9-]{1,300})-(\d{5,10})\.html"\s+class="([^"]*\bcozy-list-item\b[^"]*)"'
                   r'\s+data-item-id="(\d{5,10})"')


def cards(body):
    """`[(id, record or None)]` in page order."""
    out = []
    starts = list(START.finditer(body or ""))
    for i, s in enumerate(starts):
        blk = body[s.end():starts[i + 1].start() if i + 1 < len(starts) else len(body)]
        ident = s.group(2)
        title = text((re.search(r'<div class="title">(.*?)</div>', blk, re.S) or [0, ""])[1])
        poster, place, day = line_parts(text((re.search(r'<div class="time-line">(.*?)</div>', blk, re.S) or [0, ""])[1]))
        if s.group(4) != ident or not (title and place):  # line_parts gives place and day together, or neither
            out.append((ident, None))
            continue
        salary = re.search(r"<div class='salary'>(.*?)</div>", blk, re.S)
        out.append((ident, {
            "source": "skelbiu-lt", "ledger_id": f"skelbiu-lt:{ident}", "id": ident,
            "url": f"https://{HOST}/skelbimai/{s.group(1)}-{ident}.html", "title": title, "poster": poster,
            "place": place, "salary": text(salary.group(1)) if salary else None, "day": day,
            "bold": "bold" in s.group(3).split(), "country": "LT",
        }))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, said, why, n = [], set(), 0, None, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        said = stated(body) if said is None else said
        got = cards(body)
        if not got and n == 1:
            die(f"{url}: HTTP 200, no card — the page changed." + ("" if said is not None else " No «N skelbimai» either."))
        new = 0
        for ident, r in got:
            if ident in seen:
                continue
            new += 1
            seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if not new:
            why = "a page with no card not already read" + ("" if got else f" (page {n} held no card at all)")
            break
        if said is not None and len(seen) >= said:
            why = "the stated count"
            break
        if not has_next(body, n):
            why = "the end of the pager"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} advert(s) read on {n} page(s) against {said if said is not None else 'no'} stated, stopped at "
         f"{why}" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title, place or day, or an id that disagrees with itself).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Lithuania, Skelbiu.lt: the job offers «Siūlo darbą» (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the list, page by page, to the stated count")
    s_.add_argument("--pages", type=int, default=20, help="stop after this many pages (default 20, 480 adverts)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
