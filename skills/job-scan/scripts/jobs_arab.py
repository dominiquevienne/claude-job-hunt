#!/usr/bin/env python3
"""Jobs-Arab (`www.jobs-arab.com`), Sudan, Libya, Syria and Yemen sections: the country list and the `/page/N/` it
writes, each card dated by the list itself, emitted when posted within the window.

  jobs_arab.py list [--section sd|ly|sy|ye] [--days 60] [--limit N]

THE RULES (#1973): `*` allows the list, its pager and the adverts (token `claude-user`); every
URL is guarded with `agents=("claude-user",)`. **Only `/sd/` (#1973) and `/ly/` (#2499) are
exercised**, then `/sy/` and `/ye/` (#2504); no other `/<cc>/` section is read or declared until measured.

SYRIA AND YEMEN (#2504), measured 2026-12-19 13:55–13:56Z: Syria has no country-wide list (its
`/sy/job-location/` links name towns only), so its section root `/sy/` is read, which is the same
list with `/sy/page/N/`; Yemen's is `/ye/job-location/اليمن/` (`numberOfItems` 225).

**THE AGE, NOT THE DAY** (#2504): the list writes its freshest cards as «منذ 5 أيام» («5 days ago»)
instead of a day -- 23 of 37 cards on the Yemen list and the Syria root, and the same form on the
other sections. Until 2026-12-19 those cards read as undated and were never emitted: **the newest
adverts were the ones dropped.** «يوم», «يومين», «N أيام», hours and minutes (today) and weeks are
read against the run's day; any other form stays undated and is counted as such.

LIBYA (#2499), measured 2026-12-19 13:25:45Z: `/ly/job-location/ليبيا/` is the same template, 17
cards a page, and states `numberOfItems` 529 -- about 32 pages, newest first. **The walk stops at
the first page whose every dated card was posted before the window** (the list is newest first,
so nothing after it is younger); the Sudan list, 29 cards, never reached that cut.

THE ROUTE

`/sd/job-location/السودان/` lists the section's adverts `/sd/jobs/<n>/`, newest first, 17 a page,
and writes `/page/N/`; the walk follows the highest page the pages name. The page's own JSON-LD
`ItemList` states `numberOfItems` (29 on 2026-12-09 18:1xZ), printed beside the distinct cards read.

THE SITE'S OWN MARK, THEN THE WINDOW — A BOARD THAT SLEEPS AND WAKES

The cards carry no deadline, only the posting day («2 ديسمبر 2026»). The pilot ruled the
board dormant on ab's measurement of 15:24Z (newest 2026-08-02) and set **a 60-day window**
(`--days`). At 18:1xZ the same list carried adverts up to 2026-12-02, and **the site marks the
adverts it no longer holds valid itself**: `<li class="job job--notvalid">`, 22 of 29 cards; the 7
unmarked ones were all posted within 26 days. So a card marked `job--notvalid` is never emitted
(counted apart), an unmarked card posted before the window is counted apart too, and the run line
names which cut set each aside. **A run with nothing left says «0 open today» with the newest
date** — a zero is the board's state, not a failure (#1398).

THE RECORD — FROM THE CARD: id, title, place as shown, posted day, URL. **The card's excerpt is
never emitted** (#75). No advert page is opened. 2 s between requests.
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

HOST = "www.jobs-arab.com"
BASE = f"https://{HOST}"
# section -> (country code, the place the list is named by, as its page writes it, percent-encoded)
SECTIONS = {"sd": ("SD", "/sd/job-location/%D8%A7%D9%84%D8%B3%D9%88%D8%AF%D8%A7%D9%86/"),   # «السودان»
            "ly": ("LY", "/ly/job-location/%D9%84%D9%8A%D8%A8%D9%8A%D8%A7/"),               # «ليبيا»
            "sy": ("SY", "/sy/"),     # the section's root is its list: no country-wide «سوريا» list exists (#2504)
            "ye": ("YE", "/ye/job-location/%D8%A7%D9%84%D9%8A%D9%85%D9%86/")}              # «اليمن»
LIST = SECTIONS["sd"][1]
WINDOW_DAYS = 60
MONTHS = {"يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4, "إبريل": 4, "مايو": 5, "يونيو": 6, "يوليو": 7,
          "أغسطس": 8, "اغسطس": 8, "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12}
CARD = re.compile(r'<li class="(job(?:\s+[\w-]+)*)">(.*?)</li>', re.S)
TITLE = re.compile(r'<a href="https://www\.jobs-arab\.com(/(sd|ly|sy|ye)/jobs/(\d+)/)">(.*?)</a>', re.S)
PLACE = re.compile(r'<div class="job-location">(.*?)</div>', re.S)
DATE = re.compile(r'<div class="job-date">\s*<strong>\s*(\d{1,2})\s+(\S+)\s*</strong>\s*<span class="year">(\d{4})</span>')
# «منذ 5 أيام» -- the list writes its freshest cards' age, not their day (#2504): 23 of 37 cards on the
# Yemen list and the Syria root on 2026-12-19, and the same form on the Sudan and Libya lists.
AGO = re.compile(r'<div class="job-date">\s*<span class="year">\s*منذ\s*</span>\s*<strong>\s*([^<]*?)\s*</strong>')
AGO_DAYS = {"يوم": 1, "يومين": 2, "أسبوع": 7, "اسبوع": 7, "أسبوعين": 14, "اسبوعين": 14,
            "ساعة": 0, "ساعتين": 0, "دقيقة": 0, "دقيقتين": 0}
AGO_UNIT = {"يوم": 1, "أيام": 1, "ايام": 1, "أسابيع": 7, "اسابيع": 7, "ساعات": 0, "ساعة": 0, "دقائق": 0, "دقيقة": 0}
STATED = re.compile(r'"@type":"ItemList".*?"numberOfItems":(\d+)')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "place", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs_arab] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def ago(said, today):
    """«5 أيام», «يوم», «يومين», «3 ساعات» as the day that many days before `today`; `None` for any other form."""
    said = re.sub(r"\s+", " ", said).strip()
    if said in AGO_DAYS:
        return today - datetime.timedelta(days=AGO_DAYS[said])
    m = re.fullmatch(r"(\d{1,3}) (\S+)", said)
    if m and m.group(2) in AGO_UNIT:
        return today - datetime.timedelta(days=int(m.group(1)) * AGO_UNIT[m.group(2)])
    return None


def posted(block, today=None):
    a = AGO.search(block)
    if a:
        return ago(a.group(1), today or datetime.date.today())
    m = DATE.search(block)
    if not m or m.group(2) not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    except ValueError:
        return None


def cards(page, section="sd", today=None):
    """The section's cards; a card that links into another section is not one of them."""
    out = []
    for cls, block in CARD.findall(page):
        t = TITLE.search(block)
        if not t or t.group(2) != section:
            continue
        p, d = PLACE.search(block), posted(block, today)
        out.append({"source": "jobs_arab", "country": SECTIONS[section][0], "ledger_id": f"jobs_arab:{section}:{t.group(3)}",
                    "id": t.group(3), "url": BASE + t.group(1), "title": text(t.group(4)) or None,
                    "place": (text(p.group(1)) if p else "") or None,
                    "posted": d.isoformat() if d else None, "_notvalid": "job--notvalid" in cls.split()})
    return out


def pages_named(page, path=LIST):
    return {int(n) for n in re.findall(r'href="(?:https://www\.jobs-arab\.com)?' + re.escape(path) + r'page/(\d+)/"', page, re.I)}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    section = getattr(a, "section", "sd")
    path = SECTIONS[section][1]
    cut = today - datetime.timedelta(days=a.days)
    seen, emitted, old, undated, newest, stated, unread, notvalid = set(), 0, 0, 0, None, None, [], 0
    last, n, stop = 1, 1, None
    while n <= last:
        url = BASE + path + ("" if n == 1 else f"page/{n}/")
        code, page = get(url)
        got = cards(page, section, today) if code == 200 else []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            break
        if stated is None:
            s = STATED.search(page)
            stated = int(s.group(1)) if s else None
        last = max([last] + list(pages_named(page, path)))
        days = [r["posted"] for r in got if r["posted"]]
        if days and len(days) == len(got) and max(days) < cut.isoformat() and n < last:
            stop = n
        for rec in got:
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if rec["_notvalid"]:
                notvalid += 1
                continue
            if not rec["posted"]:
                undated += 1
                continue
            newest = max(newest or rec["posted"], rec["posted"])
            if rec["posted"] < cut.isoformat():
                old += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
        n += 1
        if stop:
            break
    head = (f"{len(seen)} distinct card(s) on {n - 1} page(s), the list states {stated if stated is not None else 'no count'}"
            + (f"; stopped at page {stop} of {last}, every card on it posted before {cut.isoformat()}" if stop else ""))
    tail = (f"{notvalid} marked `job--notvalid` by the site itself, {old} unmarked but posted before {cut.isoformat()} (the {a.days}-day window), {undated} undated; newest posted {newest or 'unknown'}")
    if emitted:
        note(f"{head}; **{emitted} emitted**; {tail}.")
    else:
        note(f"{head}; 0 open today among the {len(seen)} read; {tail} — a zero is the board's state (#1398).")
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs-Arab, Sudan, Libya, Syria and Yemen sections: the list and its pager, "
                                            "under a posting window.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the section's list and its /page/N/")
    s_.add_argument("--section", choices=sorted(SECTIONS), default="sd",
                    help="sd: Sudan (default), ly: Libya, sy: Syria, ye: Yemen")
    s_.add_argument("--days", type=int, default=WINDOW_DAYS, help=f"posting window in days (default {WINDOW_DAYS})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
