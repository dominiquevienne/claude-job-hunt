#!/usr/bin/env python3
"""Intellecta (`intellecta.is`, Iceland): a recruitment firm's open positions «Laus störf hjá
viðskiptavinum», the cards of `/storf/`, each advert opened once for its deadline.

  intellecta.py list [--limit N]

THE RULES (#2043): `*` allows everything but `/wp-json/` and `/?rest_route=`; ClaudeBot is refused
by name, Claude-User falls under `*`. Every URL is guarded with `agents=("claude-user",)`.
**`robots.txt` ends with a lone `Disallow: /en/`** after its `Sitemap:` line. Read by the letter it
belongs to the group above (`AdsBot`); written where it is, it is meant for everybody. So the
English list `/en/storf/` is NOT read, and `gate()` refuses `/en/` after asking the rules.

THE ROUTE

`/storf/` is server-rendered WordPress and shows every position as a card, with no pager and no
stated total (5 on 2026-12-10). The card names the client employer, the place, the title and links
`/storf/<id>/`. The card carries no date, so each advert is opened once, for one sentence:
«Umsóknarfrestur er til og með 17. desember 2026», written as `closes`. An advert whose deadline has
passed is counted, never emitted; an advert with no readable deadline is emitted and counted. «Almenn
umsókn» (general application) on the same page is a form, not a card, and is not read.

THE RECORD: id, URL, title, employer, place, deadline. The advert text names the firm's consultants
with their phone and e-mail: none of it leaves. 2 s between requests.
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

HOST = "intellecta.is"
BASE = f"https://{HOST}"
LIST = BASE + "/storf/"
ITEM = re.compile(r'(?=<div data-elementor-type="loop-item")')
LINK = re.compile(r'href="(?:https://intellecta\.is)?(/storf/([0-9]+[a-z]*)/)"')
HEADING = re.compile(r'class="elementor-heading-title[^"]*"[^>]*>(.*?)</(?:div|h\d)>', re.S)
TITLE = re.compile(r'<h2 class="elementor-heading-title[^"]*"[^>]*>(.*?)</h2>', re.S)
# «Umsóknarfrestur er til og með 17. desember 2026»; a deadline without its year is not one.
# The day is in its own <b> on some adverts, so it can read «20 . desember 2026».
CLOSES = re.compile(r"Umsóknarfrestur[^.]{0,60}?\b(\d{1,2})\s*\.\s*([a-záéíóúýðþæö]+)\s+(\d{4})", re.I)
MONTHS = {m: i for i, m in enumerate(("janúar", "febrúar", "mars", "apríl", "maí", "júní", "júlí", "ágúst",
                                      "september", "október", "nóvember", "desember"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[intellecta] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.path == "/en" or parts.path.startswith("/en/"):
        die(f"{url}: robots.txt ends with a lone `Disallow: /en/`, taken as meant for everybody", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "is,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def cards(page):
    """One record per card that links an advert. Headings come as employer, place, title."""
    out = []
    for block in ITEM.split(page)[1:]:
        block = block.split("</article>", 1)[0]
        link = LINK.search(block)
        if not link:
            continue
        heads = [text(h) for h in HEADING.findall(block)]
        title = TITLE.search(block)
        title = (text(title.group(1)) if title else "") or None
        before = heads[:heads.index(title)] if title in heads else []
        employer, place = before if len(before) == 2 else (None, None)
        out.append({"source": "intellecta", "country": "IS", "ledger_id": f"intellecta:{link.group(2)}",
                    "id": link.group(2), "url": BASE + link.group(1), "title": title,
                    "employer": employer or None, "place": place or None})
    return out


def deadline(page):
    m = CLOSES.search(text(page))
    if not m or m.group(2).lower() not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
    except ValueError:
        return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    code, page = get(LIST)
    got = cards(page) if code == 200 else []
    linked = {i for _, i in LINK.findall(page)} if code == 200 else set()
    if not got:
        die(f"{LIST}: HTTP {code}, no position card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    missed = linked - {r["id"] for r in got}
    emitted, closed, undated, unread, seen, incomplete, stopped = 0, 0, 0, [], set(), 0, False
    for rec in got:
        if rec["id"] in seen:
            continue
        if a.limit and emitted >= a.limit:
            stopped = True
            break
        seen.add(rec["id"])
        code, ad = get(rec["url"])
        if code != 200:
            unread.append(rec["url"])
            note(f"{rec['url']}: HTTP {code} — deadline not read; the card is emitted without it")
        closes = deadline(ad) if code == 200 else None
        if closes and closes < today:
            closed += 1
            continue
        undated += code == 200 and closes is None
        incomplete += not (rec["title"] and rec["employer"] and rec["place"])
        rec["closes"] = closes.isoformat() if closes else None
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    note(f"/storf/ shows {len({r['id'] for r in got})} position(s), and links {len(missed)} that no card holds; "
         f"**{emitted} emitted**, {closed} closed by their own deadline (set aside), {undated} with no readable deadline, "
         f"{incomplete} with a card field missing, {len(unread)} advert(s) unread"
         f"{f'; stopped by --limit {a.limit}' if stopped else ''}. No total is stated. "
         f"/en/storf/ is not read (`Disallow: /en/`) and may hold an advert /storf/ does not.")
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Intellecta (Iceland): the positions of /storf/, with their deadline.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read /storf/ and each advert it links")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
