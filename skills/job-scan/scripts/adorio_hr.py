#!/usr/bin/env python3
"""Adorio (`www.adorio.hr`, Croatia): an aggregator of employers' career sites. **One page, its 25 newest adverts:
it is all that the site's rules leave open.**

  adorio_hr.py list

THE RULES (#2253) are two lines for everyone: `Disallow: /*?`, which is the pager and every search, and
`Disallow: /oglas-za-posao/`, which is every advert. So one request a run, to `/poslovi`, and nothing else. The
pages of employers and of trades are not refused, but rebuilding the list through them would defeat what the two
lines say, so it is not done. The refusals bind every route, a browser tab included.

THE TERMS allow storing and copying for personal use only, never commercial: the extract on the card is never
emitted.

THE RECORD. `url` is the advert's page on Adorio: the user can open it, this script never does. `employer_site` is
the career site the card names, where the advert really is. The card says «danas», «jučer» or «prije 6 dana», and
`posted` is worked out from that. No closing date is given.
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.adorio.hr"
LIST = f"https://{HOST}/poslovi"
STALE_DAYS = 60

# Each advert is printed twice, for a wide and for a narrow screen.
CARD = re.compile(r'<a class="[^"]*" href="oglas-za-posao/(\d+)"[^>]*>(.*?)</a>', re.S)
TITLE = re.compile(r"<h2\b[^>]*>(.*?)</h2>", re.S)
WHO = re.compile(r'<span class="g-pa-0 g-ma-0"[^>]*>(.*?)</span>', re.S)
SITE = re.compile(r"^((?:[a-z0-9-]+\.)+[a-z]{2,})\s*·\s*(.+)$")
STATED = re.compile(r">\s*(\d{1,3}(?:\.\d{3})*)\s+oglas\w* za posao")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "employer_site", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[adorio_hr] {msg}", file=sys.stderr)


REFUSED = {"board": "adorio-hr", "host": "www.adorio.hr", "by": "terms", "clause": "article 2.8",
           "says": "Svako drugo pretraživanje i vađenje podataka kojim se zaobilazi redovna procedura ulaska u "
                   "zaštićenu bazu podataka web servisa (putem programa za brzo vađenje velikog broja podataka u "
                   "kratkom vremenskom intervalu i sl.), predstavlja povredu zaštićenog prava za što se odgovara "
                   "materijalno, kazneno i/ili prekršajno",
           "means": "any other search and extraction of data that goes round the regular way into the protected database "
                    "(by programs that extract a large number of data quickly in a short time, and the like) breaches a "
                    "protected right, with civil, criminal or administrative liability",
           "note": "the article first says that the content is available only through an individual user's search and "
                   "only for the amount such a search gives",
           "at": "https://www.adorio.hr/uvjeti.php", "read": "2026-12-11"}


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)


def fetch(url):
    """(code, body). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "hr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def posted(s, today):
    """«danas», «jučer», «prije 6 dana» → a date; anything else → None."""
    m = re.match(r"(danas|jučer)\b|prije (\d+) dan", s or "")
    if not m:
        return None
    return today - datetime.timedelta(days=int(m.group(2)) if m.group(2) else ("danas", "jučer").index(m.group(1)))


def record(ident, card, today):
    h, w = TITLE.search(card), WHO.search(card)
    title, who = text(h.group(1)) if h else "", text(w.group(1)) if w else ""
    if not title:
        return None
    s = SITE.match(text(card[:h.start()]))
    employer, _, place = who.rpartition(" · ")
    when = posted(s.group(2), today) if s else None
    return {"source": "adorio_hr", "country": "HR", "ledger_id": f"adorio_hr:{ident}", "id": ident, "url": f"https://{HOST}/oglas-za-posao/{ident}",
            "title": title, "employer": employer or who or None, "place": place if employer else None,
            "employer_site": s.group(1) if s else None, "posted": when.isoformat() if when else None}


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or datetime.date.today()
    code, page = get(LIST)
    cards = {}
    for ident, card in CARD.findall(page) if code == 200 else []:
        cards.setdefault(ident, card)
    if not cards:
        die(f"{LIST}: HTTP {code}, no advert — "
            f"{'the markup changed; a misreading, not an empty board' if code == 200 else 'the page was not read'}.", EXIT_PARTIAL)
    m = STATED.search(page)
    emitted = old = undated = unreadable = 0
    for ident, card in cards.items():
        rec = record(ident, card, today)
        if not rec:
            unreadable += 1
            continue
        if rec["posted"] and (today - datetime.date.fromisoformat(rec["posted"])).days > STALE_DAYS:
            old += 1
            continue
        undated += not rec["posted"]
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False), flush=True)
        emitted += 1
    note(f"**{emitted} emitted of the {len(cards)} adverts of the one page the site's rules leave open; the site states "
         f"{m.group(1) if m else 'no total that could be read'}.** The others are unread and will stay so: the pager and the adverts are refused in "
         f"writing. Set aside: {old} posted more than {STALE_DAYS} days ago. {undated} emitted without a posting day, {unreadable} unreadable. "
         f"No closing date is given. The adverts come from employers' own sites: never add them to those.")
    if unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Adorio (Croatia): the 25 newest adverts, the only page its rules leave open.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="the one open page; no advert is opened").set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
