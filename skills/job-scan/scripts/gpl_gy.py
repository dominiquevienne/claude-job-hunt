#!/usr/bin/env python3
"""Guyana Power and Light (`gplinc.com`, Guyana): one public employer's vacancies, with their closing dates. Issue #2137.

  gpl_gy.py list

THE ROUTE: `/about-us/vacancies/`, one page without a pager: title, status, closing date and address of each vacancy. The
vacancy's own page is not opened: it adds the duties and the requirements, which are for the user to read.

The rules refuse the administration pages only; no terms of use are linked (2026-12-10). Applying needs an account in the
company's Vacancy Centre, on another host: never opened. Two vacancies on 2026-12-10, so zero is a possible answer: it is
given only when the page still holds its «Current Vacancies» heading and says nothing that could not be read.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
from _open import Open, add_max_age, today_utc

HOST = "gplinc.com"
LIST = f"https://{HOST}/about-us/vacancies/"
ROW = '<div class="vacancy row">'
LINK = re.compile(r'<div class="title">\s*<a href="(https://gplinc\.com/vacancy/([^/"]+)/)"[^>]*>(.*?)</a>', re.S)
STATUS = re.compile(r'<div class="status[^"]*">\s*<span>Status</span>\s*([^<]*)')
CLOSES = re.compile(r"<span>Closing Date:\s*</span>\s*([A-Z][a-z]{2})[a-z]* (\d{1,2}), (\d{4})")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

READER = _adverts.Reader("gpl_gy", HOST, own=2.0, lang="en")


def closing(block):
    m = CLOSES.search(block)
    if not m or m.group(1) not in MONTHS:
        return None
    d = _adverts.day(f"{m.group(3)}-{MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}")
    return d.isoformat() if d else None


def vacancies(page):
    """(rows read, blocks that hold no title or address)."""
    out, broken = [], 0
    for block in page.split(ROW)[1:]:
        m, status = LINK.search(block), STATUS.search(block)
        if not m or not _adverts.text(m.group(3)):
            broken += 1
            continue
        out.append({"id": m.group(2), "url": m.group(1), "title": _adverts.text(m.group(3)), "closes": closing(block),
                    "status": _adverts.text(status.group(1)).lower() if status else ""})
    return out, broken


def cmd_list(a, get=None, today=None):
    get, o = get or READER.get, Open(today or today_utc(), max_age=a.max_age)
    code, page = get(LIST)
    rows, broken = vacancies(page) if code == 200 else ([], 0)
    if code != 200 or "Current Vacancies" not in page or (broken and not rows):
        READER.die(f"{LIST}: HTTP {code}, {len(page)} characters, {broken} vacancy block(s) not read -- a misreading, not an empty page.",
                   _adverts.EXIT_PARTIAL)
    said_closed = 0
    for r in rows:
        shut = bool(r["status"]) and r["status"] != "open"
        said_closed += shut
        if o.keep(r["closes"], closed=shut):
            _adverts.emit({"source": READER.source, "country": "GY", "ledger_id": f"{READER.source}:{r['id']}", "id": r["id"], "url": r["url"],
                           "title": r["title"], "employer": "Guyana Power and Light Incorporated", "closes": r["closes"]})
    READER.note(f"**{o.kept} emitted** from {len(rows)} vacancy(ies) on the page; {said_closed} whose status is not «Open»; "
                f"{broken} block(s) not read. " + o.said())
    if broken:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Guyana Power and Light: the employer's current vacancies.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the vacancies of the page, with their closing dates")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
