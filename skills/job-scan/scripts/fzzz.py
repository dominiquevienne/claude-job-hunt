#!/usr/bin/env python3
"""FZZZ — Federalni zavod za zapošljavanje (`www.fzzz.ba`, Bosnia and Herzegovina): the Federation's public vacancies.

  fzzz.py jobs [--limit N]

THE LIST IS THE PAGE'S OWN CALL

`/joboffer` («Pregled oglasa») writes its facets with their counts — twelve
cantons, «Tuzlanski kanton (56)» … — and loads the table itself with
`searchJobOffers(page)`: a GET of `/joboffer/search/joboffers` with the search
form serialised, `page=1` when nothing is chosen. Ten rows a page, and the
pager states its extent, «1 od 7» (2026-12-08). The adapter makes that same
call, page by page, until the extent the pager states.

**The total is the facets' own**: the sum of the canton counts on `/joboffer`
(67 on 2026-12-08), and the run reports what it read against it.

EACH ROW, AND ITS ADVERT

A row names the canton, the employer, the period (`26.10.2026 - 10.12.2026`)
and the kind of employment; its occupation cell was empty on every row read.
The title is on the advert, `/joboffer/embedded/<id>` («Radno mjesto»), so
each advert is read once. Carried from it: title, kind of employment, posts
sought, canton, municipality, closing date, employer. **The advert also writes
the employer's address, telephone and e-mail: none is carried**, nor the free
description. A «Radno mjesto» without a letter (one of 67 on 2026-12-08, a
13-digit number) is carried as written and counted on the run's line. The host's rules (43 B) address PetalBot only. No `Crawl-delay`
is declared; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.fzzz.ba"
ROOT = f"https://{HOST}"
BOARD = f"{ROOT}/joboffer"
LIST = f"{ROOT}/joboffer/search/joboffers?page={{}}"
ADVERT = f"{ROOT}/joboffer/embedded/{{}}"
FACET = re.compile(r'(?s)<a[^>]+href="/joboffer/search\?countyId=\d+[^"]*"[^>]*>(.*?)</a>')
COUNT = re.compile(r"\((\d+)\)\s*$")
ROW = re.compile(r"(?s)<tr>(.*?)</tr>")
CELL = re.compile(r"(?s)<td[^>]*>(.*?)</td>")
ADVERT_ID = re.compile(r'href="/joboffer/embedded/(\d+)"')
EXTENT = re.compile(r"\b(\d+)\s+od\s+(\d+)\b")
FIELD = re.compile(r"(?s)<td>\s*([^<:]{2,40}?)\s*:\s*</td>\s*(?:<div>\s*)?<td[^>]*>(.*?)</td>")
DAY = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})$")
LETTER = re.compile(r"[^\W\d_]")
PERIOD = re.compile(r"^(\d{2}\.\d{2}\.\d{4})\s*-\s*(\d{2}\.\d{2}\.\d{4})$")

# advert label -> record key; nothing else of the advert is carried (address, telephone, e-mail never)
CARRIED = {"Radno mjesto": "title", "Vrsta zaposlenja": "contract", "Traženo djelatnika": "positions",
           "Kanton zaposlenja": "canton", "Općina zaposlenja": "location", "Rok prijave": "closes",
           "Poslodavac": "employer"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1508: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[fzzz] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "bs-BA,bs;q=0.9,hr;q=0.8,en;q=0.7"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def iso(s):
    m = DAY.match((s or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def stated_total(page):
    """The sum of the canton counts the board writes on its facets — None when none is written."""
    counts = [COUNT.search(text(t)) for t in FACET.findall(page)]
    counts = [int(c.group(1)) for c in counts if c]
    return sum(counts) if counts else None


def rows_of(page):
    """[(advert id or None, row fields)] for each table row."""
    out = []
    for row in ROW.findall(page):
        cells = CELL.findall(row)
        if not cells:
            continue
        aid = ADVERT_ID.search(row)
        vals = [text(c) for c in cells]
        period = PERIOD.match(vals[3]) if len(vals) > 3 else None
        out.append((aid.group(1) if aid else None, {
            "canton": vals[0] if vals else None,
            "employer": vals[1] if len(vals) > 1 else None,
            "posted": iso(period.group(1)) if period else None,
            "closes": iso(period.group(2)) if period else None,
            "contract": vals[5] if len(vals) > 5 else None,
        }))
    return out


def advert(aid, page, row):
    fields = {}
    for label, value in FIELD.findall(page):
        label = text(label)
        if label in CARRIED and CARRIED[label] not in fields:
            fields[CARRIED[label]] = text(value) or None
    if not fields.get("title"):
        return None
    positions = fields.get("positions")
    return {
        "source": "fzzz", "country": "BA",
        "ledger_id": f"fzzz:{aid}", "id": aid, "url": ADVERT.format(aid),
        "title": fields["title"],
        "employer": fields.get("employer") or row.get("employer") or None,
        "canton": fields.get("canton") or row.get("canton") or None,
        "location": fields.get("location"),
        "contract": fields.get("contract") or row.get("contract") or None,
        "positions": int(positions) if positions and positions.isdigit() else None,
        "posted": row.get("posted"),
        "closes": iso(fields.get("closes")) or row.get("closes"),
        "region": "Federacija Bosne i Hercegovine",
    }


def cmd_jobs(a):
    code, board = fetch(BOARD)
    if code != 200:
        die(f"{BOARD}: HTTP {code}.")
    stated = stated_total(board)
    rows, pages, extent, failed, n = {}, 0, None, None, 1
    while True:
        code, page = fetch(LIST.format(n))
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        got = rows_of(page)
        e = EXTENT.search(text(page))
        if e:
            extent = int(e.group(2))
        pages += 1
        if not got:
            if n == 1 and stated:
                failed = "page 1: no row while the facets state adverts"
            break
        for aid, row in got:
            rows.setdefault(aid, row)
        if extent is None or n >= extent:
            break
        n += 1
    bad = rows.pop(None, None) is not None
    seen, emitted, unread, dead, numeric = set(), 0, 0, 0, 0
    for aid, row in rows.items():
        if a.limit and emitted >= a.limit:
            break
        seen.add(aid)
        code, page = fetch(ADVERT.format(aid))
        if code in (404, 410):
            dead += 1
            continue
        rec = advert(aid, page, row) if code == 200 else None
        if rec is None:
            unread += 1
            continue
        if not LETTER.search(rec["title"]):
            numeric += 1
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    short = (stated - len(rows)) if (stated is not None and not a.limit) else 0
    note(f"{pages} page(s) read of the {extent} the pager states; the facets state {stated}; "
         f"{len(rows)} distinct advert(s) listed, {len(seen)} read, {emitted} emitted, {unread} unreadable, "
         f"{dead} gone (404/410)" + (", and a row without an advert link" if bad else "")
         + (f"; {numeric} title(s) without a letter, carried as the advert writes them" if numeric else "")
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the facets state.**" if short > 0 else ".")
         + " Telephone, e-mail and address of the employer are never carried.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or unread or bad or short > 0 or stated is None:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="The Federation of BiH's public vacancies, from FZZZ's own list and its adverts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list pages, against the total its facets state")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
