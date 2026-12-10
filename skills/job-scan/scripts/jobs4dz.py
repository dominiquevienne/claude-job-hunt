#!/usr/bin/env python3
"""Jobs4dz (`www.jobs4dz.com`, Algeria): a WordPress blog relaying recruitment notices and public
competitions — its declared `/feed/`, then the `/page/N/` the page writes, newest first, under a
window.

  jobs4dz.py list [--days 30] [--limit N]

THE RULES (#1992): Claude-User and ClaudeBot both fall under `*`, which allows the root, the
feed and `/page/N/`. Every URL is guarded with `agents=("claude-user",)`.

THE ROUTE

The root declares its feed (`<link rel="alternate" … href="https://www.jobs4dz.com/feed/">`):
12 items with exact `pubDate`s, three days' worth on 2026-12-09 — short. So the list is walked
too: `/`, then `/page/N/` as the pages write it (to 1 789). A list card writes a relative
date for about four weeks («منذ 7 ساعات», «منذ يومين», «منذ 3 أسابيع»), read as an age in days (a
week is 7, a month 30, a year 365), and the date itself after that («نوفمبر 2, 2026», page 20 on
2026-12-09), read with both the Mashriq and the Maghreb month names. **A page on which no date
reads stops the walk and is named**: the window could no longer be judged, and a first version
that only read the relative form ran on for 24 minutes toward page 1 789. **The walk stops after the first page whose every post is older than the window**
(`--days`, 30), so 1 789 pages are never walked for old notices. A post met in the feed keeps
the feed's exact date.

WHAT IS SET ASIDE, AND COUNTED: posts whose title says they are not a vacancy — results
(«نتائج»), lists of candidates («قائمة المترشحين / الناجحين / المقبولين»), convocations
(«استدعاء»), and the blog's monthly roundups («جميع مسابقات …»). `kind` marks the rest by the
title's own word: `competition` for «مسابقة», else `notice`. No post page is opened, so a
deadline written inside a notice is not read; the record carries the posting date (`posted`)
or the age as shown (`added_as_shown`). The excerpt is never emitted (#75). 2 s between requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import email.utils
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

HOST = "www.jobs4dz.com"
BASE = f"https://{HOST}"
FEED = BASE + "/feed/"
WINDOW_DAYS = 30
ASIDE = re.compile(r"^\s*نتائج|قائمة\s+(?:المترشحين|الناجحين|المقبولين)|استدعاء|^\s*جميع\s+مسابقات")
ITEM = re.compile(r'<li class="post-item\s+post-(\d+)[^"]*">(.*?)</li>', re.S)
UNITS = (("ساع", 0), ("دقيق", 0), ("ثان", 0), ("يوم", 1), ("أيام", 1), ("ايام", 1), ("أسبوع", 7), ("اسبوع", 7),
         ("أسابيع", 7), ("اسابيع", 7), ("شهر", 30), ("أشهر", 30), ("اشهر", 30), ("سن", 365))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "kind", "posted", "added_as_shown")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs4dz] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ar,fr;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def age_days(shown):
    """«منذ 7 ساعات» → 0, «منذ يومين» → 2, «منذ 3 أسابيع» → 21; None when the form does not read."""
    s = (shown or "").replace("منذ", "").strip()
    m = re.match(r"(\d+)?\s*(\S+)(?:\s+(واحد|واحدة))?$", s)
    if not m:
        return None
    word = m.group(2)
    for stem, days in UNITS:
        if word.startswith(stem):
            n = int(m.group(1)) if m.group(1) else (2 if word.endswith(("ين", "ان")) else 1)
            return n * days
    return None


MONTHS = {m: i for i, names in enumerate((
    ("يناير", "جانفي"), ("فبراير", "فيفري"), ("مارس",), ("أبريل", "ابريل", "أفريل", "افريل"), ("مايو", "ماي"),
    ("يونيو", "جوان"), ("يوليو", "جويلية"), ("أغسطس", "اغسطس", "أوت", "اوت"), ("سبتمبر",), ("أكتوبر", "اكتوبر"),
    ("نوفمبر",), ("ديسمبر",)), 1) for m in names}


def posted_of(shown, today):
    """The card's date as a date: «منذ يومين» counts back from today; past about four weeks the card
    writes the date itself, «نوفمبر 2, 2026». None when neither form reads."""
    ad = age_days(shown)
    if ad is not None:
        return today - datetime.timedelta(days=ad)
    m = re.match(r"\s*(\S+)\s+(\d{1,2})\s*[,،]\s*(\d{4})\s*$", shown or "")
    if m and m.group(1) in MONTHS:
        try:
            return datetime.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
        except ValueError:
            return None
    return None


def kind(title):
    return "competition" if "مسابقة" in (title or "") else "notice"


def feed_items(xml):
    out = []
    for it in re.findall(r"<item>(.*?)</item>", xml, re.S):
        link = re.search(r"<link>([^<]+)</link>", it)
        title = re.search(r"<title>(.*?)</title>", it, re.S)
        pub = re.search(r"<pubDate>([^<]+)</pubDate>", it)
        pid = re.search(r"<guid[^>]*>[^<]*\?p=(\d+)</guid>", it)
        try:
            d = email.utils.parsedate_to_datetime(pub.group(1)).date() if pub else None
        except (TypeError, ValueError):
            d = None
        if link:
            out.append({"id": pid.group(1) if pid else None, "url": link.group(1).strip(),
                        "title": text(title.group(1)) if title else None, "posted": d})
    return out


def list_items(page):
    out = []
    for pid, block in ITEM.findall(page):
        t = re.search(r'<h2 class="post-title"><a href="([^"]+)">(.*?)</a>', block, re.S)
        d = re.search(r'<span class="date meta-item tie-icon">([^<]*)</span>', block)
        if t:
            out.append({"id": pid, "url": t.group(1), "title": text(t.group(2)) or None,
                        "shown": text(d.group(1)) if d else None})
    return out


def pages_named(page):
    return {int(n) for n in re.findall(r'href="https://www\.jobs4dz\.com/page/(\d+)/"', page)}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.days)
    seen, emitted, aside, old, undated, unread, newest = set(), 0, 0, 0, 0, [], None

    def out(pid, url, title, posted, shown):
        nonlocal emitted, aside, old, undated, newest
        if url in seen:
            return
        seen.add(url)
        if title and ASIDE.search(title):
            aside += 1
            return
        if posted is None:
            undated += 1
            return
        if posted < cut:
            old += 1
            return
        newest = max(newest or posted, posted)
        if a.limit and emitted >= a.limit:
            return
        rec = {"source": "jobs4dz", "country": "DZ", "ledger_id": f"jobs4dz:{pid or url}", "id": pid or url, "url": url,
               "title": title, "kind": kind(title), "posted": posted.isoformat(), "added_as_shown": shown}
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1

    code, xml = get(FEED)
    items = feed_items(xml) if code == 200 else []
    if not items:
        unread.append(FEED)
        note(f"{FEED}: HTTP {code}, no item — not read, named here")
    for it in items:
        out(it["id"], it["url"], it["title"], it["posted"], None)
    n, last, pages_read = 1, 1, 0
    while n <= last:
        url = BASE + "/" if n == 1 else f"{BASE}/page/{n}/"
        code, page = get(url)
        got = list_items(page) if code == 200 else []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no post card — the markup changed; a misreading, not an empty blog.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no post card — not read, named here")
            break
        pages_read += 1
        last = max([last] + list(pages_named(page)))
        dates = [posted_of(it["shown"], today) for it in got]
        for it, d in zip(got, dates):
            out(it["id"], it["url"], it["title"], d, it["shown"])
        if not any(dates):
            # a whole page whose dates do not read: the window can no longer be judged, so the walk
            # stops here rather than run on toward the last page (2026-12-09: 24 min, ~1 789 pages)
            unread.append(url)
            note(f"{url}: no card date reads ({it['shown']!r}) — the walk stops here, named")
            break
        if all(d is not None and d < cut for d in dates):
            break
        n += 1
    note(f"feed: {len(items)} item(s); list: {pages_read} page(s) read of {last} named (stopped at the first page wholly "
         f"older than {a.days} days), {len(unread)} unread; {len(seen)} distinct post(s); set aside: {aside} result/list/"
         f"convocation/roundup post(s), {old} older than the window, {undated} with an unreadable date; **{emitted} emitted**, "
         f"newest {newest or 'none'}.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs4dz (Algeria): the feed, then the list pages, under a window.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read /feed/ and /page/N/ until a page is wholly past the window")
    s_.add_argument("--days", type=int, default=WINDOW_DAYS, help=f"window in days (default {WINDOW_DAYS})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
