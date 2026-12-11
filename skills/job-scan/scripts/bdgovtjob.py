#!/usr/bin/env python3
"""BD Govt Job (`bdgovtjob.net`, Bangladesh): public, bank and NGO recruitment notices retyped by a private site (#2177).

  bdgovtjob.py list [--pages N] [--max-age DAYS]

THE SITE'S OWN FILTER OF RUNNING NOTICES, `/?deadline=active_deadline`, 12 a page: 12 pages on 2026-12-10, against 129 for the
whole archive, most of it expired. Each card carries its closing days in `data-days`; no advert is opened.

- **A SECONDARY SOURCE**: the institution publishes, this site retypes. `employer` is read out of the notice's title and is null
  when the title does not give it; `provenance` names the site. Check the institution's own notice before applying.
- **ONE CARD CAN GROUP SEVERAL CIRCULARS**, with a closing day each: `closes` is the last, `closing_days` gives them all. The
  card is open while one of them is.
- **An address is used again from one year to the next**: `ledger_id` carries the closing day.
- `posts` is the number of posts the card adds up, null when the site writes «অনির্দিষ্ট» (not stated).

The terms forbid copying the content: the record holds the facts and the link, never the notice's text.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re
import unicodedata

from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("bdgovtjob", "bdgovtjob.net", "bn")
FILTER = "?deadline=active_deadline"
MAX_PAGES = 40
DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
CARD = re.compile(r"(?s)<article\b(.*?)</article>")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "closes"), "sweep": ("list",)}


def page_url(n):
    return f"https://{S.host}/{FILTER}" if n == 1 else f"https://{S.host}/page/{n}/{FILTER}"


def last_page(page):
    """The highest page the pager links, 1 without a pager."""
    return max([1] + [int(n) for n in re.findall(r'href="https://bdgovtjob\.net/page/(\d+)/\?deadline=active_deadline"', page)])


def institution(title):
    """The institution's name out of «৩৫ পদে <institution> নিয়োগ বিজ্ঞপ্তি ২০২৬ …», or None."""
    title = unicodedata.normalize("NFC", title)       # «য়» has two spellings; NFC gives one
    m = re.match(r"(?:[\u09e6-\u09ef]+\s*(?:\u099f\u09bf\s*)?\u09aa\u09a6\u09c7\s+)?(.+?)\s+\u09a8\u09bf\u09af\u09bc\u09cb\u0997", title)
    return m.group(1) if m and not re.search(r"Job Circular", m.group(1)) else None


def card(block):
    """The record of one card, or None when it does not read. `closes` is None on a card that gives no day."""
    link = re.search(r'(?s)<h2 class="bdg-card-title"><a href="(https://bdgovtjob\.net/([^"/?]+)/)"[^>]*>(.*?)</a>', block)
    when = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})', block)
    if not link or not when:
        return None
    raw = re.search(r'data-days="([^"]*)"', block)
    days = [day(f"{x[:4]}-{x[4:6]}-{x[6:8]}") for x in raw.group(1).split(",")] if raw and raw.group(1) else []
    if None in days:
        return None
    days = [d.isoformat() for d in sorted(days)]
    posts = re.search(r'data-n="([০-৯0-9,]+)"', block)
    kind = re.search(r'(?s)<span class="bdg-card-cat">(.*?)</span>', block)
    title = scrub(link.group(3))
    return declare({
        "source": "bdgovtjob", "country": "BD", "ledger_id": f"bdgovtjob:{link.group(2)}:{days[-1] if days else when.group(1)}",
        "id": link.group(2), "url": link.group(1), "title": title, "employer": institution(title or ""), "location": None,
        "category": flat(kind.group(1)) if kind else None, "provenance": "bdgovtjob.net, a private site that retypes the notice",
        "posts": int(posts.group(1).translate(DIGITS).replace(",", "")) if posts else None,
        "posted": when.group(1), "closes": days[-1] if days else None, "closing_days": days,
    })


def cmd_list(a, get=None, today=None):
    get = get or S.get
    rows, missed, again, failed, pages, n = {}, 0, 0, [], None, 0
    while pages is None or n < min(pages, a.pages):
        n += 1
        code, page = get(page_url(n))
        blocks = CARD.findall(page) if code == 200 else []
        if pages is None:
            if not blocks:
                S.die(f"{page_url(1)}: HTTP {code}, no card — the page did not read; this is not an empty board.", EXIT_PARTIAL)
            pages = last_page(page)
        if not blocks:
            failed.append(f"page {n} (HTTP {code})")
        for b in blocks:
            r = card(b)
            if r is None:
                missed += 1
            elif r["id"] in rows:
                again += 1
            else:
                rows[r["id"]] = r
    keep, emitted = Open(today or today_utc(), max_age=a.max_age), 0
    for r in rows.values():
        if keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{n} of {pages} page(s) of running notices read, {len(rows)} notice(s): **{emitted} emitted**; {again} seen twice, "
           f"{missed} card(s) did not read. The site states no total on this list.")
    S.note(keep.said())
    if missed or failed:
        S.die(f"{missed} card(s) and {len(failed)} page(s) did not read: {', '.join(failed) or 'cards only'}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="BD Govt Job, Bangladesh: the recruitment notices still running.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the running notices, 12 a page")
    s.add_argument("--pages", type=int, default=MAX_PAGES, help=f"pages to read at most (default {MAX_PAGES}, more than the list has)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 1:
        p.error("--pages: at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
