#!/usr/bin/env python3
"""SAE — Servicio Andaluz de Empleo (`saempleo.es`, Spain): every published offer in ONE request.

  sae.py jobs [--limit N]

THE ROUTE IS THE APPLICATION'S OWN

The candidates' application (`/ags/candidaturas/`, an Angular shell) reads its
configuration `hermes.baseURL = "MS-HERMES/hermes"`, `hermes.ofertasPublicadas =
"ofertas/ofertaspublicadas"`, and its own caller posts an EMPTY body:
`POST /ags/api/MS-HERMES/hermes/ofertas/ofertaspublicadas {}`. Filtering,
sorting and paging happen in the browser, so one answer is the whole list:
555 offers, 555 distinct `idOferta`, on 2026-12-07 (577 on 2026-10-05). The
host serves no `robots.txt` (404, `certain: True`).

THE SALARY IS STATED ON EVERY OFFER

`salarioMensualBrutoMinimo` — a monthly gross FLOOR in euros — is carried as
`salary_min`, `salary_currency` EUR, `salary_period` MONTH, `salary_gross`.
`puestosOfertados` is carried as `positions`: an offer is not a post.

THE NATIONAL NUMBERING

`idOferta` is `01-2026-12345`; the Sistema Nacional de Empleo (`sne.py`, #1650)
writes the same offer `012026012345`. `national_id` carries that form: on
2026-12-07 all 515 Andalusian offers of the national PDF were among these 555.

THE ADDRESS

The application has a public detail route, `/lista-ofertas-publicas/detalle-oferta`,
but the parameter that names the offer was not established in its bundle, and
it is not guessed. `url` is the public list, whose own text filter matches
`idOferta`.

WHAT IS NEVER CARRIED

The payload declares no e-mail, telephone or employer. Its one free text,
`textoLibreDifusion`, is carried through the e-mail and telephone scrub, and
any marker is declared.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _withheld import is_date, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "saempleo.es"
API = f"https://{HOST}/ags/api/MS-HERMES/hermes/ofertas/ofertaspublicadas"
PUBLIC_LIST = f"https://{HOST}/ags/candidaturas/lista-ofertas-publicas/lista"
ID = re.compile(r"^(\d{2})-(\d{4})-(\d{1,6})$")
DAY = re.compile(r"^(\d{2})-(\d{2})-(\d{4})")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 9

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1020: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sae] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host serves no rules and so no `Crawl-delay`; one request a run, and 2 s are ours anyway.
_PACE = Pace(HOST, own=2.0)


def post_list():
    gate(API)
    _PACE.wait()
    req = urllib.request.Request(wire_url(API), data=b"{}", headers={
        "User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=180) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{API}: {type(e).__name__}: {e}")


def _is_a_dated_span(g):
    parts = re.split(r"\s*[-–—]\s*", g.strip())
    return len(parts) == 2 and all(is_date(x) for x in parts)


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g) or _is_a_dated_span(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s))


def name(v):
    return (v.get("nombre") or None) if isinstance(v, dict) else None


def iso(s):
    m = DAY.match(s or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def record(x):
    oid = x.get("idOferta")
    m = ID.match(oid or "")
    if not m:
        return None
    salary = x.get("salarioMensualBrutoMinimo")
    salary = salary if isinstance(salary, (int, float)) and salary > 0 else None
    multiple = [name(u.get("municipio")) for u in (x.get("ubicacionesMultiples") or []) if isinstance(u, dict)]
    rec = {
        "source": "sae", "country": "ES",
        "ledger_id": f"sae:{oid}", "id": oid,
        "national_id": f"{m.group(1)}{m.group(2)}{int(m.group(3)):06d}",
        "url": PUBLIC_LIST,
        "title": (x.get("denominacionPuesto") or "").strip() or name(x.get("ocupacionPrincipal")),
        "occupation": name(x.get("ocupacionPrincipal")),
        "location": name(x.get("municipio")), "province": name(x.get("provincia")),
        "other_locations": [v for v in multiple if v] or None,
        "itinerant": bool(x.get("ubicacionesItinerantes")),
        "contract": name(x.get("tipoContrato")), "workday": name(x.get("jornadaLaboral")),
        "category": name(x.get("categoria")), "subcategory": name(x.get("subcategoria")),
        "positions": x.get("puestosOfertados") if isinstance(x.get("puestosOfertados"), int) else None,
        "salary_min": salary, "salary_currency": "EUR" if salary else None,
        "salary_period": "MONTH" if salary else None, "salary_gross": True if salary else None,
        "posted": iso(x.get("fechaInicio")), "closes": iso(x.get("fechaFin")),
        "details": scrub(re.sub(r"\s+", " ", x.get("textoLibreDifusion") or "").strip()) or None,
    }
    held = taken(rec)
    if held:
        rec["withheld_fields"] = held
        if withheld_a_contact(held):
            rec["contacts_withheld"] = True
    return rec


def cmd_jobs(a):
    code, body = post_list()
    if code != 200:
        die(f"{API}: HTTP {code}.")
    try:
        items = json.loads(body)
    except ValueError:
        die(f"{API}: {len(body)} characters that are not JSON — a misreading, not an empty board.", EXIT_PARTIAL)
    if not isinstance(items, list):
        die(f"{API}: a {type(items).__name__}, not the list the application reads.", EXIT_PARTIAL)
    seen, emitted, bad = set(), 0, 0
    for x in items:
        rec = record(x) if isinstance(x, dict) else None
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
    note(f"{len(items)} offer(s) in one answer; {len(seen)} distinct, {emitted} emitted, {bad} unreadable. "
         f"**The host states no total**: the answer is the whole list the application pages itself.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Andalusian public-employment offers from the SAE, in one request.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every published offer")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
