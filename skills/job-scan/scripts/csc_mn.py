#!/usr/bin/env python3
"""Civil Service Council of Mongolia (`se.csc.gov.mn`, «OPEN-EXAM»): the selection announcements that fill the
vacant posts of the civil service (Сул орон тоог нөхөх сонгон шалгаруулалтын зар). Issue #2589.

  csc_mn.py list [--query "мэргэжилтэн"] [--pages 20] [--limit N]

THE ROUTE is the list the site's own page loads: `GET /api/v1/portal/job_position/list?offset=<page>&limit=500`,
the page counted from 1, newest first. It answers `{count, rows}`; `count` is every published position (6 257 on
2026-12-20), and a pass reads to it. `robots.txt` answers 404: no rules.

THE RECORD is a position: its name and code, grade, category, employment type, the number of posts, the
organisation (`masEntity`) and its department, and the announcement it belongs to (`instruction`), which holds the
registration window and the exam day. **A position is open while its registration is**: one whose
`register_end_date` has passed is set aside as closed, one the site marks `is_open: false` as withdrawn. Days are
read in Ulaanbaatar time (UTC+8). `--query` is matched here, on the name, organisation, department and category:
the list has no search of its own. No ad page is opened, and no file of the announcement.

THE TERMS: none found on the site (2026-12-20); `/help` holds video guides only.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re

import _adverts
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the reader's guard asks it)

HOST = "se.csc.gov.mn"
SOURCE = "csc_mn"
LIST = f"https://{HOST}/api/v1/portal/job_position/list"
PER = 500
PAGES = 20
UB = datetime.timezone(datetime.timedelta(hours=8))
INSTANT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
IDENT = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?:-\d{1,3})?$")   # «…-1» exists

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="mn")


def page_url(n):
    return f"{LIST}?offset={n}&limit={PER}"


def instant(v):
    """The moment `2026-12-23T09:00:00.000Z`, or `None`."""
    if not isinstance(v, str) or not INSTANT.match(v):
        return None
    return datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))


def value(v):
    return (text(v) or None) if isinstance(v, str) else None


def name_of(o):
    return value(o.get("name")) if isinstance(o, dict) else None


def page_of(body):
    """`(rows, count)`, or `None` when the answer is not the list."""
    try:
        j = json.loads(body)
        rows, count = j["rows"], int(j["count"])
    except (ValueError, KeyError, TypeError):
        return None
    return (rows, count) if isinstance(rows, list) else None


def row_of(p):
    """One position, or `None` when it lacks its id, name, organisation or registration end."""
    if not isinstance(p, dict) or not IDENT.match(str(p.get("id") or "")):
        return None
    ins = p.get("instruction") if isinstance(p.get("instruction"), dict) else {}
    title, employer = value(p.get("position_name")), name_of(p.get("masEntity"))
    start, end, exam = instant(ins.get("register_start_date")), instant(ins.get("register_end_date")), instant(ins.get("exam_start_date"))
    if not title or not employer or not end:
        return None
    sector = name_of((p.get("masEntity") or {}).get("sector"))
    staff = p.get("number_of_staff")
    tags = [value(p.get("gov_category")), value(p.get("jobgrade")), value(p.get("position_code")),
            name_of(p.get("masDepartment")), sector, value(ins.get("title")),
            f"exam {exam.astimezone(UB).date().isoformat()}" if exam else None,
            "postponed" if ins.get("status_id") == "POSTPONEMENT" else None,
            f"{staff} posts" if isinstance(staff, int) and staff > 1 else None]
    return {"source": SOURCE, "country": "MN", "ledger_id": f"{SOURCE}:{p['id']}", "id": p["id"],
            "url": f"https://{HOST}/view/{p['id']}", "title": title, "employer": employer,
            "posted": start.astimezone(UB).date().isoformat() if start else None,
            "closes": end.astimezone(UB).date().isoformat(), "employment_type": value(p.get("employment_type")),
            "field": value(p.get("job_category")), "tags": [t for t in tags if t] or None,
            "open": p.get("is_open") is True, "_ends": end}


def cmd_list(a, get=None, now=None):
    get = get or READER.get
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "rows", "broken", "withdrawn", "closed", "repeated", "unwanted", "emitted"), 0)
    count, stop, unread = None, "the page cap", 0
    for p in range(1, a.pages + 1):
        code, body = get(page_url(p))
        got = page_of(body) if code == 200 else None
        if got is None:
            if p == 1:
                READER.die(f"{LIST}: HTTP {code}, " + ("not the list" if code == 200 else "no list") +
                           " -- a misreading, not an empty board.")
            unread += 1
            stop = f"page {p}, HTTP {code}"
            break
        rows, count = got if p == 1 else (got[0], count)
        n["pages"] += 1
        for raw in rows:
            n["rows"] += 1
            r = row_of(raw)
            if r is None:
                n["broken"] += 1
                if n["broken"] <= 5:
                    READER.note(f"page {p}: a position that does not read -- {str(raw.get('id') if isinstance(raw, dict) else raw)[:60]}")
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if not r.pop("open"):
                n["withdrawn"] += 1
                continue
            if r.pop("_ends") < now:
                n["closed"] += 1
                continue
            if a.query and not _adverts.wanted(" ".join(str(x) for x in (r["title"], r["employer"], r["field"],
                                                                         *(r["tags"] or ()))), a.query):
                n["unwanted"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if not rows:
            stop = "a page without a position"
            break
        if p * PER >= count:
            stop = "the stated count"
            break
    READER.note(f"stopped at {stop}; {n['pages']} page(s) of {PER}, {n['rows']} position(s), the site states {count}; "
                f"set aside: {n['closed']} closed, {n['withdrawn']} withdrawn, {n['repeated']} met twice"
                + (f", {n['unwanted']} not matching --query" if a.query else "") +
                f"; {n['broken']} that do not read, {unread} page(s) unread; **{n['emitted']} open position(s) emitted**.")
    if n["broken"] or unread or (stop == "the page cap" and count and n["pages"] * PER < count):
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Civil Service Council of Mongolia (se.csc.gov.mn): the civil-service "
                                            "positions whose registration is open, read through the list the site loads.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the positions open to registration")
    s.add_argument("--query", action="append", default=[],
                   help="words matched here on name, organisation, department and category (the list has no search)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N positions emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
