#!/usr/bin/env python3
"""Emplea+, FEDECAMARA (`app.fedecamarahn.org`, Honduras): the chambers of commerce's public offers, read from the
list the page itself asks `api.fedecamarahn.org` for. **136 offers stated on 2026-12-14, 20 a page, newest first.**

  empleamas_hn.py list [--days 60] [--full]

THE DECISION (Q60, the owner, 2026-12-14): the public POST a page sends itself, with no key and no sign-in, may be
replayed over HTTP. **It is the page's own request, replayed as it is built: no filter is invented.** The body is read
from the page's bundle (`assets/Offers_public_available.<hash>.js`, `Lista_oferta` and `contar`), with the page's
initial values: every department, every profession, no keyword, every age, 20 a page.

THE RULES (#2135): `api.fedecamarahn.org/robots.txt` answered HTTP 500 on 2026-12-14 — a missed read is an absence of
rules (#283), `certain` false. The app's rules path serves the app shell: no rules. No terms of use were found. The
page sends `Authorization: Bearer null` for a visitor without an account: not a key, and not sent here.

THE ROUTE: `POST /api/OfertaLaboral/countofertaslaborales` gives the number of offers (page 0, as the page asks it),
then `POST /api/OfertaLaboral/GetOfertasLaboralesPublic` gives page N, a JSON list of 20. Pages are counted as the page
counts them: `ceil(count / 20)`. The list is newest first (`diastrascurridos`, days since posting, rises).

WHAT IS EMITTED: an offer that is active, whose closing date has not passed, and that is `--days` old or less (60 by
default, the bound of the card: **old offers are never removed from this board**). An inactive, closed or older offer
is counted apart, never emitted. Without `--full` the walk stops after the first page that holds an older offer: the
list is newest first, and that is said. **The employer's e-mail, phone and address travel in every record: none of
them leaves this tool.** «Empresa requiere contratar» is the board hiding the employer: `employer` is null.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import math
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import kept_zero
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "api.fedecamarahn.org"
APP = "https://app.fedecamarahn.org"
BASE = f"https://{HOST}/api/OfertaLaboral"
COUNT = BASE + "/countofertaslaborales"
LIST = BASE + "/GetOfertasLaboralesPublic"
PAGE_SIZE = 20        # the page's own `page: 20`
MAX_PAGES = 40        # a fence, not a sample: 7 pages on 2026-12-14
HIDDEN = "Empresa requiere contratar"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "posted", "closes",
        "age_days", "vacancies", "area", "education", "experience")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[empleamas_hn] {msg}", file=sys.stderr)


def body(page):
    """The body the page builds itself, with its initial values; only the page number moves."""
    return {"depto": "0", "profesion": "Todos", "nombreofer": "0", "PageSize": PAGE_SIZE, "PageNumber": page,
            "cantdias": 0}


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST or parts.query or f"https://{HOST}{parts.path}" not in (COUNT, LIST):
        die(f"{url}: not one of the two requests the public offers page sends to {HOST} — never sent")
    return a


_PACE = Pace(HOST, own=2.0)


def post(url, page):
    """(code, parsed JSON or None)."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), data=json.dumps(body(page)).encode(), method="POST",
                                 headers={"User-Agent": UA, "Content-Type": "application/json",
                                          "Accept": "application/json", "Accept-Language": "es"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            text = decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, None
    try:
        return 200, json.loads(text)
    except ValueError:
        return 200, None


def _date(s):
    try:
        d, m, y = (int(x) for x in str(s or "").strip().split("/"))
        return datetime.date(y, m, d)
    except ValueError:
        return None


def _s(v):
    v = " ".join(str(v).split()) if v is not None else ""
    return v or None


def entry(o):
    """One dict, or None for an offer that does not read (no id, no title, no readable dates)."""
    if not isinstance(o, dict):
        return None
    posted, closes = _date(o.get("fechaCreacion")), _date(o.get("fechaFinPostulacion"))
    oid, title = _s(o.get("idOferta")), _s(o.get("tituloOferta"))
    if not (oid and title and posted and closes and isinstance(o.get("ofertaActiva"), bool)):
        return None
    employer = _s(o.get("nombreComercialEmpesa")) or _s(o.get("nombreEmpresa"))
    town = _s(o.get("municipioOferta"))
    region = _s(o.get("departamentoOferta_Laboral")) or _s(o.get("departamenteoOferta"))
    place = ", ".join(x for x in (town, region) if x) or None
    vac = o.get("vacantes")
    return {"id": oid, "title": title, "employer": None if employer == HIDDEN else employer,
            "hidden": employer == HIDDEN, "location": place, "posted": posted, "closes": closes,
            "active": o["ofertaActiva"], "vacancies": vac if isinstance(vac, int) and not isinstance(vac, bool) else None,
            "area": _s(o.get("areasProfesiones")), "education": _s(o.get("nivelEstudio")),
            "experience": _s(o.get("experiencia"))}


def record(e, today):
    return {"source": "empleamas_hn", "country": "HN", "ledger_id": f"empleamas_hn:{e['id']}", "id": e["id"],
            "url": f"{APP}/offers_public_available/{e['id']}", "title": e["title"], "employer": e["employer"],
            "location": e["location"], "posted": e["posted"].isoformat(), "closes": e["closes"].isoformat(),
            "age_days": (today - e["posted"]).days, "vacancies": e["vacancies"], "area": e["area"],
            "education": e["education"], "experience": e["experience"]}


def cmd_list(a, get=None, today=None):
    get = get or post
    today = today or datetime.date.today()
    code, stated = get(COUNT, 0)
    if code != 200 or not isinstance(stated, int) or isinstance(stated, bool) or stated < 0:
        die(f"{COUNT}: HTTP {code}, no count of offers — the list did not read; this is not an empty board.",
            EXIT_PARTIAL)
    pages = math.ceil(stated / PAGE_SIZE)
    read = emitted = inactive = closed = old = unread = missed = hidden = 0
    seen, n, stop = set(), 0, None
    for n in range(1, min(pages, MAX_PAGES) + 1):
        code, data = get(LIST, n)
        if code != 200 or not isinstance(data, list) or (not data and n <= pages):
            note(f"page {n}: HTTP {code}, no list — not read, named here")
            missed += 1
            if n == 1:
                die(f"{LIST} page 1: HTTP {code}, no list although {stated} offers are stated — this is not an "
                    f"empty board.", EXIT_PARTIAL)
            break
        page_old = False
        for o in data:
            e = entry(o)
            if e is None:
                unread += 1
                continue
            if e["id"] in seen:
                continue
            seen.add(e["id"])
            read += 1
            if (today - e["posted"]).days > a.days:
                old += 1
                page_old = True
                continue
            if not e["active"]:
                inactive += 1
                continue
            if e["closes"] < today:
                closed += 1
                continue
            hidden += e["hidden"]
            rec = record(e, today)
            print(json.dumps({k: rec[k] for k in KEEP}, ensure_ascii=False), flush=True)
            emitted += 1
        if page_old and not a.full and n < pages:
            stop = n
            break
    note(f"{stated} offers stated, {pages} page(s) of {PAGE_SIZE}; {n} read; {read} offer(s) read: **emitted "
         f"{emitted}** (active, open on {today.isoformat()}, {a.days} days old or less) · older than {a.days} days: "
         f"{old} · inactive: {inactive} · closed: {closed} · offers that do not read: {unread} · pages not read: "
         f"{missed}.")
    if stop:
        note(f"stopped after page {stop}: it holds an offer older than {a.days} days and the list is newest first; "
             f"pages {stop + 1}–{pages} are not read (--full reads them).")
    if hidden:
        note(f"{hidden} emitted offer(s) hide the employer («{HIDDEN}»): `employer` is null.")
    if a.full and not missed and n == pages and read + unread != stated:
        note(f"the walk read {read + unread} offers against {stated} stated — said, not corrected.")
    if not emitted and read and not unread and not missed:
        note(kept_zero(read))
    if unread or missed or pages > MAX_PAGES:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Emplea+ (FEDECAMARA, Honduras): the public offers, as the page asks.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the public offers, newest first; no advert page is opened")
    s.add_argument("--days", type=int, default=60, help="emit offers this many days old or less (default 60)")
    s.add_argument("--full", action="store_true", help="read every page the count gives, not only to the first older one")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
