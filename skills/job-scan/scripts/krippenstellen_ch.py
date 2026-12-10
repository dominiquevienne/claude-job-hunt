#!/usr/bin/env python3
"""krippenstellen.ch (Switzerland): jobs in nurseries and childcare, the whole list. Issue #2204.

  krippenstellen_ch.py list [--canton Zürich] [--limit N]

THE RULES, read 2026-12-10: no `robots.txt` (404). The terms (`/de/agbs`, of 3 April 2026) name no robot; § 4.1 forbids third
parties to exploit the published adverts without permission. Read for one user's own search: facts and the link, never the
advert's text. 2 s between requests is ours.

THE ROUTE: `/de/ajax/inseratelist`, the GET the page fills itself with: 15 adverts a page, newest first, until an empty page.
The same address with `count=true` states the total. `searchId` is a number the page makes up to recognise its own answer; a
constant is sent.

**No closing date is written.** An advert stays eight weeks on the site (§ 2.1) unless its employer takes it down: being in the
list is what says it is open. `posted` is the day on the row.

Categories 4 (apprenticeships, students) and 5 (internships, pre-training) leave with `training: true`, counted. An advert
under a box number («Chiffre-Inserat») names no employer: `employer` is None. The place is as written; `region` is the canton,
the site's two halves of Zürich joined.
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

HOST = "krippenstellen.ch"
LIST = (f"https://{HOST}/de/ajax/inseratelist?searchId=1&search=&exclude=&filter_kantone=&filter_kategorien=&page=")
COUNT = LIST + "0&count=true"
PAGE_SIZE = 15
MAX_PAGES = 200
CANTONS = {1: "Aargau", 2: "Appenzell Ausserrhoden", 3: "Appenzell Innerrhoden", 4: "Basel-Landschaft", 5: "Basel-Stadt", 6: "Bern",
           7: "Freiburg", 8: "Genf", 9: "Glarus", 10: "Graubünden", 11: "Jura", 12: "Luzern", 13: "Neuenburg", 14: "Nidwalden",
           15: "Obwalden", 16: "St. Gallen", 17: "Schaffhausen", 18: "Schwyz", 19: "Solothurn", 20: "Tessin", 21: "Thurgau", 22: "Uri",
           23: "Waadt", 24: "Wallis", 25: "Zug", 26: "Zürich", 27: "Zürich"}
FIELDS = {1: "Pädagogisches Fachpersonal", 2: "Leitung", 4: "Berufslehre / HF-Studenten", 5: "Praktikum / Berufsvorbereitung",
          6: "Betreuung ohne Fachausweis", 7: "Diverse"}
TRAINING = (4, 5)
# «1.2.2027-31.7.2027»: without spaces the shared scrub takes the period for a telephone
PERIOD = re.compile(r"(\d{1,2}\.\d{1,2}\.\d{4})-(?=\d{1,2}\.\d{1,2}\.\d{4})")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("krippenstellen_ch", HOST, own=2.0)


def results(code, body):
    """What an answer holds under `results`, or None when it is not the site's answer."""
    try:
        d = json.loads(body) if code == 200 else None
    except ValueError:
        return None
    return d.get("results") if isinstance(d, dict) else None


def row(x):
    """The record of one row, or None when it lacks an id, a title, a date or an address on this host."""
    title, url = _adverts.text(x.get("funktion")), x.get("link")
    if not isinstance(x.get("id"), int) or not isinstance(x.get("date"), int) or not title or not str(url).startswith(f"https://{HOST}/de/"):
        return None
    name = _adverts.text(x.get("name"))
    return {"source": READER.source, "country": "CH", "ledger_id": f"{READER.source}:{x['id']}", "id": str(x["id"]), "url": url,
            "title": title, "employer": None if name.lower().startswith("chiffre") else name, "place": _adverts.text(x.get("ort")),
            "region": CANTONS.get(x.get("kanton")), "field": FIELDS.get(x.get("kategorie")), "hours": _adverts.text(x.get("description")),
            "start": PERIOD.sub(r"\1 – ", _adverts.text(x.get("beginn"))), "training": x.get("kategorie") in TRAINING,
            "posted": datetime.datetime.fromtimestamp(x["date"], datetime.timezone.utc).date().isoformat()}


def cmd_list(a, get=None):
    get = get or READER.get
    wanted = _adverts.fold(a.canton) if a.canton else None
    if wanted and wanted not in {_adverts.fold(c) for c in CANTONS.values()}:
        READER.die(f"--canton {a.canton}: not one of {', '.join(sorted(set(CANTONS.values())))}.")
    code, body = get(COUNT)
    said = results(code, body)
    total = said.get("total") if isinstance(said, dict) and isinstance(said.get("total"), int) else None
    if total is None:
        READER.note(f"{COUNT}: HTTP {code}, the total was not read: this run has no witness")
    n = dict.fromkeys(("emitted", "training", "repeats", "broken", "elsewhere", "box"), 0)
    seen, page, unread, full = set(), 0, None, False
    while page < MAX_PAGES and not full:
        code, body = get(f"{LIST}{page}")
        got = results(code, body)
        if not isinstance(got, list):
            unread = f"{LIST}{page}: HTTP {code}, {len(body)} characters that are not a page of the list"
            break
        page += 1
        if not got:
            break
        for x in got:
            r = row(x) if isinstance(x, dict) else None
            if not r:
                n["broken"] += 1
            elif r["id"] in seen:
                n["repeats"] += 1
            else:
                seen.add(r["id"])
                if wanted and _adverts.fold(r["region"] or "") != wanted:
                    n["elsewhere"] += 1
                    continue
                # the site's own category decides: «Lernende begleiten …» is a group leader's post, not an apprenticeship
                print(json.dumps({**_adverts.finish(dict(r)), "training": r["training"]}, ensure_ascii=False))
                n["emitted"] += 1
                n["training"] += r["training"]
                n["box"] += not r["employer"]
                full = bool(a.limit) and n["emitted"] >= a.limit
                if full:
                    break
    if not seen and (unread or total or n["broken"] or total is None):
        READER.die((unread or f"no advert read, the site states {total}") + " -- a misreading, not an empty board.", _adverts.EXIT_PARTIAL)
    gap = None if total is None else total - len(seen) - n["broken"]
    READER.note(f"**{n['emitted']} emitted** from {len(seen)} distinct advert(s) read over {page} page(s); the site states {total}"
                + (f", {gap} more than read" if gap and gap > 0 else f", {-gap} fewer than read" if gap else "") + ". "
                + (f"{n['elsewhere']} in another canton than {a.canton}. " if wanted else "")
                + f"{n['training']} apprenticeship(s), internship(s) or student place(s) (`training`); {n['box']} under a box number, without an employer; "
                f"{n['repeats']} repeat(s); {n['broken']} row(s) not read. No closing date is written: an advert leaves the list after eight weeks."
                + (f" Stopped by --limit {a.limit}, the rest was not asked." if full else "") + (f" {unread}." if unread else ""))
    if unread or n["broken"] or total is None or (gap > 0 and not full):
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="krippenstellen.ch: jobs in nurseries and childcare in Switzerland.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the whole list, newest first")
    s.add_argument("--canton", help="keep one canton, by its German name («Zürich» joins the city and the rest)")
    s.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
