#!/usr/bin/env python3
"""hospital-jobs.ch (Switzerland): jobs in hospitals and psychiatric clinics. Issue #2201.

  hospital_jobs_ch.py list [--max-age 60] [--limit N] [--full]

THE ROUTE: `/search?All` states «N Stellenangebote», prints ten cards and writes its pager
`/search?PageID=N`. The walk follows the pages written. Every field comes from the card; no
advert page is opened, and the card carries no contact.

NO CLOSING DATE. The board keeps adverts for months (page 74 of 74 went back to June on
2026-12-10). An advert posted more than `--max-age` days ago is counted and not emitted. The
list runs newest first, so the walk stops after a page on which everything is older, unless
`--full` is given or the dates read so far were out of order.

KIND: the card says «Festanstellung», «Pool», «Studienplatz»… It is emitted as `kind`, and study
places, apprenticeships and internships also carry `training: true`.

`robots.txt` refuses `ClaudeBot` by name and leaves `Claude-User`, under which we ask, to `*`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re
import urllib.parse

import _adverts
from _adverts import text

HOST = "www.hospital-jobs.ch"
BASE = f"https://{HOST}"
FIRST = BASE + "/search?All"
PAGE = BASE + "/search?PageID={n}"
SOURCE = "hospital-jobs-ch"

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=1.5)

CARD = re.compile(r'<div class="JobOffer">(.*?)(?=<div class="JobOffer">|\Z)', re.S)
LINK = re.compile(r'<a href="(/[^"]*~([A-Za-z0-9]+)-J)" class="Item">(.*?)</a>', re.S)
INFO = re.compile(r'<p class="Info">(.*?)</p>', re.S)
TRAINING = re.compile(r"(?i)ausbildung|studienplatz|lehrstelle|praktik|unterassist|famulatur|trainee")


def stated(page):
    m = re.search(r"([\d'’.]+)\s+Stellenangebote", text(page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def pages_named(page):
    return {int(n) for n in re.findall(r'href="/search\?PageID=(\d+)"', page)}


def card(block):
    """One card, or `None` when its shape is not the one read on 2026-12-10."""
    a, info = LINK.search(block), INFO.search(block)
    if not a or not info:
        return None
    rows = [[text(x) for x in line.split("●")]
            for line in re.split(r"<br\s*/?>", info.group(1).replace("&#x25CF;", "●").replace("&#9679;", "●"))]
    if len(rows) != 3 or any(len(r) != 2 for r in rows):
        return None
    (_, field), (kind, start), (where, when) = rows
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", when)
    employer, _, place = where.rpartition(" in ")
    canton = re.search(r"\s([A-Z]{2})$", place)
    title = text(re.sub(r'<span class="BulletIcon">.*?</span>', "", a.group(3), flags=re.S))
    return {"source": SOURCE, "country": "CH", "ledger_id": f"{SOURCE}:{a.group(2)}", "id": a.group(2),
            "url": BASE + urllib.parse.quote(a.group(1), safe="/~()-.,_%"), "title": title,
            "employer": employer or where, "place": place[:canton.start()] if canton else place or None,
            "region": canton.group(1) if canton else None, "kind": kind, "field": field, "start": start,
            "posted": "%04d-%02d-%02d" % (int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None,
            "training": bool(TRAINING.search(kind))}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    todo, done, seen, unread = [1], set(), set(), []
    broken = old = undated = training = emitted = 0
    total, last, ordered, stopped = None, None, True, None
    while todo:
        n = todo.pop(0)
        done.add(n)
        url = FIRST if n == 1 else PAGE.format(n=n)
        code, page = get(url)
        blocks = CARD.findall(page) if code == 200 else []
        if not blocks:
            if n == 1:
                READER.die(f"{url}: HTTP {code}, no card -- a misreading, not an empty board.")
            unread.append(f"{url} (HTTP {code})")
            continue
        total = stated(page) if n == 1 else total
        todo = sorted(set(todo) | (pages_named(page) - done))
        stale = 0
        for b in blocks:
            r = card(b)
            if r is None:
                broken += 1
                continue
            if r["posted"]:
                ordered = ordered and (last is None or r["posted"] <= last)
                last = r["posted"]
            why = _adverts.verdict(r, today, a.max_age)
            stale += why == "old"
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if why:
                old += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            undated += not r["posted"]
            training += r["training"]
            emitted += 1
            _adverts.emit(r)
        if a.limit and emitted >= a.limit:
            stopped = f"--limit {a.limit}"
        elif ordered and not a.full and stale == len(blocks):
            stopped = f"page {n} held only adverts older than {a.max_age} days, and the list runs newest first"
        if stopped:
            break
    READER.note(f"{len(done)} page(s) read" + (f", {len(unread)} unread" if unread else "")
                + (f"; stopped: {stopped}" if stopped else "; walked to the last page")
                + f"; {len(seen)} distinct adverts read, the site states {total}; {old} posted more than {a.max_age} days ago, "
                  f"set aside (the board writes no closing date); {broken} card(s) that do not read; **{emitted} emitted**, "
                  f"{training} of them study places, apprenticeships or internships (`training`), {undated} without a date.")
    if unread:
        READER.note("unread: " + "; ".join(unread[:5]))
    if unread or broken:
        sys.exit(_adverts.EXIT_PARTIAL if emitted else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="hospital-jobs.ch (Switzerland): jobs in hospitals and psychiatric clinics.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the list and the pager it writes")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE, help="an advert posted more than N days ago is set aside (60)")
    s.add_argument("--full", action="store_true", help="walk to the last page even when a whole page is too old")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
