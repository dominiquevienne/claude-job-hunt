#!/usr/bin/env python3
"""Rabota.bg (`www.rabota.bg`, Bulgaria): the advert list `/search.php` and its own `?page=N` pager,
then each open advert for the country, the categories and the address it states.

  rabota_bg.py list [--pages N] [--limit N] [--no-adverts]

THE RULES (#2040): `*` applies to Claude-User; it refuses `/print.php`, `/login.php`, `/register.php`,
`/siteadmin/` and `/search.php?*/search_php`. `/search.php`, `?page=N` and the adverts are allowed.
Every URL is guarded with `agents=("claude-user",)`. Nothing else is read: no `/jobseekers.php`
(candidates), no `?cv_categories[]=`, no `/courses.php`, no sign-in, no news.

THE RATE — THE HOST ENFORCES ONE IT DOES NOT WRITE

The rules declare no `Crawl-delay`. On 2026-12-10 `/search.php` served two reads (07:36:14Z and 07:36:17Z)
and answered HTTP 429, with no `Retry-After`, to every one after: 07:36:19Z, 07:38:24Z, 07:38:46Z,
07:39:24Z, then 07:49:27Z, 07:50:27Z and 07:51:27Z after ten minutes without a request. Two adverts read at
07:38Z were served. **The allowance and its window are not established**, and no full walk has been run.
So a 429 on the list STOPS the walk, without a retry: exit 7 on page 1, exit 6 after it, with the unread
pages named. List pages are spaced LIST_GAP and adverts 2 s; both figures are ours.

THE ROUTE

`/search.php` lists 20 adverts a page, served in windows-1251, newest renewal first. Page N+1 is asked
for while page N writes the pager's «следваща» LINK (`id="next_a"`); the last page writes it as plain
text. A page past the end is served with no card and a pager that names an earlier page: an end, not a
misreading. The adverts of a page are opened before the next page is asked for, and use that time.

THE DATES — THE ONE IN THE URL IS NOT THE POSTING DATE

An advert keeps its first address (`/uslugi/2021/07/26/….362985`) each time its employer renews it.
The card shows two dates: the day of the last renewal (`posted`; the advert page repeats it as «Дата»)
and the last day of validity (`closes`). A card whose `closes` is past is counted and never emitted.

THE RECORD: id, title, employer and both dates from the card; `country` from the advert's «Държава»,
`categories` from «Категория», and `address_city` from «Адрес». **`address_city` is the town of the
address the advert prints, which is the employer's** (an advert titled «… - Пловдив» prints an agency
address in Sofia); the site states no work town of its own. The description is never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.rabota.bg"
BASE = f"https://{HOST}"
LIST = "/search.php"
LIST_GAP = 60.0      # seconds between two list pages: ours, the host states none (THE RATE)

ROW = re.compile(r"""<div class="r(?: t)?" id='row\d+'>""")
LINK = re.compile(r"""<a href="(/([^/"]+)/\d{4}/\d\d/\d\d/[^"]*?\.(\d+))" class='searchLink'>(.*?)</a>""", re.S)
EMPLOYER = re.compile(r'<div class="c3">(.*?)</div>', re.S)
POSTED = re.compile(r'<div class="c4">(.*?)</div>', re.S)
CLOSES = re.compile(r'<div class="c5">(.*?)</div>', re.S)
DAY = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})")
PAGER = re.compile(r'<div id="pagination">(.*?)</div>\s*</div>', re.S)
HERE = re.compile(r"<span>\[(\d+)\]</span>")
FIELD = r'<div class="ofr_subt">%s:</div>\s*<div class="ofr_gray_bold">(.*?)</div>'
COUNTRY = re.compile(FIELD % "Държава", re.S)
CATEGORY = re.compile(FIELD % "Категория", re.S)
ADDRESS = re.compile(FIELD % "Адрес", re.S)
TOWN = re.compile(r"(?<!\w)(?:гр|с)\s*\.\s*([А-Я][А-Яа-я]+(?:[ -][А-Я][А-Яа-я]+)*)")
SEEKER = re.compile(r"^\W*търся\s+(?:си\s+)?(?:\w+\s+)?работа(?!\w)", re.I)   # «I am looking for work»

# «Държава» as the adverts write it. A name that is not here leaves `country` empty and is named.
COUNTRIES = {"България": "BG"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "address_city", "categories",
        "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "rabota-bg", "host": "www.rabota.bg", "by": "terms", "clause": "the paragraph on the use of the site",
           "says": "Неразрешен опит за сваляне/качване на информация или промяна на информация от страницата на rabota.bg "
                   "ще се счита за злоупотреба и е абсолютно забранено.",
           "means": "any unauthorised attempt to download or upload information, or to change information from the page of "
                   "rabota.bg, will be treated as abuse and is absolutely forbidden",
           "note": "the clause names no robot: it forbids downloading information without permission, and the doubt is read prudently",
           "at": "https://www.rabota.bg/terms.php", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[rabota_bg] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)
_LAST_LIST = [None]


def list_gap(now, last):
    """Seconds still to wait before a list page may be asked for."""
    return 0.0 if last is None else max(0.0, LIST_GAP - (now - last))


def fetch(url, _sleep=time.sleep, _clock=time.monotonic):
    """(code, body). A list page waits for LIST_GAP; no refusal is ever retried."""
    gate(url)
    if urllib.parse.urlsplit(url).path == LIST:
        _sleep(list_gap(_clock(), _LAST_LIST[0]))
        _LAST_LIST[0] = _clock()
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "bg,en;q=0.8"})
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


def day(m):
    d = DAY.fullmatch(text(m.group(1))) if m else None
    try:
        return datetime.date(int(d.group(3)), int(d.group(2)), int(d.group(1))) if d else None
    except ValueError:
        return None


def cards(page):
    """(records, rows no link could be read from)."""
    out, unreadable = [], 0
    for block in ROW.split(page)[1:]:
        a = LINK.search(block)
        if not a or not text(a.group(4)):
            unreadable += 1
            continue
        emp, posted, closes = EMPLOYER.search(block), day(POSTED.search(block)), day(CLOSES.search(block))
        out.append({"source": "rabota_bg", "country": None, "ledger_id": f"rabota_bg:{a.group(3)}", "id": a.group(3),
                    "url": BASE + a.group(1), "title": text(a.group(4)), "employer": (text(emp.group(1)) if emp else "") or None,
                    "address_city": None, "categories": None, "posted": posted.isoformat() if posted else None,
                    "closes": closes.isoformat() if closes else None})
    return out, unreadable


def pager(page):
    """(the page number the pager marks as current, does it link a next page) — (None, False) when there is none."""
    p = PAGER.search(page)
    here = HERE.search(p.group(1)) if p else None
    return (int(here.group(1)), 'id="next_a"' in p.group(1)) if here else (None, False)


def last_named(page):
    """The highest page number the pager writes, 0 when there is no pager."""
    p = PAGER.search(page)
    return max([int(x) for x in re.findall(r"(?:\?page=|\[)(\d+)", p.group(1))] or [0]) if p else 0


def advert(page):
    """What the advert page states: (country name, categories, town of the printed address), or None."""
    c = COUNTRY.search(page)
    if not c:
        return None
    k, a = CATEGORY.search(page), ADDRESS.search(page)
    t = TOWN.search(text(a.group(1))) if a else None
    cats = [x for x in (text(s) for s in re.split(r"<br\s*/?>", k.group(1))) if x] if k else []
    return text(c.group(1)), cats or None, t.group(1) if t else None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    seen, emitted, closed, seekers, undated, repeats, unreadable = set(), 0, 0, 0, 0, 0, 0
    bad_pages, bad_adverts, no_country, foreign, stop, n, read, named = [], 0, 0, {}, None, 1, 0, 0
    while True:
        url = BASE + LIST + ("" if n == 1 else f"?page={n}")
        code, page = get(url)
        got, bad = cards(page) if code == 200 else ([], 0)
        here, more = pager(page)
        named = last_named(page) or named
        if not got and n > 1 and here is not None and here < n:
            break                                   # past the end: the board shrank while it was read
        if not got:
            if n == 1 and code == 429:
                die(f"{url}: HTTP 429 — the host limits its list and asks to slow down; nothing was read, "
                    f"which says nothing about the board. Not retried: run it again later.", EXIT_REFUSED)
            if n == 1:
                die(f"{url}: HTTP {code}, no advert card — {'the markup changed; a misreading, not an empty board' if code == 200 else 'the list was not read'}.",
                    EXIT_PARTIAL)
            bad_pages.append(n)
            note(f"{url}: HTTP {code}, no advert card — not read; the walk stops here, and this page and those after it are unread.")
            break
        read += 1
        unreadable += bad
        for rec in got:
            if rec["id"] in seen:
                repeats += 1
                continue
            seen.add(rec["id"])
            if rec["closes"] and rec["closes"] < today.isoformat():
                closed += 1
                continue
            if SEEKER.search(rec["title"]):
                seekers += 1
                continue
            if a.limit and emitted >= a.limit:
                stop = f"--limit {a.limit}"
                break
            undated += not rec["closes"]
            if not a.no_adverts:
                acode, apage = get(rec["url"])
                said = advert(apage) if acode == 200 else None
                if said is None:
                    bad_adverts += 1
                    note(f"{rec['url']}: HTTP {acode}, no «Държава» — emitted from its card alone.")
                else:
                    rec["country"], rec["categories"], rec["address_city"] = COUNTRIES.get(said[0]), said[1], said[2]
                    if not rec["country"]:
                        foreign[said[0]] = foreign.get(said[0], 0) + 1
            no_country += not rec["country"]
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False), flush=True)
            emitted += 1
        if stop:
            break
        if here != n:
            bad_pages.append(n + 1)
            note(f"{url}: the pager marks page {here} — whether a page {n + 1} exists is not established; the walk stops here.")
            break
        if not more:
            break
        if a.pages and n >= a.pages:
            stop = f"--pages {a.pages}"
            break
        n += 1
    names = "".join(f" ({k or 'empty'}: {v})" for k, v in sorted(foreign.items()))
    note(f"**{emitted} emitted** over {read} page(s) of the {named or 'unknown number'} the pager names, {len(seen)} distinct advert(s) seen; {closed} closed by their own date, "
         f"{seekers} looking for work, {repeats} repeat(s), {undated} with no readable closing date, "
         f"{no_country} with no country established{names}; {unreadable} row(s) unreadable, {'every page from ' + str(bad_pages[0]) + ' on unread' if bad_pages else 'no page unread'}, "
         f"{bad_adverts} advert(s) unread. "
         f"{'Stopped by ' + stop + '; the rest was not read. ' if stop else ''}"
         f"No total is stated.")
    if bad_pages or bad_adverts or unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Rabota.bg (Bulgaria): /search.php, its ?page=N pager, and each open advert.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /search.php and its pager, opening each open advert")
    s_.add_argument("--pages", type=int, help="stop after N list pages")
    s_.add_argument("--limit", type=int, help="stop after N emitted adverts")
    s_.add_argument("--no-adverts", dest="no_adverts", action="store_true",
                    help="cards only: no country, no categories, no address town")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
