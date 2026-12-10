#!/usr/bin/env python3
"""Gröna jobb (`www.gronajobb.se`, Sweden): the board of the green trades, gardening, farming, animals and forestry.
One advert is one row.

  gronajobb.py list [--max-age DAYS] [--limit N]

THE RULES (#2277): `robots.txt` allows everything to everyone. Every URL is guarded with `agents=("claude-user",)`;
2 s between requests.

THE ROUTE: `/jobb/`. THE PAGE GROWS, IT DOES NOT TURN: its own link «more» asks for the same list with a larger
`take`, and the answer holds the first adverts again. The run follows that link until the list stops growing, then
reads the last page alone. The page writes a larger `take` even at the end, so its link is no sign that adverts
remain. The sizes are the site's, never composed. The sitemap holds categories, no advert.

THE WITNESS is the number the page states. On 2026-12-10 it stated 174 and its list ended at 172: its own counters by
county and by trade put the two it does not show in the county of Stockholm. The run prints the gap, and exits as
partial when it passes one advert in twenty.

THE DATE DECIDES: the list gives the last day to apply («Sök senast») and the day of entry. An advert past its last
day is counted, never emitted. One without a last day is kept when it is at most `--max-age` days old (60, strict).

THE ADDRESS IS THE KEY: the list writes no number, so `id` is the advert's own path, county and trade included.

WHAT IS NEVER EMITTED: the advert's text and the contact it can hold; no advert is opened.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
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
from _site import declare
from _ua import UA
from _withheld import phone
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.gronajobb.se"
LIST = f"https://{HOST}/jobb/"
CARD = re.compile(r'<a href="(/jobb/([^"?#]+))" class="row hidden-xs[^"]*">(.*?)</a>', re.S)
MORE = re.compile(r'href="(/jobb/\?[^"]*\btake=(\d+)[^"]*)"')
TOTAL = re.compile(r'class="selectedcount">(\d+)</span>\s*annons')
MAX_AGE, MOST_PAGES = 60, 40
STOCKHOLM = datetime.timezone(datetime.timedelta(hours=1))      # winter time: in summer the day turns one hour late
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:(?:\+|00)46[\s-]?(?:\(0\))?|0)\d{1,3}[\s-]?\d{2,3}(?:[\s-]?\d{2,3}){1,2}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "region", "trade", "posted", "posted_as_written",
        "closes", "closes_as_written")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gronajobb] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not a page of {HOST}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sv-SE,sv;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    """What a reader sees: tags out, entities undone, spaces folded, an address or a number withheld."""
    s = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
    return PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s)) or None


def day(s, today):
    """«Idag», «Igår» or «2026-12-08»; None for anything else."""
    ago = {"idag": 0, "igår": 1}.get((s or "").lower())
    if ago is not None:
        return today - datetime.timedelta(days=ago)
    try:
        return datetime.date.fromisoformat(s or "")
    except ValueError:
        return None


def cards(page, today):
    """The adverts of the page, in its order; one that does not read is None."""
    out = []
    for path, tail, block in CARD.findall(page):
        cells = [text(x) for x in re.findall(r"<(?:p|span)\b[^>]*>(.*?)</(?:p|span)>", block, re.S)]
        if len(cells) != 6 or not cells[0]:
            out.append(None)
            continue
        title, employer, region, trade, last, entered = cells
        posted, closes = day(entered, today), day(last, today)
        out.append({"source": "gronajobb", "country": "SE" if (region or "").endswith("län") else None, "ledger_id": f"gronajobb:{tail}", "id": tail,
                    "url": f"https://{HOST}{path}", "title": title, "employer": employer, "region": region, "trade": trade,
                    "posted": posted.isoformat() if posted else None, "posted_as_written": entered,
                    "closes": closes.isoformat() if closes else None, "closes_as_written": last})
    return out


def whole_list(get):
    """The last page of the growing list, how many pages it took, and the link that failed, if one did."""
    url, size, page = LIST, 0, ""
    for pages in range(1, MOST_PAGES + 1):
        code, body = get(url)
        if code != 200 or not CARD.search(body):
            return page, pages, f"{url}: HTTP {code}"
        page = body
        if len(CARD.findall(page)) < size:                 # fewer than asked for: the end, whatever the link says
            return page, pages, None
        more = sorted((int(n), htmlmod.unescape(p)) for p, n in MORE.findall(page) if int(n) > size)
        if not more:
            return page, pages, None
        size, url = more[0][0], f"https://{HOST}{more[0][1]}"
    return page, MOST_PAGES, f"still growing after {MOST_PAGES} pages"


def cmd_list(a, get=None, today=None):
    today = today or datetime.datetime.now(STOCKHOLM).date()
    page, pages, failed = whole_list(get or fetch)
    found = cards(page, today)
    if not found:
        die(f"{failed or LIST}, no advert — a misreading, not an empty board.", EXIT_PARTIAL)
    stated = TOTAL.search(page)
    total = int(stated[1]) if stated else None
    n, seen = collections.Counter(), set()
    for rec in found:
        if rec is None:
            n["unread"] += 1
        elif rec["id"] in seen:
            n["twice"] += 1
        elif seen.add(rec["id"]) or (rec["closes"] and rec["closes"] < today.isoformat()):
            n["past"] += 1
        elif not rec["closes"] and not (rec["posted"] and (today - day(rec["posted"], today)).days <= a.max_age):
            n["old"] += 1
        elif a.limit and n["emitted"] >= a.limit:
            n["beyond"] += 1
        else:
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False))
            n["emitted"] += 1
            n["undated"] += not rec["closes"]
    note(f"the site states {total if total is not None else 'no total'}; the list grew over {pages} page(s) to {len(found)} advert(s). **{n['emitted']} emitted "
         f"({n['undated']} without a closing date) + {n['past']} past the last day + {n['old']} without one and older than {a.max_age} days + {n['twice']} "
         f"shown twice + {n['beyond']} beyond --limit + {n['unread']} unread = {len(found)}.**" + (f" The site counts {total - len(found)} more than its list shows." if total and total > len(found) else "")
         + (f" NOT THE WHOLE LIST: {failed}." if failed else ""))
    if failed or n["unread"] or total is None or total - len(found) > total / 20:
        sys.exit(EXIT_PARTIAL)
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("at least 1")
    return n


def main(argv=None):
    p = argparse.ArgumentParser(description="Gröna jobb (Sweden): jobs in gardening, farming, animals and forestry, the whole list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list, 2 s between requests")
    s_.add_argument("--max-age", type=positive, default=MAX_AGE, help="days, for an advert without a closing date (60 by default)")
    s_.add_argument("--limit", type=positive, help="stop after N adverts emitted")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
