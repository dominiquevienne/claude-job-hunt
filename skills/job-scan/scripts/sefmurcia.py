#!/usr/bin/env python3
"""SEF — Servicio Regional de Empleo y Formación, Región de Murcia (`sefoficinavirtual.carm.es`, Spain).

  sefmurcia.py jobs [--limit N]

THE OFFERS LIVE ON THE VIRTUAL OFFICE, NOT ON THE PORTAL

`www.sefcarm.es` «Ofertas de empleo» (`/ciudadania/busco-empleo/ofertas-de-empleo`)
links «Ofertas de trabajo en la Región de Murcia» to
`sefoficinavirtual.carm.es/sefoficinavirtual/public/oferta/ofertas.xhtml` — a
PrimeFaces page whose table states its own extent: `rowCount:177`, 20 rows a
page, «1 de 9 (177 resultados)» on 2026-12-07. That host serves no `robots.txt`
(404, `certain: True` — a 404 is knowledge: no file, no rules).

ONE GET, THEN THE TABLE'S OWN PAGINATOR

The first page arrives with the GET. The next pages are what the paginator
posts: `javax.faces.partial.ajax`, the table as source, execute and render,
`<table>_pagination`, `<table>_first` and `_rows`, the form and its
`javax.faces.ViewState`, with the session cookie of the GET. Page 2 answered
200 with 20 identifiers, none of page 1's (2026-12-07).

**The board states its total**, `rowCount` in the page's own widget call, and
the run reports what it read against it.

EACH ROW

«Número Oferta» (12 digits, the national numbering: 19 of the first 20 are in
the Sistema Nacional de Empleo's Murcia PDF, `sne.py`, #1650), «Descripción»
(the trade) and «Municipio». The detail page,
`/sefoficinavirtual/public/oferta/detalle-oferta.xhtml?id=<id>`, is a GET
without a session; it is the record's `url`. Nothing else is carried, so no
contact can be.

No `Crawl-delay` exists to read; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import http.cookiejar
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

HOST = "sefoficinavirtual.carm.es"
LIST = f"https://{HOST}/sefoficinavirtual/public/oferta/ofertas.xhtml"
DETAIL = f"https://{HOST}/sefoficinavirtual/public/oferta/detalle-oferta.xhtml?id={{}}"
TABLE, FORM = "formListado:tablaListado", "formListado"

WIDGET = re.compile(r'PrimeFaces\.cw\("DataTable","[^"]*",\{id:"' + re.escape(TABLE)
                    + r'".*?rows:(\d+),rowCount:(\d+)', re.S)
VIEWSTATE = re.compile(r'name="javax\.faces\.ViewState"[^>]*value="([^"]+)"'
                       r'|<update id="[^"]*javax\.faces\.ViewState[^"]*"><!\[CDATA\[(.*?)\]\]>', re.S)
ROW = re.compile(r'(?s)<tr data-ri="\d+"[^>]*>(.*?)</tr>')
CELL = re.compile(r"(?s)<td[^>]*>(.*?)</td>")
DETAIL_ID = re.compile(r"detalle-oferta\.xhtml\?id=(\d+)")
NUMBER = re.compile(r"^\d{12}$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1016: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sefmurcia] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host serves no rules and so no `Crawl-delay`; this spacing is ours, and declared as ours.
_PACE = Pace(HOST, own=2.0)
# The paginator's ViewState belongs to the GET's session: the posts go with its cookie.
_OPENER = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, data=None):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"}
    if data is not None:
        headers.update({"Faces-Request": "partial/ajax", "X-Requested-With": "XMLHttpRequest",
                        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(wire_url(url), data=data, headers=headers)
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def rows_of(page):
    """[(record or None)] for each table row of a page or a partial answer."""
    out = []
    for row in ROW.findall(page):
        cells = [text(c) for c in CELL.findall(row)]
        did = DETAIL_ID.search(row)
        number = re.sub(r"\s+", "", cells[0]) if cells else ""
        if len(cells) < 3 or not NUMBER.match(number):
            out.append(None)
            continue
        out.append({
            "source": "sefmurcia", "country": "ES",
            "ledger_id": f"sefmurcia:{number}", "id": number,
            "url": DETAIL.format(did.group(1)) if did else LIST,
            "detail_id": did.group(1) if did else None,
            "title": cells[1] or None,
            "location": cells[2] or None,
            "region": "REGIÓN DE MURCIA",
        })
    return out


def viewstate(page):
    m = VIEWSTATE.search(page)
    return (m.group(1) or m.group(2)) if m else None


def cmd_jobs(a):
    code, page = fetch(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}.")
    w = WIDGET.search(page)
    vs = viewstate(page)
    if not w or not vs:
        die(f"{LIST}: no `{TABLE}` widget or no ViewState — the page changed; a misreading, "
            f"not an empty board.", EXIT_PARTIAL)
    size, total = int(w.group(1)), int(w.group(2))
    seen, emitted, bad, pages_read, failed = set(), 0, 0, 0, []
    first = 0
    while True:
        if first == 0:
            got = rows_of(page)
        else:
            code, part = fetch(LIST, {
                "javax.faces.partial.ajax": "true", "javax.faces.source": TABLE,
                "javax.faces.partial.execute": TABLE, "javax.faces.partial.render": TABLE,
                TABLE + "_pagination": "true", TABLE + "_first": str(first), TABLE + "_rows": str(size),
                TABLE + "_skipChildren": "true", TABLE + "_encodeFeature": "true",
                FORM: FORM, "javax.faces.ViewState": vs})
            if code != 200:
                failed.append((first, f"HTTP {code}"))
                break
            got = rows_of(part)
            vs = viewstate(part) or vs
        pages_read += 1
        if not got:
            failed.append((first, "no row"))
            break
        for rec in got:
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
        first += size
        if first >= total or (a.limit and emitted >= a.limit):
            break
    short = total - len(seen) if not a.limit else 0
    note(f"{pages_read} page(s) of {size} read; the board states {total}; {len(seen)} distinct, "
         f"{emitted} emitted; {bad} row(s) unreadable"
         + (f"; FAILED at row {failed[0][0]} ({failed[0][1]})" if failed else "")
         + (f". **{short} fewer than the board states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Región de Murcia's public-employment offers, from the SEF virtual office's own table.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the table lists, page by page, against the total it states")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
