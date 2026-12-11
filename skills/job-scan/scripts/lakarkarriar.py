#!/usr/bin/env python3
"""Läkarkarriär (`lakarkarriar.se`, Sweden): the vacancies board of the Swedish Medical Association's journal, read
from its home page, which lists every notice. One post is one row.

  lakarkarriar.py list [--limit N]

THE RULES (#2278): `robots.txt` refuses `ClaudeBot` by name and nothing but `/wp-admin/` to the others; this client
goes as `claude-user`, guarded on the URL, and honours the `Crawl-delay` of 10 s. One request is made.

THE ROUTE: the home page. On 2026-12-10 it held 39 notices, the same 39 addresses as the declared sitemap of
notices, and the page's own specialty menu counts 39 as well. That menu is the witness: the run compares with it.

THE NOTICES ARE NOT ALL JOBS. Grants, courses, meetings, premises to let and practices for sale stand in the same
list. The board's own specialty decides, never the title; they are counted apart and never emitted.

MOST NOTICES LEAD ELSEWHERE: 35 of the 39 link straight to the employer's or the region's own page. `url` is that
address, `on_this_site` says which ones are the board's. No page but the home page is read here.

THE CLOSING DATE is on every card («Ansök senast»). A notice past it is counted, never emitted. The card gives no
employer and no posting date: the title often names the workplace, and the row leaves both unsaid.

THE COUNTRY: «Sverige, Region …» is Sweden; «Övriga Norden» names no country and leaves `country` null.

WHAT IS NEVER EMITTED: the notice's text and the names, numbers and addresses it prints; they are not read.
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

HOST = "lakarkarriar.se"
LIST = f"https://{HOST}/"
CARD = re.compile(r'<a\b[^>]*class="Teaser [^"]*Teaser--listing[^>]*>.*?</a>', re.S)
NUMBER = re.compile(r'data-content-item-id="(\d+)"|"listingId":(\d+)')
MENU = re.compile(r"(?:^|>)\s*([^<>]+?)\s*\((\d+)\)\s*<")
NOT_JOBS = ("etablering", "kurser", "möten", "stipendier", "uthyres", "säljes")       # how those specialties begin
STOCKHOLM = datetime.timezone(datetime.timedelta(hours=1))      # winter time: in summer the day turns one hour late
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:(?:\+|00)46[\s-]?(?:\(0\))?|0)\d{1,3}[\s-]?\d{2,3}(?:[\s-]?\d{2,3}){1,2}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "region_as_written", "ledger_id", "id", "url", "on_this_site", "title", "speciality", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[lakarkarriar] {msg}", file=sys.stderr)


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


def cards(page):
    """The notices of the page, in its order; one that does not read is None."""
    out = []
    for block in CARD.findall(page):
        link, number = re.search(r'href="([^"]+)"', block), NUMBER.search(block)
        title = re.search(r'<h\d[^>]*class="Teaser-heading[^>]*>(.*?)</h\d>', block, re.S)
        closes = re.search(r'<time[^>]*Teaser-timestamp--expiration[^>]*datetime="(\d{4}-\d\d-\d\d)', block)
        about = [text(x) for x in re.findall(r'Teaser-contextItem">(.*?)</span>', block, re.S)]
        if not (link and number and title and text(title[1]) and closes and about):
            out.append(None)
            continue
        url, region = htmlmod.unescape(link[1]), about[1] if len(about) > 1 else None
        n = number[1] or number[2]
        out.append({"source": "lakarkarriar", "country": "SE" if (region or "").startswith("Sverige") else None, "region_as_written": region,
                    "ledger_id": f"lakarkarriar:{n}", "id": n, "url": url, "on_this_site": urllib.parse.urlsplit(url).netloc == HOST,
                    "title": text(title[1]), "speciality": about[0], "closes": closes[1]})
    return out


def stated(page):
    """The notices the specialty menu counts, over its specialties; None when there is no such menu."""
    menu = re.search(r"Alla specialiteter(.*?)Alla regioner", page, re.S)
    found = MENU.findall(menu[1]) if menu else []
    return sum(int(n) for _, n in found) or None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.datetime.now(STOCKHOLM).date()).isoformat()
    code, page = get(LIST)
    found = cards(page) if code == 200 else []
    if not found:
        die(f"{LIST}: HTTP {code}, no notice — a misreading, not an empty board.", EXIT_PARTIAL)
    n, seen, total = collections.Counter(), set(), stated(page)
    for rec in found:
        if rec is None:
            n["unread"] += 1
        elif rec["id"] in seen:
            n["twice"] += 1
        elif seen.add(rec["id"]) or rec["speciality"].lower().startswith(NOT_JOBS):
            n["not a job"] += 1
        elif rec["closes"] < today:
            n["past"] += 1
        elif a.limit and n["emitted"] >= a.limit:
            n["beyond"] += 1
        else:
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False))
            n["emitted"] += 1
            n["elsewhere"] += not rec["on_this_site"]
            n["abroad"] += rec["country"] != "SE"
    note(f"the page lists {len(found)} notice(s), its specialty menu counts {total if total is not None else 'nothing readable'}. **{n['emitted']} "
         f"emitted + {n['not a job']} not a job (grant, course, meeting, premises, practice) + {n['past']} past the closing date + {n['twice']} "
         f"shown twice + {n['beyond']} beyond --limit + {n['unread']} unread = {len(found)}.** {n['elsewhere']} emitted lead to another site; "
         f"{n['abroad']} do not say Sweden.")
    if n["unread"] or total != len(found):
        sys.exit(EXIT_PARTIAL)
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("at least 1")
    return n


def main(argv=None):
    p = argparse.ArgumentParser(description="Läkarkarriär (Sweden): the doctors' vacancies of Läkartidningen, from the one page that lists them all.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole board, one request")
    s_.add_argument("--limit", type=positive, help="stop after N adverts emitted")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
