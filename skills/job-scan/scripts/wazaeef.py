#!/usr/bin/env python3
"""Wazaeef Plus (`wazaeef.com`), Kuwait, Qatar and Oman: the country list, then the recent adverts (#2236).

  wazaeef.py list --country KW|QA|OM [--max-age DAYS]

THE RULES, read 2026-12-10: `robots.txt` opens `/` and refuses `/search`, `/*/data/` and the forms; it adds «AI
crawlers — explicitly allowed» and names ClaudeBot there. THE TERMS (`/terms/`) forbid automated extraction
«beyond what is authorised in the robots.txt file», so this script keeps strictly inside those rules: the list
pages and the adverts. They also forbid reproducing the content for commercial ends: no text is emitted.

**THE LIST DATES ITS ADVERTS, IN AN ATTRIBUTE**: the page shows «2 months ago», the card carries
`data-job-posted="2026-09-16T04:01:09.484Z"`. Newest first, so one page is enough to know whether the board
still lives: **on 2026-12-10 the newest advert of each of the three countries was of 2026-09-16**, past the
60-day limit, and the three adverts opened carried «ربما تم شغل هذه الوظيفة» (this post may have been filled). The run
then emits nothing and says how many it read. It starts emitting again the day the site does.

An advert inside the limit is opened for that sentence: with it, the advert is counted as closed by its page.
SALARIES ARE THE SITE'S ESTIMATES (it says so on each advert) and are never emitted. `title` is the site's own
translation; `title_original` is the employer's, when the page gives it.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import re

from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("wazaeef", "wazaeef.com", "ar,en;q=0.8")
COUNTRIES = ("KW", "QA", "OM")
FILLED = "ربما تم شغل هذه الوظيفة"
BUTTON = re.compile(r'(?s)<button[^>]*\bdata-job-id="[^"]+"[^>]*>')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def cards(page):
    """[dict] of one list page; a card without an address or a date is None, so that it can be counted."""
    out = []
    for tag in BUTTON.findall(page):
        at = {k: htmlmod.unescape(v) for k, v in re.findall(r'data-job-([a-z]+)="([^"]*)"', tag)}
        ok = re.fullmatch(r"/[a-z]{2}/[\w%-]+/[\w%-]+/?", at.get("href", "")) and day(at.get("posted"))
        out.append({"id": at["id"], "path": at["href"].rstrip("/"), "title": at.get("title"), "employer": at.get("organization"),
                    "city": at.get("city"), "hours": at.get("employment"), "posted": day(at["posted"])} if ok else None)
    return out


def record(cc, c, page):
    orig = re.search(r"(?s)الإعلان الأصلي للوظيفة(.*?)مقارنة الرواتب", flat(page))
    orig = orig.group(1).strip(" ·") if orig else None
    return declare({
        "source": "wazaeef", "country": cc, "ledger_id": f"wazaeef:{c['path'].strip('/')}", "id": c["id"],
        "url": f"https://{S.host}{c['path']}/", "title": scrub(c["title"]), "title_original": scrub(orig.split("·")[0]) if orig else None,
        "employer": scrub(c["employer"]), "location": scrub(c["city"]), "employment_type": scrub(c["hours"]),
        "posted": c["posted"].isoformat(), "closes": None,
    }, contacts_in(orig))


def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_utc()
    cc = a.country.upper()
    base = f"https://{S.host}/{cc.lower()}/jobs/"
    keep, seen, unread, missed = Open(today, max_age=a.max_age), set(), [], 0
    n, last, stated, stop, filled, emitted = 1, 1, None, None, 0, 0
    while stop is None:
        url = base if n == 1 else f"{base}page/{n}/"
        code, page = get(url)
        got = cards(page) if code == 200 else []
        if not got:
            if n == 1:
                S.die(f"{url}: HTTP {code}, no card — the list did not read; this is not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            S.note(f"{url}: HTTP {code}, no card — not read, named here")
            break
        if n == 1:
            m = re.search(r"\((\d[\d,]*)\)", flat((re.search(r"(?s)<title>(.*?)</title>", page) or ["", ""])[1]))
            stated = int(m.group(1).replace(",", "")) if m else None
        last = max([last] + [int(x) for x in re.findall(rf'href="/{cc.lower()}/jobs/page/(\d+)/"', page)])
        missed += got.count(None)
        rows = [c for c in got if c]
        for c in rows:
            if c["path"] in seen:
                continue
            seen.add(c["path"])
            recent = not a.max_age or (today - c["posted"]).days <= a.max_age
            markup = ""
            if recent:
                code, markup = get(f"https://{S.host}{c['path']}/")
                if code != 200:
                    unread.append(c["path"])
                    S.note(f"{c['path']}: HTTP {code} — not read, named here")
                    continue
            said = FILLED in markup
            filled += said
            if keep.keep(None, c["posted"], closed=said):
                emit(record(cc, c, markup))
                emitted += 1
        if a.max_age and rows and all((today - c["posted"]).days > a.max_age for c in rows):
            stop = f"page {n} is wholly older than {a.max_age} days"
        elif n >= last:
            stop = "the last page"
        n += 1
    S.note(f"{cc}: {n - 1 if stop else n} list page(s) of {last} read ({stop or 'a page did not read'}), {len(seen)} advert(s) of "
           f"{stated if stated is not None else 'an unstated number'} the list states: **{emitted} emitted**, {filled} marked «may have been filled» "
           f"by their page, {missed} card(s) that do not read, {len(unread)} not read.")
    S.note(keep.said())
    if unread or missed:
        raise SystemExit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Wazaeef Plus, Kuwait, Qatar and Oman: the country list by date, then the recent adverts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the adverts of one country, newest first, up to --max-age")
    s.add_argument("--country", required=True, type=str.upper, choices=COUNTRIES)
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
