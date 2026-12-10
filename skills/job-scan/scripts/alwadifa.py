#!/usr/bin/env python3
"""Alwadifa-Maroc (`alwadifa-maroc.com`, Morocco): public competitions and some private jobs, in Arabic, from its monthly sitemaps (#2214).

  alwadifa.py list [--months N] [--max-age DAYS]

THE RULES, read 2026-12-10: `robots.txt` refuses nothing and declares the sitemap. No terms page is linked.

THE ROUTE: the sitemap index names one file a month; the newest N (2 by default) are read and each
`/offre/show/id/<n>` is opened once. `/actualite/` addresses are news (emigration articles, exam guides):
counted, never opened.

**A NOTICE IS NOT ALWAYS A VACANCY, AND ITS `JobPosting` DOES NOT SAY SO.** Lists of admitted candidates, final
results and appeals are in the same file, and two of them carried a `JobPosting` on 2026-12-10. The TITLE
decides: those are counted as `results and lists` and never emitted. The reverse is true too: an open call
(20 veterinary technicians in the Emirates, ANAPEC) had no `JobPosting` at all. Its title is used, with the
closing date the title writes; `country` is null when the title names another country.

**ONE NOTICE OPENS MANY POSTS**: `posts` is the sum of the numbers the title writes («08», «83 منصب», or «3 …،
1 … و18 …»), null when it writes none. The same competition can be announced twice: nothing is merged. `employer` is the institution that recruits; this site only relays it.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

from _ldjson import one, postings
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, entries, flat, scrub

S = Site("alwadifa", "alwadifa-maroc.com", "ar,fr;q=0.8")
INDEX = f"https://{S.host}/sitemap.xml"
MONTH = re.compile(r"^https://alwadifa-maroc\.com/sitemaps/\d{4}/sitemap_(\d{4})-(\d{1,2})\.xml$")
OFFER = re.compile(r"^https://alwadifa-maroc\.com/offre/show/id/(\d+)$")
MONTHS = {"يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4, "ماي": 5, "يونيو": 6, "يوليوز": 7, "غشت": 8,
          "شتنبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نونبر": 11, "دجنبر": 12}
# lists of candidates, results, appeals, summons: what comes after a competition
AFTER = re.compile(r"لوائح|لائحة|اللوائح|النتائج|نتائج|الطعون|مرشحي|استدعاء|المدعوين|الناجحين")
CALL = re.compile(r"توظيف|مباراة|مباريات|مبارة|التشغيل|للعمل|مطلوب")
SCHOOL = re.compile(r"ولوج\s+(?:سلك|مدرسة|المدرسة|المدارس|معهد|المعهد|المعاهد|كلية|مراكز|المراكز)")
ABROAD = re.compile(r"الإمارات|قطر\b|السعودية|الكويت|كندا|فرنسا|إسبانيا|ألمانيا|إيطاليا|البحرين|عمان\b|بلجيكا")
DEADLINE = re.compile(r"[اآأ]خر\s+[أا]جل|الترشيح\s+قبل")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def kind_of(title):
    """«results», «school entry», «vacancy» or None, from the title alone."""
    if AFTER.search(title):
        return "results"
    if SCHOOL.search(title):
        return "school entry"
    return "vacancy" if CALL.search(title) else None


def posts_in(title):
    """The posts a title writes. A number before «منصب / مناصب» is the total; else the numbers of the call, summed."""
    head = DEADLINE.split(title)[0]
    m = re.search(r"(\d+)\s*(?:منصب|مناصب)", head)
    if m:
        return int(m.group(1))
    call = CALL.split(head)[-1]
    n = [int(x) for x in re.findall(r"(?<![\d/])\d{1,3}(?![\d/])", call)]
    return sum(n) or None


def title_deadline(title):
    """The latest «<day> <Moroccan month name> <year>» after the words for a deadline, or None."""
    parts = DEADLINE.split(title, maxsplit=1)
    if len(parts) < 2:
        return None
    out = []
    for d, mo, y in re.findall(r"(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(\d{4})", parts[1]):
        try:
            out.append(datetime.date(int(y), MONTHS[mo], int(d)))
        except ValueError:
            continue
    return max(out) if out else None


def page_title(page):
    m = re.search(r"(?s)<title>(.*?)</title>", page)
    return flat(m.group(1)) if m else ""


def record(ident, url, page, lastmod=None):
    """(kind, record) — the record is None for anything but a vacancy; kind None: the page did not read."""
    jp = next((p for p in postings(page) if isinstance(p, dict) and p.get("title")), None) or {}
    title = flat(jp.get("title")) or page_title(page)
    if not title:
        return None, None
    kind = kind_of(title)
    if kind != "vacancy":
        return kind or "other", None
    addr = one(one(jp.get("jobLocation")).get("address"))
    closes = title_deadline(title) if not jp else None
    abroad = not jp and bool(ABROAD.search(title))
    return kind, declare({
        "source": "alwadifa", "country": None if abroad else "MA", "ledger_id": f"alwadifa:{ident}", "id": ident, "url": url,
        "title": scrub(title), "employer": scrub(one(jp.get("hiringOrganization")).get("name")),
        "region": scrub(addr.get("addressRegion")), "posts": posts_in(title),
        "posted": (jp.get("datePosted") or lastmod or "")[:10] or None,
        "closes": (jp.get("validThrough") or "")[:10] or (closes.isoformat() if closes else None),
        "structured": bool(jp),
    }, contacts_in(title))


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, xml = get(INDEX)
    months = sorted(((int(m.group(1)), int(m.group(2)), u) for u, _ in (entries(xml) if code == 200 else ())
                     for m in [MONTH.match(u)] if m), reverse=True)
    if not months:
        S.die(f"{INDEX}: HTTP {code}, no monthly sitemap — it did not read; this is not an empty board.", EXIT_PARTIAL)
    rows, other, unread = {}, 0, []
    read = months[:a.months]
    for _y, _m, url in read:
        code, xml = get(url)
        got = entries(xml) if code == 200 else []
        if not got:
            unread.append(url)
            S.note(f"{url}: HTTP {code}, no address — not read, named here")
        for u, mod in got:
            m = OFFER.match(u)
            if m:
                rows.setdefault(m.group(1), (u, mod))
            else:
                other += 1
    keep, emitted, gone, posts, aside = Open(today or today_utc(), max_age=a.max_age), 0, 0, 0, {}
    for ident, (url, mod) in sorted(rows.items(), key=lambda x: int(x[0]), reverse=True):
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        kind, r = record(ident, url, page, mod) if code == 200 else (None, None)
        if kind is None:
            unread.append(url)
            S.note(f"{url}: HTTP {code} — not read, named here")
            continue
        if r is None:
            aside[kind] = aside.get(kind, 0) + 1
            continue
        if keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
            posts += r["posts"] or 0
    S.note(f"{len(read)} monthly sitemap(s) of {len(months)} read (" + ", ".join(f"{y}-{m:02d}" for y, m, _ in read)
           + f"), {len(rows)} notice(s) opened: **{emitted} emitted** for {posts} posts written in the titles; set aside: results and "
             f"lists {aside.get('results', 0)}, school entry {aside.get('school entry', 0)}, neither {aside.get('other', 0)}; "
             f"{other} news address(es) not opened; {gone} gone; {len(unread)} not read.")
    S.note(keep.said())
    if unread:
        raise SystemExit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Alwadifa-Maroc: public competitions of the newest monthly sitemaps, results and lists set aside.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the notices of the newest months, each opened once")
    s.add_argument("--months", type=int, default=2, help="how many monthly sitemaps to read, newest first (default 2)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
