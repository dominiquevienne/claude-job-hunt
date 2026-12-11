#!/usr/bin/env python3
"""eJob.az (`ejob.az`, Azerbaijan): a general board (#2286).

  ejobaz.py list [--pages N] [--max-age DAYS]

`/is-elanlari/` gives 30 adverts a page under a stated total («Cəmi : 1987 nəticə»), newest first; the run reads 3 pages by
default and opens each advert for its `JobPosting`. **The paid «VIP» adverts stand at the top of every page**: each is kept once,
and the run line says how many repeats it met.

**`validThrough` IS NOT A CLOSING DATE HERE**: it is the posting day plus 150 days. A date at that distance is dropped, `closes`
is null, and the advert is emitted up to 60 days after its posting. Any other distance is kept as the closing date.
The day printed on a VIP card belongs to the paid place, not to the advert. The contact name and the telephone of the advert's
page are never emitted. The sitemap holds old adverts: it is not read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import re

from _ldjson import label, one, postings
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("ejob-az", "ejob.az", "az")
LIST = f"https://{S.host}/is-elanlari/"
LINK = re.compile(r"<a href='(/is-elani/(\d+)-[^'/]*/)'")
TOTAL = re.compile(r"Cəmi\s*:\s*(\d+)\s*nəticə")
DEFAULT_LIFE = 150

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def named(v):
    """A name as a reader sees it: the board escapes its own entities inside the JSON."""
    return scrub(htmlmod.unescape(label(v) or ""))


def record(url, ident, page):
    """One advert, or None without its `JobPosting` or its posting day."""
    p = next(iter(postings(page)), None)
    posted = day((p or {}).get("datePosted"))
    if not p or not posted or not named(p.get("title")):
        return None
    until = day(p.get("validThrough"))
    closes = until if until and (until - posted).days != DEFAULT_LIFE else None
    pay = one(p.get("baseSalary"))
    value = one(pay.get("value"))
    text = flat(page)
    took = contacts_in(flat(label(p.get("description")) or "")) + (["contact:name"] if re.search(r"Əlaqədar şəxs\s*:\s*\w", text) else [])
    return declare({
        "source": "ejob-az", "country": "AZ", "ledger_id": f"ejob-az:{ident}", "id": ident, "url": url, "title": named(p.get("title")),
        "employer": named(p.get("hiringOrganization")), "location": named(one(one(p.get("jobLocation")).get("address")).get("addressLocality")),
        "salary_min": value.get("minValue") or None, "salary_max": value.get("maxValue") or None,
        "salary_currency": pay.get("currency") if value.get("minValue") or value.get("maxValue") else None,
        "posted": posted.isoformat(), "closes": closes.isoformat() if closes else None,
    }, never_emitted=took)


def cmd_list(a, get=None, today=None):
    get = get or S.get
    ads, again, failed, total, last = {}, 0, [], None, 1
    n = 0
    while n < min(a.pages, last):
        n += 1
        code, page = get(LIST if n == 1 else f"{LIST}page-{n}/")
        got = list(dict.fromkeys(LINK.findall(page))) if code == 200 else []
        if n == 1:
            m = TOTAL.search(flat(page))
            if not got or not m:
                S.die(f"{LIST}: HTTP {code}, no advert with a stated total — the page did not read; this is not an empty board.", EXIT_PARTIAL)
            total = int(m.group(1))
            last = max([1] + [int(x) for x in re.findall(r"/is-elanlari/page-(\d+)/", page)])
        elif not got:
            failed.append(f"page {n} (HTTP {code})")
        for path, ident in got:
            again += ident in ads
            ads.setdefault(ident, f"https://{S.host}{path}")
    keep, emitted, gone = Open(today or today_utc(), max_age=a.max_age), 0, 0
    for ident, url in ads.items():
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        r = record(url, ident, page) if code == 200 else None
        if r is None:
            failed.append(f"{ident} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{n} of {last} page(s) read, {len(ads)} advert(s) of the {total} the site states: **{emitted} emitted**; {again} repeat(s) of VIP adverts, "
           f"{gone} gone, {len(failed)} did not read." + (" `--pages` reads more." if n < last else ""))
    S.note(keep.said())
    if failed:
        S.die(f"did not read: {', '.join(failed[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="eJob.az, Azerbaijan: its newest adverts, each opened for its dates.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="about 30 adverts a page, each opened")
    s.add_argument("--pages", type=int, default=3, help="list pages to read (default 3; the board had 67 on 2026-12-10)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 1:
        p.error("--pages: at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
