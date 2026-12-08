#!/usr/bin/env python3
"""Comunidad de Madrid — the regional employment service's public offers
(`oficinavirtualempleo.comunidad.madrid`, Spain).

  comunidadmadrid.py jobs [--limit N]

THE OFFERS LIVE ON THE VIRTUAL OFFICE, NOT ON THE PORTAL

`www.comunidad.madrid` writes 95 `Disallow` and a `Crawl-delay: 10`, and never
names this host; `oficinavirtualempleo.comunidad.madrid/robots.txt` answers 404
(`certain: True` — no file, no rules). Its public area,
`/AreaPublica/Ofertas/`, renders EVERY offer server-side in one DataTables
table (`#tablaTodasOfertas`), paged in the browser: one GET is the list.
314 rows on 2026-10-05, 159 on 2026-12-07.

**The page states no total**, so the count is what was served, not a figure the
host confirms; the run says so.

THE COLUMNS ARE READ AGAINST THE HEADER

«Identificador» (12 digits, the national numbering: 62 of the 159 were in the
Sistema Nacional de Empleo's Madrid PDF the same evening, `sne.py`, #1650),
«Título» (declared, empty on every row), «Ocupación», «Fecha de publicación»,
«Nivel formativo requerido», «Localización», «Oficina de empleo». The columns
are located by their header text, never by position, because the empty title
made a first reading shift them (2026-10-05).

THE ADDRESS

Each row links `/AreaPublica/Ofertas/DetalleOferta/?id=<uuid>&uag=<uuid>`. The
detail answers by `id` alone and shows the row's identifier and occupation
(2026-12-07); `url` drops `uag`, which names the office, not the offer.

Nothing beyond the table is read, so no contact can be carried. No
`Crawl-delay` exists to read on this host; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "oficinavirtualempleo.comunidad.madrid"
LIST = f"https://{HOST}/AreaPublica/Ofertas/"
DETAIL = f"https://{HOST}/AreaPublica/Ofertas/DetalleOferta/?id={{}}"
TABLE = re.compile(r'(?s)<table[^>]*id="tablaTodasOfertas".*?</table>')
HEAD = re.compile(r"(?s)<th[^>]*>(.*?)</th>")
ROW = re.compile(r"(?s)<tr[^>]*>(.*?)</tr>")
CELL = re.compile(r"(?s)<td[^>]*>(.*?)</td>")
DETAIL_ID = re.compile(r'DetalleOferta/\?id=([0-9a-fA-F-]{36})')
NUMBER = re.compile(r"^\d{12}$")
DAY = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")

# header text (accents and case folded) -> record key
COLUMNS = {"identificador": "id", "titulo": "title", "ocupacion": "occupation",
           "fecha de publicacion": "posted", "nivel formativo requerido": "education",
           "localizacion": "location", "oficina de empleo": "office"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1020: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[comunidadmadrid] {msg}", file=sys.stderr)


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
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", text(s).lower()) if not unicodedata.combining(c))


def iso(s):
    m = DAY.match(s or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def read_table(page):
    """(records or None per row, missing header keys) — None when the table is absent."""
    t = TABLE.search(page)
    if not t:
        return None, None
    heads = [fold(h) for h in HEAD.findall(t.group(0))]
    where = {COLUMNS[h]: i for i, h in enumerate(heads) if h in COLUMNS}
    missing = sorted({"id", "occupation", "posted", "location"} - set(where))
    out = []
    for row in ROW.findall(t.group(0)):
        cells = CELL.findall(row)
        if not cells:
            continue  # the header row
        val = {k: text(cells[i]) if i < len(cells) else "" for k, i in where.items()}
        number = re.sub(r"\s+", "", val.get("id", ""))
        did = DETAIL_ID.search(html_mod.unescape(row))
        if not NUMBER.match(number):
            out.append(None)
            continue
        occupation = val.get("occupation") or None
        out.append({
            "source": "comunidadmadrid", "country": "ES",
            "ledger_id": f"comunidadmadrid:{number}", "id": number,
            "url": DETAIL.format(did.group(1)) if did else LIST,
            "detail_id": did.group(1) if did else None,
            # «Título» is declared and empty on every row (2026-10-05 and 2026-12-07): the
            # occupation is what the table shows a visitor in its place.
            "title": val.get("title") or occupation,
            "occupation": occupation,
            "posted": iso(val.get("posted")),
            "education": val.get("education") or None,
            "location": val.get("location") or None,
            "office": val.get("office") or None,
            "region": "COMUNIDAD DE MADRID",
        })
    return out, missing


def cmd_jobs(a):
    code, page = fetch(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}.")
    rows, missing = read_table(page)
    if rows is None:
        die(f"{LIST}: no `#tablaTodasOfertas` — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
    if missing:
        die(f"{LIST}: the table's header no longer names {missing} — the columns are not guessed.", EXIT_PARTIAL)
    seen, emitted, bad = set(), 0, 0
    for rec in rows:
        if rec is None:
            bad += 1
            continue
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{len(rows)} row(s) served, {len(seen)} distinct, {emitted} emitted, {bad} unreadable. "
         f"**The page states no total**: this is what was served, not a count the host confirms.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Comunidad de Madrid's public-employment offers, from the virtual office's own table.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the public table serves")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
