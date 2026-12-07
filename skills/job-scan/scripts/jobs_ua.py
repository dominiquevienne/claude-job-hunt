#!/usr/bin/env python3
"""Jobs.ua (`jobs.ua`) — a Ukrainian generalist board, read through its own publication-period filter.

  jobs_ua.py list [--period 1|7|14|30] [--limit N]

THE BOARD COUNTS ITSELF WHOLE; THE WINDOW IS THE BOARD'S OWN

`/vacancy` states «20542 вакансій» (2026-12-07 17:15 UTC) over 1 028 pages
of 20 cards — and each page weighs 2.3 MB: a whole walk would be some
2.4 GB a run. The board offers its own window, `?period=N` («Показать за 7
дней», 14, 30, 90, 365): `/vacancy?period=7` links its last page
(`/vacancy/page-25?period=7`, about 500 vacancies). The adapter walks that
filter, `--period 7` by default, to the last page the filter links.

THE WITNESS: the period's own pager — the pages walked against the last
page it links — and the distinct vacancy ids read. The board's whole count
is printed beside, uncompared: a window is not the board. The keyword
search route (`/vacancy/search?q=`) answered without cards on 2026-12-07
and is not used.

THE RECORD, FROM THE CARD (`li.b-vacancy__item`, `id` = the vacancy id):
title, address (`/job-<slug>-<id>`), pay as written («1 300 грн.»),
employer, city, education, experience, schedule, the «hot»/«VIP» labels.
The vacancy page is not fetched; the card carries no contact. The rules
open `/` to `*` (registration, login, `/dev`, `/crb` refused). Requests go
through `_gated` (#1607), one a second.

Measured for #1494 (opened under #1386), 2026-12-07 17:10–17:25 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "jobs.ua"
BASE = "https://jobs.ua"
PERIODS = (1, 7, 14, 30)
CARD_RE = re.compile(r'<li[^>]*class="b-vacancy__item[^"]*"[^>]*\bid="(\d+)"[^>]*>(.*?)(?=<li[^>]*class="b-vacancy__item|</ul>)', re.S)
STATED_RE = re.compile(r"(\d[\d\s ]*)\s*вакансій")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards of
# the 7-day window of 2026-12-07 17:20 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs_ua] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "uk,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def caption(card, label):
    m = re.search(r'<span class="caption">' + re.escape(label) + r':?</span>\s*(?:&nbsp;)?\s*<span class="black-text">(.*?)</span>', card, re.S)
    return text(m.group(1)) if m else None


def cards(body):
    out = []
    for ident, c in CARD_RE.findall(body or ""):
        t = re.search(r'<a class="b-vacancy__top__title[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', c, re.S)
        if not t:
            continue
        pay = re.search(r'<span class="b-vacancy__top__pay">(.*?)</span>', c, re.S)
        emp = re.search(r'<span class="b-vacancy__tech__item">\s*<span class="link__hidden" title="([^"]*)"', c, re.S)
        city = re.search(r'href="https://jobs\.ua/city/[^"]+">(.*?)</a>', c, re.S)
        out.append({
            "source": "jobs_ua", "country": "UA", "ledger_id": f"jobs_ua:{ident}", "id": ident,
            "url": urllib.parse.urljoin(BASE, t.group(1)),
            "title": text(t.group(2)),
            "pay": text(pay.group(1)) if pay else None,
            "employer": htmlmod.unescape(emp.group(1)).strip() or None if emp else None,
            "place": text(city.group(1)) if city else None,
            "education": caption(c, "Освіта"),
            "experience": caption(c, "Досвід роботи"),
            "schedule": caption(c, "Графік роботи"),
            "hot": "b-label__hot" in c,
            "vip": "b-label_empty__vip" in c,
        })
    return out


def page_url(period, page):
    return f"{BASE}/vacancy?period={period}" if page == 1 else f"{BASE}/vacancy/page-{page}?period={period}"


def last_linked(body, period):
    pages = [int(n) for n in re.findall(r"/vacancy/page-(\d+)\?period=" + str(period) + r'"', body or "")]
    return max(pages) if pages else 1


def cmd_list(a):
    rows, seen, raw, page, last = [], set(), 0, 1, None
    stated = None
    while True:
        url = page_url(a.period, page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            m = STATED_RE.search(text(body) or "")
            stated = int(re.sub(r"\D", "", m.group(1))) if m else None
            last = last_linked(body, a.period)
        found = cards(body)
        if not found:
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
        if page >= last:
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the board's own {a.period}-day window: {raw} card(s) over {page} of the {last} page(s) it links; "
         f"**{len(rows)} distinct vacancy id(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if page < last:
        note(f"the walk stopped at page {page} of {last}: a page without cards — the window moved, or the pager changed.")
    if stated is not None:
        note(f"the board states {stated} vacancies in all (printed, not compared: a window is not the board).")


def main():
    p = argparse.ArgumentParser(description="Jobs.ua — the board's own publication-period filter, walked to the last page it links; the whole count printed, never compared.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the vacancies published within the period")
    s.add_argument("--period", type=int, choices=PERIODS, default=7)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
