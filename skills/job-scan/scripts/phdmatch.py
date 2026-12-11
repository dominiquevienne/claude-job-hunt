#!/usr/bin/env python3
"""PhD match (`www.phdmatch.org.tw`, Taiwan): a state-backed board for doctorate holders and private-school teachers (#2292).

  phdmatch.py list [--pages N] [--max-age DAYS]

`/JobList` gives 10 posts a page, newest first, and states its number of pages («總共 190 頁»), not of posts. The closing day
(職缺有效日) is on the post's own page, so each post is opened; 3 pages by default, 20 at most in one run.

**`?page=2` answers the first page again.** The page loads its next pages by a POST of the page number to `/JobList/GetJobs`,
for any visitor and without a token: the run does the same, one request every 3 seconds. If that address one day asks for more,
it answers without posts, and the run says so and stops.

**A posting day in the future is not one**: the school's post at the head of the list wrote 2027-02-28 on 2026-12-10. `posted`
is then null and `posted_as_written` keeps it. The board also lists people looking for work: never read. The contact a post
names is never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("phdmatch", "www.phdmatch.org.tw", "zh-TW", own=3.0)
LIST = f"https://{S.host}/JobList"
MORE = f"{LIST}/GetJobs"
MOST_PAGES = 20
CARD = re.compile(r'(?s)<div class="rts__author__card\b(.*?)<a href="/JobList/JobDetail/(\d+)"')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def a_day(s):
    return day((s or "").replace("/", "-"))


def card(block, ident):
    """(id, title, employer, place, posting day as written), or None. A long title is cut by the list."""
    title = re.search(r'(?s)class="job__title[^"]*">(.*?)</a>', block)
    tags = [flat(x) for x in re.findall(r'(?s)<a href="javascript:void\(0\);" class="no-click">(.*?)</a>', block)]
    when = next((m.group(1) for t in tags for m in [re.search(r"刊登日期：(\d{4}/\d\d/\d\d)", t)] if m), None)
    tags = [t for t in tags if "刊登日期" not in t]
    return (ident, flat(title.group(1)), tags[0], tags[1] if len(tags) > 1 else None, when) if title and len(tags) and when else None


def record(c, page, today):
    """One post from its card and its page, or None when the page does not give its closing line."""
    ident, title, employer, place, when = c
    text = flat(page)
    line = re.search(r"職缺有效日：\s*(\d{4}/\d\d/\d\d)?", text)
    if not line:
        return None
    whole = next((t for t in (flat(x) for x in re.findall(r"(?s)<h\d[^>]*>(.*?)</h\d>", page)) if title.endswith("...") and t.startswith(title[:-3])), title)
    posted, closes = a_day(when), a_day(line.group(1))
    took = contacts_in(text[text.find(whole):line.end()]) + (["contact:name"] if re.search(r"聯絡人：\s*\w", text) else [])
    return declare({
        "source": "phdmatch", "country": "TW", "ledger_id": f"phdmatch:{ident}", "id": ident, "url": f"https://{S.host}/JobList/JobDetail/{ident}",
        "title": scrub(whole), "employer": scrub(employer), "location": place,
        "posted": posted.isoformat() if posted and posted <= today else None, "posted_as_written": when,
        "closes": closes.isoformat() if closes else None,
    }, never_emitted=took)


def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_utc()
    cards, again, missed, failed, last, n = {}, 0, 0, [], 1, 0
    while n < min(a.pages, last):
        n += 1
        code, page = get(LIST) if n == 1 else get(MORE, form={"page": n})
        got = [card(b, i) for b, i in CARD.findall(page)] if code == 200 else []
        if n == 1:
            m = re.search(r"共\s*(\d+)\s*頁", flat(page))
            if not got or not m:
                S.die(f"{LIST}: HTTP {code}, no post with a stated number of pages — the page did not read; this is not an empty board.", EXIT_PARTIAL)
            last = int(m.group(1))
        elif not got:
            failed.append(f"page {n} (HTTP {code}); the pages after it were not asked")
            break
        for c in got:
            if c is None:
                missed += 1
            else:
                again += c[0] in cards
                cards.setdefault(c[0], c)
    keep, emitted, gone = Open(today, max_age=a.max_age), 0, 0
    for ident, c in cards.items():
        code, page = get(f"https://{S.host}/JobList/JobDetail/{ident}")
        if code in (404, 410):
            gone += 1
            continue
        r = record(c, page, today) if code == 200 else None
        if r is None:
            failed.append(f"{ident} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{n} of the {last} page(s) the site states, {len(cards)} post(s): **{emitted} emitted**; {again} seen twice, {gone} gone, {missed} card(s) and "
           f"{len(failed)} page(s) did not read." + (f" {last - n} page(s) not read." if n < last else ""))
    S.note(keep.said())
    if failed or missed:
        S.die(f"{missed} card(s) did not read; {', '.join(failed[:8]) or 'no page failed'}.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="PhD match, Taiwan: its newest posts, each opened for its closing day.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="10 posts a page, each opened")
    s.add_argument("--pages", type=int, default=3, help=f"list pages to read (default 3, at most {MOST_PAGES}; the board had 190 on 2026-12-10)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if not 1 <= a.pages <= MOST_PAGES:
        p.error(f"--pages: 1 to {MOST_PAGES}")
    a.fn(a)


if __name__ == "__main__":
    main()
