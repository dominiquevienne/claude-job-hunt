#!/usr/bin/env python3
"""Știri.ONG (`www.stiri.ong`, Romania): the vacancies of Romanian NGOs, from the list «Anunțuri ale
organizațiilor - Angajări». One or two requests a run, and no advert is opened.

  stiri_ong.py list

THE TERMS SET A PACE, AND IT BINDS (#2246). They forbid an automatic system that sends more requests than a person
could in the same time. It is a limit on the pace, not a refusal of access (`shared/reading-terms.md`). So:
at most MAX_PAGES list pages a run, one request at a time, 10 s apart, and nothing else is asked. They also
forbid keeping the materials without written consent: the row holds the title, the link and the date, and the
extract printed on the list is never emitted.

THE RULES: `*` applies to Claude-User and leaves the list open. Every URL is guarded with
`agents=("claude-user",)`.

THE DATES. The list prints the posting day and no last day. A notice is kept for MAX_AGE days; after that it is
counted. The second page is asked for only when every notice of the first is still recent. **No closing date is
known for any row**: the reader must open the notice before anything else.

THE KIND. The list mixes jobs with paid internships and calls for consultants. `kind` says which, from the
words of the title alone, and is «job» when none of them is there.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.stiri.ong"
LIST = f"https://{HOST}/anunturi-ale-organizatiilor/angajari"
MAX_PAGES = 2        # a run, whatever is asked: the terms bind the pace
MAX_AGE = 60         # days

CARD = re.compile(r'<h4 id="(\d+)">\s*<a href="(https://www\.stiri\.ong/anunturi-ale-organizatiilor/angajari/[^"?#]+)">(.*?)</a>'
                  r'\s*</h4>\s*</div>\s*<div class="newsDate">\s*<span>(.*?)</span>', re.S)
HEADS = re.compile(r'<div class="newsHead">')
MONTHS = {m: i for i, m in enumerate(("ian", "feb", "mar", "apr", "mai", "iun", "iul", "aug", "sep", "oct", "nov", "dec"), 1)}
MONTHS.update(jan=1, may=5, jun=6, jul=7)
KINDS = (("internship", re.compile(r"\b(?:intern|internship|stagiu|stagii|practica)\b")),
         ("consultancy", re.compile(r"\b(?:consultant\w*|consultanta|prestari? servicii|termeni de referinta|tor)\b")),
         ("volunteering", re.compile(r"\bvoluntar\w*")))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "kind", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[stiri_ong] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=10.0)


def fetch(url):
    """(code, body). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ro,en;q=0.8"})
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


def plain(s):
    s = unicodedata.normalize("NFKD", text(s).lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def day(s):
    """«09 Dec 2026» → a date, or None."""
    m = re.fullmatch(r"(\d{1,2}) ([a-z]{3})[a-z]* (\d{4})", plain(s))
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))) if m else None
    except (KeyError, ValueError):
        return None


def kind(title):
    t = plain(title)
    return next((k for k, rx in KINDS if rx.search(t)), "job")


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or datetime.date.today()
    seen, emitted, old, undated, unreadable, repeats, bad, n = set(), 0, 0, 0, 0, 0, None, 0
    kinds, whole = {}, False
    while n < MAX_PAGES:
        n += 1
        url = LIST + ("" if n == 1 else f"?page={n}")
        code, page = get(url)
        got = CARD.findall(page) if code == 200 else []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no notice — "
                    f"{'the markup changed; a misreading, not an empty board' if code == 200 else 'the list was not read'}.", EXIT_PARTIAL)
            bad = n
            note(f"{url}: HTTP {code}, no notice — page {n} is unread.")
            break
        unreadable += max(0, len(HEADS.findall(page)) - len(got))
        before = old
        for ident, link, title, date in got:
            if ident in seen:
                repeats += 1
                continue
            seen.add(ident)
            posted, title = day(date), text(title)
            if not posted or not title:
                undated += 1
                continue
            if (today - posted).days > MAX_AGE:
                old += 1
                continue
            k = kind(title)
            kinds[k] = kinds.get(k, 0) + 1
            rec = {"source": "stiri_ong", "country": "RO", "ledger_id": f"stiri_ong:{ident}", "id": ident, "url": link,
                   "title": title, "kind": k, "posted": posted.isoformat()}
            print(json.dumps({x: rec.get(x) for x in KEEP}, ensure_ascii=False), flush=True)
            emitted += 1
        if old > before:
            whole = True                # the list is newest first: what follows is older still
            break
    note(f"**{emitted} emitted** ({', '.join(f'{v} {k}' for k, v in sorted(kinds.items())) or 'none'}), {len(seen)} distinct notice(s) read "
         f"over {n} list page(s), {MAX_PAGES} at most: the terms bind the pace. Set aside: {old} posted more than {MAX_AGE} days ago, "
         f"{repeats} repeat(s). {undated} with no readable title or date, {unreadable} unreadable, {f'page {bad} unread' if bad else 'no page unread'}. "
         f"{'' if whole or bad else 'Every notice read was recent, so later pages may hold more. '}"
         f"**No closing date and no employer is given by the list**: open each notice before anything else. No total is stated.")
    if bad or undated or unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Știri.ONG (Romania): vacancies of NGOs, one or two list pages a run.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="the recent notices of the list; no notice is opened").set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
