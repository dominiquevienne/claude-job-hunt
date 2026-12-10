#!/usr/bin/env python3
"""Nearjobs.lk (`nearjobs.lk`, Sri Lanka): a WordPress blog relaying vacancy notices, mostly public
sector — its declared `/feed/`, then `/jobs/` and the `/jobs/page/N/` it writes; each post opened
once for its publication and CLOSING dates; a notice is emitted only while its closing date has not
passed.

  nearjobs.py list [--max-pages N | --full] [--days 30] [--limit N]

THE RULES (#2012): both tokens fall under `*`, which allows the feed, the lists and the posts. Every
URL is guarded with `agents=("claude-user",)`. Never asked: the «examination» and «tools» sections
(and news, model applications) — a post filed there is set aside by its own path, never opened.
2 s between requests.

THE ROUTE: the root declares `/feed/` (6 items on 2026-12-09: short). `/jobs/` is the category every
post carries («Job Vacancies»), 6 posts a page, newest first, with a pager `/jobs/page/N/` written up
to 1 293. A list card writes NO date, so each new post is opened once: its JSON-LD `datePublished`,
its «Closing Date …» and its «Source …» line. The walk stops after the first list page whose every
post was published before the window (`--days`, 30). That can be dozens of pages and hundreds of
posts, so **the default reads a declared sample of 5 list pages** and `--full` walks to the window's
end.

WHAT IS EMITTED: a notice whose closing date has not passed, or which writes none (then `closes` is
null — counted). Closed notices are counted and never emitted; so are notices outside the window.
The record: id, title, URL, section (the post's own path), `posted`, `closes`, the closing date as
written, and the source as written («uda.gov.lk (2026.12.04)»). The post's text, its forms and its
download links are never emitted.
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

HOST = "nearjobs.lk"
BASE = f"https://{HOST}"
FEED = BASE + "/feed/"
LIST = BASE + "/jobs/"
NEVER = ("/examination/", "/tools/", "/news/", "/model-applications/")
SAMPLE_PAGES = 5
WINDOW_DAYS = 30
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "section", "posted", "closes", "closes_as_written",
        "source_as_written")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nearjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if any(parts.path.startswith(x) for x in NEVER):
        die(f"{url}: never asked (#2012)", EXIT_REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def a_date(s):
    """`2026-12-14`, `2026.12.14`, `14.12.2026`, `14/12/2026`, `14 December 2026`, `December 14, 2026`."""
    s = (s or "").strip()
    for pat, order in ((r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})", "ymd"), (r"(\d{1,2})[-./](\d{1,2})[-./](\d{4})", "dmy")):
        m = re.match(pat, s)
        if m:
            g = [int(x) for x in m.groups()]
            y, mo, d = (g[0], g[1], g[2]) if order == "ymd" else (g[2], g[1], g[0])
            break
    else:
        m = re.match(r"(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})[A-Za-z]*,?\s+(\d{4})", s) or None
        if m and m.group(2).lower() in MONTHS:
            y, mo, d = int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))
        else:
            m = re.match(r"([A-Za-z]{3})[A-Za-z]*\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", s)
            if not m or m.group(1).lower() not in MONTHS:
                return None
            y, mo, d = int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))
    try:
        return datetime.date(y, mo, d)
    except ValueError:
        return None


def list_posts(page):
    return [(pid, url) for pid, url in re.findall(
        r'<div class="post-(\d+) post type-post[^"]*">.*?<h2 class="entry-title"><a href="([^"]+)"', page, re.S)]


def pages_named(page):
    return {int(n) for n in re.findall(r'href="https://nearjobs\.lk/jobs/page/(\d+)/"', page)}


def read_post(page):
    """(title, posted, closes_as_written, source_as_written) of a post page."""
    pub = re.search(r'"datePublished":"(\d{4}-\d\d-\d\d)', page)
    t = re.search(r'<h1[^>]*class="[^"]*entry-title[^"]*"[^>]*>(.*?)</h1>', page, re.S)
    body = text(re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", page))
    close = re.search(r"Closing Date\s*[:\-–]?\s*(.{0,40}?)\s*(?=Source\b|More Details|Download|Apply|$)", body)
    src = re.search(r"Source\s*[:\-–]?\s*(\S+(?:\s*\([^)]{0,20}\))?)", body)
    return (text(t.group(1)) if t else None, datetime.date.fromisoformat(pub.group(1)) if pub else None,
            (close.group(1).strip() or None) if close else None, src.group(1).strip() if src else None)


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.days)
    seen, emitted, aside, closed, old, undated, no_close, unread, newest = set(), 0, 0, 0, 0, 0, 0, [], None
    n, last, pages = 1, 1, 0
    code, xml = get(FEED)
    feed = re.findall(r"<link>(https://nearjobs\.lk/[^<]+)</link>", xml) if code == 200 else []
    if not feed:
        unread.append(FEED)
        note(f"{FEED}: HTTP {code}, no item — not read, named here")
    while n <= last:
        url = LIST if n == 1 else f"{LIST}page/{n}/"
        code, page = get(url)
        posts = list_posts(page) if code == 200 else []
        if not posts:
            if n == 1:
                die(f"{url}: HTTP {code}, no post card — the markup changed; a misreading, not an empty blog.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no post card — not read, named here")
            break
        pages += 1
        if n == 1 or a.full:
            named = max(pages_named(page) or {n})
            last = named if a.full else min(named, a.max_pages or SAMPLE_PAGES)
            total_pages = named
        dates = []
        for pid, purl in posts:
            if pid in seen:
                continue
            seen.add(pid)
            path = urllib.parse.urlsplit(purl).path
            if any(path.startswith(x) for x in NEVER):
                aside += 1
                continue
            pcode, ppage = get(purl)
            if pcode != 200:
                unread.append(purl)
                note(f"{purl}: HTTP {pcode} — not read, named here")
                continue
            title, posted, closes_w, src_w = read_post(ppage)
            dates.append(posted)
            if posted is None:
                undated += 1
                continue
            if posted < cut:
                old += 1
                continue
            closes = a_date(closes_w)
            if closes is not None and closes < today:
                closed += 1
                continue
            if closes is None:
                no_close += 1
            newest = max(newest or posted, posted)
            if a.limit and emitted >= a.limit:
                continue
            rec = {"source": "nearjobs", "country": "LK", "ledger_id": f"nearjobs:{pid}", "id": pid, "url": purl,
                   "title": title, "section": path.strip("/").split("/")[0] or None, "posted": posted.isoformat(),
                   "closes": closes.isoformat() if closes else None, "closes_as_written": closes_w, "source_as_written": src_w}
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
        if dates and all(d is not None and d < cut for d in dates):
            break
        n += 1
    scope = (f"{pages} list page(s) of {total_pages if pages else '?'}"
             + ("" if a.full else f" — a SAMPLE (`--full` walks until the window ends)"))
    note(f"feed: {len(feed)} item(s); {scope}, {len(unread)} unread; {len(seen)} distinct post(s); set aside: {aside} "
         f"examination/tools/news post(s), {old} published before the {a.days}-day window, {closed} past their closing date, "
         f"{undated} without a publication date; {no_close} emitted without a readable closing date; **{emitted} emitted**, "
         f"newest {newest or 'none'}.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Nearjobs.lk: the feed, then /jobs/ and its pager, open notices only.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read /jobs/ and its posts; emit the notices still open")
    s_.add_argument("--max-pages", type=int, help=f"sample size in list pages (default {SAMPLE_PAGES})")
    s_.add_argument("--full", action="store_true", help="walk until a page is wholly past the window")
    s_.add_argument("--days", type=int, default=WINDOW_DAYS)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
