#!/usr/bin/env python3
"""Lithuania, Dirba.lt (`www.dirba.lt`, a general board) — its job list «Siūlo darbą», page by page (#2294).

  dirba_lt.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated use in writing (terms, below). Nothing is sent, not even for the
rules, until the user writes `boards.dirba-lt.terms_acknowledged: true` in their own config (owner, Q46/Q48).

UNDER CLAUDE-USER ONLY: the rules refuse `ClaudeBot` by name and leave `Claude-User` to the open `*` group (read
2026-12-23). A refusal named for ClaudeBot does not bind Claude-User (07.09), so the guard is asked for `claude-user`
alone and the request goes out under that name — never under ClaudeBot.

THE ROUTE: `/siulo-darba`, then `/siulo-darba/p,N`. 60 cards a page, 17 pages on 2026-12-23. **The site states no
total**: each page states its own count in its JSON-LD `ItemList` (`numberOfItems`), and the pager names its last
page. A run stops at the first of: no `rel="next"`, a page with no card not already read, or `--pages`; it says which,
and reads against the pager's last page.

THE RECORD (the card only — no advert page is opened): id, address (`/<slug>-<id>.html`), title, employer (a private
poster has none: null), place as printed, salary as printed, contract type, the age as printed («Prieš 1 d.» — no date
is on the card and none is invented), the VIP level of a paid card, country LT (null for a place abroad).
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

HOST = "www.dirba.lt"
LIST = f"https://{HOST}/siulo-darba"
AGENTS = ("claude-user",)            # the name the `*` group opens the site to, and the one we send

REFUSED = {"board": "dirba-lt", "host": "www.dirba.lt", "by": "terms", "clause": "use of the Portal by automated means",
           "says": "Naudoti Portalą automatizuotais būdais (scraping, botai, spam) be raštiško Dirba.lt sutikimo",
           "means": "using the Portal by automated means (scraping, bots, spam) without Dirba.lt's written consent "
                    "is among what the user is forbidden to do.",
           "note": "in the list of what the user is forbidden («Vartotojui draudžiama»); no penalty is stated",
           "at": "https://www.dirba.lt/naudojimosi-taisykles", "read": "2026-12-23"}

# Places abroad as the cards print them (Lithuanian names of countries); a place not listed counts as Lithuania.
ABROAD = ("belgija", "švedija", "norvegija", "vokietija", "nyderlandai", "olandija", "danija", "suomija", "prancūzija",
          "didžioji britanija", "anglija", "airija", "lenkija", "latvija", "estija", "ispanija", "italija",
          "šveicarija", "austrija", "čekija", "islandija", "jav", "užsien")

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dirba-lt] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}/p,{n}"


def is_list(url):
    m = re.fullmatch(re.escape(LIST) + r"(?:/p,([1-9]\d{0,3}))?", url or "")
    return m is not None and (m.group(1) is None or int(m.group(1)) >= 2)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules for Claude-User, then the
    address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the job list — never sent", EXIT_REFUSED)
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


def on_page(body):
    """The page's own count: `numberOfItems` of its JSON-LD `ItemList`, or None."""
    m = re.search(r'"@type":"ItemList","numberOfItems":(\d{1,4})', body or "")
    return int(m.group(1)) if m else None


def last_page(body):
    pages = [int(x) for x in re.findall(r'href="siulo-darba/p,(\d{1,4})"', body or "")]
    return max(pages) if pages else None


def has_next(body, n):
    return re.search(r'<link rel="next" href="' + re.escape(page_url(n + 1)) + r'"', body or "") is not None


def country_of(place):
    low = (place or "").lower()
    if not low or any(w in low for w in ABROAD):
        return None
    return "LT"


START = re.compile(r'<div class="job-card(?: job-card--([a-z0-9-]{1,20}))*"')
LINK = re.compile(r'<h3 class="job-card__title"><a href="https://www\.dirba\.lt/([a-z0-9-]{1,300})-(\d{1,9})\.html">(.*?)</a></h3>',
                  re.S)


def _field(blk, name, tag):
    m = re.search(r'class="job-card__' + name + r'">(.*?)</' + tag + '>', blk, re.S)
    return text(m.group(1)) if m else None


def cards(body):
    """`[(id, record or None)]` in page order; a card with no advert link is `(None, None)`."""
    out = []
    starts = list(START.finditer(body or ""))
    for i, s in enumerate(starts):
        blk = body[s.end():starts[i + 1].start() if i + 1 < len(starts) else len(body)]
        m = LINK.search(blk)
        if not m:
            out.append((None, None))
            continue
        ident, title = m.group(2), text(m.group(3))
        place = _field(blk, "location", "span")
        if not (title and place):
            out.append((ident, None))
            continue
        vip = re.match(r"vip-(\d)", s.group(1) or "")
        out.append((ident, {
            "source": "dirba-lt", "ledger_id": f"dirba-lt:{ident}", "id": ident,
            "url": f"https://{HOST}/{m.group(1)}-{ident}.html", "title": title,
            "employer": _field(blk, "company", "div"), "place": place,
            "salary": _field(blk, "salary", "span"), "contract": _field(blk, "type", "span"),
            "age": _field(blk, "date", "time"), "vip": int(vip.group(1)) if vip else None,
            "country": country_of(place),
        }))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, short, last, why, n = [], set(), 0, 0, None, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        last = last_page(body) or last
        got = cards(body)
        if not got and n == 1:
            die(f"{url}: HTTP 200, no card — the page changed.")
        said = on_page(body)
        if said is not None and len(got) < said:
            short += said - len(got)
        new = 0
        for ident, r in got:
            if ident is not None and ident in seen:
                continue
            new += 1
            if ident is not None:
                seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if not new:
            why = "a page with no card not already read"
            break
        if not has_next(body, n):
            why = "the end of the pager"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} advert(s) read on {n} page(s) against a pager of {last if last else 'unnamed'} page(s) (the site "
         f"states no total), stopped at {why}" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken or short:
        if broken:
            note(f"{broken} card(s) did not read (no advert link, title or place).")
        if short:
            note(f"{short} card(s) named by the pages' own ItemList were not found on them.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Lithuania, Dirba.lt: the job list (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, to the end of the pager")
    s_.add_argument("--pages", type=int, default=25, help="stop after this many pages (default 25)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
