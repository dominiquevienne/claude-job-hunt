#!/usr/bin/env python3
"""Trabaja en el Estado (`www.trabajaenelestado.cl`, Servicio Civil) — Chile's public-service job calls, through the Elasticsearch route the page names and posts to itself; `hits.total` printed beside every walk; the detail addresses point at a host that says no and are never fetched. Issue #302.

  trabajaenelestado.py list [--estado postulacion|evaluacion|finalizadas|todos] [--region regionNN] [--pages N] [--max-age DAYS] [--limit N]

**`Estado: postulacion` DOES NOT MEAN OPEN (#2080).** The index keeps that state after `Fecha cierre
Convocatoria`: on 2026-12-09, 313 of its 326 «postulacion» calls were already closed, among them all
255 whose address is on `www.empleospublicos.cl`, and 13 were open. So a call is emitted only when
its closing date is today or later, Chile's date; the closed are counted apart, never emitted. With no
readable closing date, a call opened more than `--max-age` days ago (60) is set aside too, and the
others are emitted and counted. The run line adds emitted and set aside up to the calls read, next to
the index's total. `--estado evaluacion|finalizadas|todos` asks for closed calls, so it filters nothing.

THE ROUTE IS THE PAGE'S OWN DATA CALL. `www.trabajaenelestado.cl` is a jQuery page whose
`doSearch()` posts a JSON query to

  POST https://elastic.serviciocivil.cl/listado_teee/_doc/_search     {from, size: 36, sort, query: {bool: {must: [{term: {"Estado": "postulacion"}}, …]}}}

and reads `hits.total` and `hits.hits[]._source`. This adapter sends the same shape — the
same index, the same `term` filters the page's buttons send (`Estado`, `Codigo Region`), the
page's own page size — with two differences said out loud: **the page's sort is a Painless
`_script`; this adapter sorts by the plain field `Datesum` (then `ID Conv`), because a client
does not send scripts to someone else's cluster** — descending since #2080: `Datesum` follows the
closing date (326 of 326 in order), so a bounded walk reads the open calls first; and `track_total_hits: true`, so the total
is exact. The rules: `elastic.serviciocivil.cl/robots.txt` is 404 — an absence, certain, open;
`www.trabajaenelestado.cl/robots.txt` is an S3 `AccessDenied` — an absence since #283. No
Crawl-delay; 2 s is ours. Elasticsearch's window is 10 000 (`from + size`), which the page
itself caps at; the adapter stops there and says so.

THE RECORD (`_source`, the site's own field names): `ID Conv` (id), `Cargo` (title),
`Institucion/Entidad` (employer — the State's own service), `Ministerio`, `Region` and `Codigo
Region`, `Ciudad`, `Area de Trabajo`, `Cargo Profesional`, `Tipo Convocatoria` (EEPP …),
`Tipo Postulacion`, `Fecha inicio/cierre Convocatoria` (DD/MM/YYYY H:MM:SS, as stored),
`Estado` (postulacion / evaluacion / finalizadas), `URL`. **`Ganador` — the name of the
person appointed on a finished call — is personal data and is never emitted.**

**THE DETAIL IS NEVER FETCHED.** Most `URL`s (255 of 349 on the day) are
`https://www.empleospublicos.cl/pub/convocatorias/…` (the JUNJI feed points at `junji.myfront.cl`), and `www.empleospublicos.cl` published
`User-agent: * / Disallow: /` in September 2026 (`chile-public-sector.md`); on 2026-12-09 its
`robots.txt` answered 403, an absence of rules (#283). The address is emitted as the
record's own field — a user may open it — and **this adapter never fetches it and has no
`ad` command**: the listing IS the record.

Measured 2026-09-13 23:59 UTC by the declared client: `Estado: postulacion` → `hits.total`
349, 36 a page; the record above from the first page.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "elastic.serviciocivil.cl"
SEARCH = f"https://{HOST}/listado_teee/_doc/_search"
SITE = "https://www.trabajaenelestado.cl"
PAGE_SIZE = 36            # the page's own `pCantidadXPag`
WINDOW = 10000            # Elasticsearch's from+size ceiling, which the page itself caps at
MAX_AGE = 60
ESTADOS = ("postulacion", "evaluacion", "finalizadas", "todos")
REFUSING_HOST = "www.empleospublicos.cl"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1398 T5: what a `list` run must produce to count as working — the three keys were
# filled on every one of the 48 records this command emitted in the suite on 2026-12-04.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[trabajaenelestado] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)   # no rules file on the index host; 2 s is ours


def request(body):
    """One POST of the query — (code, text)."""
    gate(SEARCH)
    _PACE.wait()
    req = urllib.request.Request(wire_url(SEARCH), data=json.dumps(body).encode(), method="POST",
                                 headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{SEARCH}: {type(e).__name__}: {e}")


def th(n):
    return f"{n:,}".replace(",", " ")


def query(estado, region, start):
    """The shape the page's own `doSearch()` posts — its `term` filters, its size — with a plain sort in place of its script."""
    must = []
    if estado != "todos":
        must.append({"term": {"Estado": estado}})
    if region:
        must.append({"term": {"Codigo Region": region}})
    return {"from": start, "size": PAGE_SIZE, "track_total_hits": True,
            "sort": [{"Datesum": "desc"}, {"ID Conv.keyword": "asc"}],   # latest closing date first
            "query": {"bool": {"must": must}} if must else {"match_all": {}}}


def total_of(d):
    t = (d.get("hits") or {}).get("total")
    if isinstance(t, dict):
        t = t.get("value")
    return t if isinstance(t, int) else None


def record(src, es_id=None):
    """The site's `ID Conv` is the id; **28 of 349 records on the day carried none** (the JUNJI feed) — the index's own `_id` stands in, and the record says so."""
    conv = str(src.get("ID Conv") or "").strip()
    ident = conv or (str(es_id).strip() if es_id else "")
    url = (src.get("URL") or "").strip() or None
    return {
        "source": "trabajaenelestado", "country": "CL", "ledger_id": f"trabajaenelestado:{ident}", "id": ident,
        "id_is_index_id": not conv,   # true when the site gave no `ID Conv` and the index's `_id` is used
        "url": url,
        "url_not_fetched": f"{REFUSING_HOST}: the address is the record's own field, never read by this adapter — the listing is the record" if url and REFUSING_HOST in url else None,
        "title": (src.get("Cargo") or "").strip() or None,
        "employer": (src.get("Institucion/Entidad") or "").strip() or None,   # the State's own service — the employer
        "ministry": (src.get("Ministerio") or "").strip() or None,
        "region": (src.get("Region") or "").strip() or None, "region_code": src.get("Codigo Region") or None,
        "city": (src.get("Ciudad") or "").strip() or None,
        "area": (src.get("Area de Trabajo") or "").strip() or None,
        "professional_category": (src.get("Cargo Profesional") or "").strip() or None,
        "call_type": src.get("Tipo Convocatoria") or None,
        "application_type": src.get("Tipo Postulacion") or None,
        "opens": src.get("Fecha inicio Convocatoria") or None,          # DD/MM/YYYY H:MM:SS as stored
        "closes": src.get("Fecha cierre Convocatoria") or None,
        "status": src.get("Estado") or None,
        # `Ganador` — the appointed person's name on finished calls — is personal data and is not emitted
        "language": "es",
    }


def chile_today(utc=None):
    """Chile's date (`America/Santiago`), computed here because Windows ships no tz database: UTC-4 from
    the first Sunday of April on or after the 2nd (03:00 UTC) to the first Sunday of September on or
    after the 2nd (04:00 UTC), UTC-3 otherwise."""
    utc = utc or datetime.datetime.now(datetime.timezone.utc)

    def sunday(month, hour):
        d = datetime.datetime(utc.year, month, 2, hour, tzinfo=datetime.timezone.utc)
        return d + datetime.timedelta(days=(6 - d.weekday()) % 7)

    winter = sunday(4, 3) <= utc < sunday(9, 4)
    return (utc - datetime.timedelta(hours=4 if winter else 3)).date()


def day(s):
    """The date of «03/06/2026 23:59:00» (DD/MM/YYYY), or None."""
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)", s or "")
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except ValueError:
        return None


def verdict(r, today, max_age):
    """"open", "undated", "closed" or "old". **The index keeps `Estado: postulacion` on calls past their
    closing date (#2080), so the state alone never says open.** A call closing today is open."""
    closes = day(r["closes"])
    if closes:
        return "closed" if closes < today else "open"
    opens = day(r["opens"])
    return "old" if opens and (today - opens).days > max_age else "undated"


def cmd_list(a, today=None):
    if a.estado not in ESTADOS:
        die(f"--estado {a.estado!r}: the site's states are {', '.join(ESTADOS)}")
    today = today or chile_today()
    judged = a.estado == "postulacion"      # the other states are asked for as closed or in evaluation
    rows, seen, start, pageno, total = [], set(), 0, 0, None
    aside = {"closed": 0, "old": 0}
    undated = 0
    where = f"(Estado {a.estado}" + (f", {a.region}" if a.region else "") + ")"
    while True:
        pageno += 1
        code, text = request(query(a.estado, a.region, start))
        if code != 200:
            die(f"{SEARCH} (page {pageno}): HTTP {code}", EXIT_PARTIAL if code < 500 else EXIT_PARTIAL)
        try:
            d = json.loads(text)
        except ValueError:
            die(f"{SEARCH} (page {pageno}): not JSON ({len(text)} characters)", EXIT_PARTIAL)
        if total is None:
            total = total_of(d)
            if total is None:
                die(f"{SEARCH}: no `hits.total` in the answer — the index's shape changed; a walk without it is not compared.", EXIT_PARTIAL)
        hits = (d.get("hits") or {}).get("hits") or []
        new = 0
        for h in hits:
            r = record(h.get("_source") or {}, h.get("_id"))
            if not r["id"] or r["id"] in seen:
                continue
            seen.add(r["id"])
            new += 1
            v = verdict(r, today, a.max_age) if judged else "open"
            if v in aside:
                aside[v] += 1
                continue
            undated += v == "undated"
            rows.append(r)
        start += PAGE_SIZE
        if not hits or new == 0 or len(seen) >= total:
            break
        if a.pages and pageno >= a.pages:
            break
        if a.limit and len(rows) >= a.limit:
            break
        if start >= WINDOW:
            note(f"the index's window ends at {th(WINDOW)}; {th(total)} stated — the rest is not reachable by paging, as the page itself caps.")
            break
    emitted = rows[:a.limit] if a.limit else rows
    for r in emitted:
        print(json.dumps(r, ensure_ascii=False))
    n, read = len(emitted), len(seen)
    parts = f"{th(n)} emitted"
    if judged:
        parts += (f" + {th(aside['closed'])} set aside as closed (closing date before {today.isoformat()}, Chile; the index "
                  f"still says `postulacion`) + {th(aside['old'])} set aside with no closing date and opened more than "
                  f"{a.max_age} days ago (`--max-age`)")
    cut = len(rows) - n
    if cut:
        parts += f" + {th(cut)} open and not printed (--limit)"
    total_parts = n + cut + sum(aside.values())
    if total_parts != read:
        die(f"{parts} make {th(total_parts)}, but {th(read)} calls were read — a call was lost.", EXIT_BROKEN)
    bounded = (a.pages and pageno >= a.pages and total > pageno * PAGE_SIZE) or (a.limit and a.limit < total)
    head = f"{parts} = {th(read)} read over {pageno} page(s); index states {th(total)} {where} — "
    if bounded and read < total:
        note(head + f"{th(total - read)} not read: bounded by request (--pages/--limit), latest closing dates first, not a shortfall.")
    elif read == total:
        note(head + "equal.")
    else:
        note(head + f"{th(abs(total - read))} " + ("short" if total > read else "more read than the index states") + ".")
    if undated:
        note(f"{th(undated)} emitted without a readable closing date.")
    if judged and not n and sum(aside.values()):
        note("0 open today: every call read is closed or too old — the index's state, not a failure (#1398). "
             f"0 open today among the {sum(aside.values())} read.")
    refusing = sum(1 for r in emitted if r["url_not_fetched"])
    note(f"{th(refusing)} of the {th(n)} emitted addresses are on {REFUSING_HOST} — every address is emitted as data and none is fetched; there is no `ad` command.")


def main():
    p = argparse.ArgumentParser(description="Trabaja en el Estado — Chile's public-service calls through the Elasticsearch route the page posts to itself; hits.total beside every walk; the appointed person's name never emitted; the refusing host never fetched. Issue #302.")
    sub = p.add_subparsers(dest="cmd", required=True)
    l_ = sub.add_parser("list", help="the calls, 36 a page, 2 s apart, 10 pages unless told otherwise")
    l_.add_argument("--estado", default="postulacion", help="postulacion (open — the page's default) · evaluacion · finalizadas · todos")
    l_.add_argument("--region", help="the site's own code — region13 is the Región Metropolitana")
    l_.add_argument("--pages", type=int, default=10)
    l_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"a call with no closing date is emitted only if it opened at most this many days ago (default {MAX_AGE})")
    l_.add_argument("--limit", type=int)
    l_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
