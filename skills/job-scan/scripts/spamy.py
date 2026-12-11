#!/usr/bin/env python3
"""SPA, Suruhanjaya Perkhidmatan Awam (`spa.gov.my`, Malaysia): the federal Public Service Commission's notices (#2174).

  spamy.py list [--max-age DAYS]

ONE NOTICE A PAGE: `/informasi/iklan-kerjaya` and its `?start=N`. The pager states the number of notices; the run
reads them all and compares.

**«Tiada iklan kerjaya buat masa ini» (NO NOTICE AT PRESENT) IS PRINTED UNDER EVERY LIVE NOTICE.** It counts as a zero
only on a first page that holds no notice and no pager.

NOTICES ARE NOT POSTS: one notice opened 850 posts on 2026-12-10. `posts` (Kekosongan) and `reserve` (Simpanan) are fields.
The site gives a notice no address of its own: `url` is the page it was read on, which the next notice takes over, and
`ledger_id` is made of the title, the employer and the closing date. The application form is behind a sign-in: never requested.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("spa-my", "spa.gov.my", "ms")
LIST = f"https://{S.host}/informasi/iklan-kerjaya"
NONE = "Tiada iklan kerjaya buat masa ini"
MONTHS = {m: i for i, m in enumerate(("januari", "februari", "mac", "april", "mei", "jun", "julai", "ogos", "september",
                                      "oktober", "november", "disember"), 1)}
HEAD = re.compile(r'(?s)<h3 class="el-title[^"]*">(.*?)</h3>\s*(?:<[^h][^>]*>\s*)*?<div class="el-content[^"]*">(.*?)</div>')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes", "posts"), "sweep": ("list",)}


def closing_day(text):
    """«Tarikh tutup permohonan : 14 Disember 2026» as a date, or None."""
    m = re.search(r"(?i)Tarikh tutup permohonan\s*:?\s*(\d{1,2})\s+([a-z]+)\s+(\d{4})", text)
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))) if m else None
    except (KeyError, ValueError):
        return None


def number(word, text):
    m = re.search(word + r"\s*:?\s*(\d[\d,]*)", text)
    return int(m.group(1).replace(",", "")) if m else None


def notices(page, url):
    """Every notice of a page; None for one that does not read."""
    out = []
    for title, body in HEAD.findall(page):
        text = flat(body)
        if "Tarikh tutup" not in text and "Kekosongan" not in text:
            continue            # a panel of the template, not a notice
        paragraphs = [x for x in (flat(p) for p in re.findall(r"(?s)<p\b[^>]*>(.*?)</p>", body)) if x]
        head = []
        for p in paragraphs:
            if re.match(r"(?i)kumpulan|kekosongan|simpanan|maklumat|ijazah", p):
                break
            head.append(p)
        day, posts, name = closing_day(text), number("Kekosongan", text), scrub(title)
        if not day or posts is None or not name:
            out.append(None)
            continue
        employer = scrub(", ".join(head))
        key = re.sub(r"[^a-z0-9]+", "-", f"{name} {employer or ''}".lower()).strip("-")
        out.append(declare({
            "source": "spa-my", "country": "MY", "ledger_id": f"spa-my:{key}:{day}", "id": f"{key}:{day}", "url": url,
            "title": name, "employer": employer, "location": None, "posts": posts, "reserve": number("Simpanan", text),
            "posted": None, "closes": day.isoformat(),
        }))
    return out


def stated(page):
    """How many pages of one notice the pager gives, or None without a pager."""
    starts = [int(n) for n in re.findall(r"/informasi/iklan-kerjaya\?start=(\d+)", page)]
    return max(starts) + 1 if starts else None


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, page = get(LIST)
    if code != 200:
        S.die(f"{LIST}: HTTP {code} — the page did not read; this is not an empty board.", EXIT_PARTIAL)
    got, total = notices(page, LIST), stated(page)
    if not got and total is None:
        if NONE in flat(page):
            S.note("0 notices: the first page holds none, has no pager, and says so. That is the commission's own word.")
            return
        S.die(f"{LIST}: no notice, no pager and no «{NONE}» — the page changed; this is not an empty board.", EXIT_PARTIAL)
    total, missed = total or len(got), 0
    for start in range(1, total):
        url = f"{LIST}?start={start}"
        code, page = get(url)
        more = notices(page, url) if code == 200 else []
        if not more:
            missed += 1
        got += more
    missed += got.count(None)
    rows = {r["id"]: r for r in got if r}
    keep, posts, emitted = Open(today or today_utc(), max_age=a.max_age), 0, 0
    for r in rows.values():
        if keep.keep(r["closes"], None):
            emit(r)
            emitted += 1
            posts += r["posts"]
    S.note(f"{len(rows)} notice(s) read, the pager states {total}: **{emitted} emitted** for {posts} posts; {missed} did not read.")
    S.note(keep.said())
    if missed or len(rows) != total:
        S.die(f"{len(rows)} notice(s) read against {total} stated — the difference is not explained.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="SPA, Malaysia: the open notices of the federal Public Service Commission.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every notice of the commission, one request each")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
