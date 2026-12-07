#!/usr/bin/env python3
"""DRHFPNC (`drhfpnc.gouv.nc`) — New Caledonia's civil-service vacancy notices («avis de vacance de poste»), one page, nine tables.

  drhfpnc.py list [--limit N]

ONE PAGE HOLDS EVERY NOTICE, IN NINE TABLES

`/avis-vacances-postes-AVP` serves the whole list server-side (Drupal): one
`<table>` per *filière* («Filière ACDP», «SANTE-SOCIALE», «TECHNIQUE», «CULTURE
ET SPORTS», «POSTE ET TELECOM», «INCENDIE», «ENSEIGNEMENT», «ADMINISTRATIVE»,
«EMPL. FONCTIONNELS»), one `tr.items-row` per notice with six cells — cadre,
poste, catégorie, employeur, direction, date de clôture — and a `data-pdf`
key («67125-c1»). Measured 2026-12-07 12:23 UTC: 173 rows, 173 distinct
keys, every closing date in the future (the latest 01/01/2027) — the page
lists open notices only. *The «182» of the first card counted the nine
header rows with them.*

**NO COUNT IS STATED**, so the witness is internal: the rows read against the
`<tr class="items-row">` the page carries (a row the reader could not parse is
named, never dropped silently), the distinct keys, and the closing dates —
a past date would mean the page also keeps closed notices, and is said.

THE RECORD: the key, the post («3 Agents d'office» — the number of posts is
part of the title as written), the filière, the cadre, the category (A–D),
the employer («CDE Nouméa», «Province Sud», «Commune de l'Ile des Pins»), the
direction, the closing date (ISO). **The notice's PDF is opened by the page's
script from `data-pdf`; its address is not measured, so `url` is the list page
with the key as fragment** (`…/avis-vacances-postes-AVP#67125-c1`).

THE RULES (220 lines, Drupal default plus) leave this path open and write
`Crawl-delay: 10`, honoured by `_pace`: one request, a list run is ten
seconds at most.

Measured for #1569 (opened under #1381), 2026-12-07 12:23–12:28 UTC.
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
import datetime as dt

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _zero import empty_first_page
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "drhfpnc.gouv.nc"
LIST = "https://drhfpnc.gouv.nc/avis-vacances-postes-AVP"
TABLE_RE = re.compile(r"<table[^>]*>\s*<caption>(.*?)</caption>(.*?)</table>", re.S)
ROW_RE = re.compile(r'<tr id="items-row-\d+" class="items-row" data-pdf="([^"]*)">(.*?)</tr>', re.S)
CELLS = ("cadre", "intitule", "categorie", "employeur", "direction", "dateCloture")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on 173 of
# the 173 rows of the run of 2026-12-07 12:27 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[drhfpnc] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)   # the rules write Crawl-delay: 10; Pace reads it


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9", "Accept-Language": "fr"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def iso(d):
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def parse(body):
    """(records, rows seen, rows not parsed) over every filière table of the page."""
    out, seen, bad = [], 0, []
    for caption, table in TABLE_RE.findall(body or ""):
        filiere = re.sub(r"^Filière\s+", "", text(caption) or "") or None
        for key, row in ROW_RE.findall(table):
            seen += 1
            cell = {}
            for c in CELLS:
                m = re.search(r'class="col-' + c + r'[^"]*">(.*?)</td>', row, re.S)
                cell[c] = text(m.group(1)) if m else None
            if not key or not cell["intitule"]:
                bad.append(key or f"row {seen}")
                continue
            out.append({
                "source": "drhfpnc", "country": "NC", "ledger_id": f"drhfpnc:{key}", "id": key,
                # the notice's PDF is opened by script from `data-pdf`; its address is not measured
                "url": f"{LIST}#{key}",
                "title": cell["intitule"],
                "employer": cell["employeur"],
                "direction": cell["direction"],
                "filiere": filiere,
                "cadre": cell["cadre"],
                "category": cell["categorie"],
                "closes": iso(cell["dateCloture"]),
                "closes_label": cell["dateCloture"],
            })
    return out, seen, bad


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    rows, seen, bad = parse(body)
    carried = body.count('class="items-row"')
    if not rows:
        die(empty_first_page("drhfpnc", "", "notice", where=LIST), EXIT_PARTIAL)
    keys = {}
    for r in rows:
        keys.setdefault(r["id"], r)
    rows = list(keys.values())
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"**{len(rows)} distinct notice(s)** from {seen} row(s) in the filière tables"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if seen != carried:
        note(f"the page carries {carried} `items-row`, the tables gave {seen} — a row outside the tables was not read.")
        sys.exit(EXIT_PARTIAL)
    if bad:
        note(f"{len(bad)} row(s) without a key or a post — not emitted: {', '.join(bad[:5])}.")
        sys.exit(EXIT_PARTIAL)
    today = dt.date.today().isoformat()
    past = [r for r in rows if r["closes"] and r["closes"] < today]
    undated = [r for r in rows if not r["closes"]]
    note(f"no total is stated; {carried} rows carried, {seen} read, {len(rows)} distinct — "
         + ("every closing date is today or later." if not past else f"{len(past)} closing date(s) already past: the page keeps closed notices too.")
         + (f" {len(undated)} without a readable date." if undated else ""))


def main():
    p = argparse.ArgumentParser(description="DRHFPNC — New Caledonia's civil-service vacancy notices, one page, nine filière tables; Crawl-delay 10 honoured.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every notice on /avis-vacances-postes-AVP — one request")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
