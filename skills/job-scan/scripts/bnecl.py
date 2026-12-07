#!/usr/bin/env python3
"""Read Chile's Bolsa Nacional de Empleo through the JSON API its own job pages call.

`bne.gob.cl`, the national employment service. **No key, no cookie, no browser.**

**REBUILT 2026-12-07 (#1463).** The site the first version read is gone: `sitemap.xml`
answers 404, `robots.txt` went from 67 bytes (`Allow: /`) to Drupal's stock 2 141, the
root is Drupal 11, and the job pages are a separate Next.js app — `/ofertas/<id>` (plural
now) and `/buscar-empleo`, ~30 kB each, rendered client-side, **no JobPosting** and no
advert data in the HTML. The data comes from the app's own API, on the same host, read
from its bundle and measured that day under the declared identity:

  POST /api/ofertas/busqueda?page=<n>&size=<m>   body `{}`  → Spring `Page` JSON:
       `content[]`, `totalElements` (6 779 that morning), `totalPages`; size=100 answers 100
  GET  /api/ofertas/publica/<idOferta>           → the advert, JSON, no authentication
  GET  /api/ofertas/publica/codigo/<codigo>      → `{codigoOferta, idOferta}` — a resolver

`robots.txt` refuses none of these paths (it disallows `/core/`, `/profiles/`, `/admin/`,
`/search/`, user paths). **The pages load reCAPTCHA v3, and neither call needs a token:
this adapter never sends one and never solves one.** A call that starts demanding one is
a refusal, said as such.

THE LEDGER KEY DID NOT MOVE. `codigoOferta` is `YYYY-NNNNNN`, the form the first version
read off `/oferta/<id>`, so `bne.cl:<codigo>` rows written before keep their identity. The
URL is the new one, `/ofertas/<idOferta>`.

THE EMPLOYER AND THE PAY ARE SHOWN ONLY WHEN THE ADVERT SAYS SO. The detail carries
`mostrarEmpresa` and `mostrarSueldo`; when either is false, the field is not emitted. The
search list carries the employer's trade name as the site's own search shows it.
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

from _pace import Pace
from _robots import allowed as robots_allowed, full_path
from _ua import UA
from _zero import zero_note
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.bne.gob.cl"
BASE = f"https://{HOST}"
SEARCH = BASE + "/api/ofertas/busqueda"
DETAIL = BASE + "/api/ofertas/publica/{}"
BY_CODE = BASE + "/api/ofertas/publica/codigo/{}"
PAGE_URL = BASE + "/ofertas/{}"
MAX_SIZE = 100          # measured: size=100 answers 100 items

EXIT_BROKEN, EXIT_GONE, EXIT_REFUSED, EXIT_UNKNOWN = 2, 3, 7, 8

CODE_RE = re.compile(r"^\d{4}-\d+$")
OFERTAS_RE = re.compile(r"/ofertas/(\d+)")
OLD_RE = re.compile(r"/oferta/(\d{4}-\d+)")

# #1398 T5: what a `search` run must produce to count as working — measured LIVE on
# 2026-12-07 after the rebuild (#1463): title, url, ledger_id filled on every record.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}

_PACE = Pace(HOST, own=1.0)   # the host writes no Crawl-delay — one second is ours


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bne.cl] {msg}", file=sys.stderr)


def _gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    # **An unknown is not a refusal, and `not None` is `True` for both.**
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)


def call(url, body=None):
    """`(status, parsed JSON or None)`. POST when a body is given."""
    _gate(url)
    _PACE.wait()
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method="GET" if body is None else "POST",
                                 headers={"User-Agent": UA, "Accept": "application/json",
                                          "Content-Type": "application/json"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            raw = r.read()
            code = r.getcode()
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {e}")
    try:
        return code, json.loads(raw.decode("utf-8"))
    except ValueError:
        die(f"{url}: HTTP {code}, {len(raw)} bytes that are not JSON. The API answered "
            f"something else — a challenge page, a maintenance page, or a moved route. "
            f"Not an empty board.")


def name(v):
    return v.get("nombre") if isinstance(v, dict) else None


def card(item):
    """One record from a search item."""
    code = item.get("codigoOferta")
    ident = item.get("id")
    emp = item.get("empresario") if isinstance(item.get("empresario"), dict) else {}
    desc = item.get("descripcion") or ""
    return {
        "id": code,
        "ledger_id": f"bne.cl:{code}" if code else None,
        "id_oferta": ident,
        "url": PAGE_URL.format(ident) if ident is not None else None,
        "title": (item.get("nombrePuesto") or "").strip() or None,
        "company": (emp.get("nombreComercial") or "").strip() or None,
        "location_text": " · ".join(x for x in (name(item.get("comuna")),
                                                name(item.get("region"))) if x) or None,
        "schedule": name(item.get("jornadaLaboral")),
        "posted": item.get("fechaPublicacion"),
        # `rangoSalarial` is `{id, nombre}` — a named band, the site's own words, never parsed.
        "salary_text": name(item.get("rangoSalarial")) if item.get("mostrarSueldo") else None,
        "description_chars": len(desc),
    }


def page(n, size):
    status, d = call(f"{SEARCH}?page={n}&size={size}", body={})
    if status != 200:
        die(f"{SEARCH}?page={n}: HTTP {status}", EXIT_BROKEN if status < 500 else EXIT_GONE)
    if not isinstance(d, dict) or not isinstance(d.get("content"), list):
        die(f"{SEARCH}?page={n}: JSON without a `content` list — the API changed shape.")
    return d


def cmd_count(a):
    d = page(0, 1)
    print(json.dumps({"total_elements": d.get("totalElements")}, ensure_ascii=False))


def cmd_search(a):
    size = max(1, min(a.size, MAX_SIZE))
    want = (a.keyword or "").strip().lower()
    total, kept, read, n = None, 0, 0, 0
    seen = set()
    while n < a.pages:
        d = page(n, size)
        if total is None:
            total = d.get("totalElements")
        items = d["content"]
        if not items:
            break
        fresh = 0
        for it in items:
            c = card(it)
            if not c["ledger_id"] or c["ledger_id"] in seen:
                continue
            seen.add(c["ledger_id"])
            fresh += 1
            read += 1
            if want:
                hay = " ".join(str(c.get(k) or "") for k in
                               ("title", "company", "location_text")).lower()
                if want not in hay:
                    continue
            print(json.dumps(c, ensure_ascii=False))
            kept += 1
            if a.limit and kept >= a.limit:
                break
        n += 1
        # A page that adds nothing new has not advanced, whatever it says.
        if not fresh or d.get("last") or (a.limit and kept >= a.limit):
            break
    if kept == 0:
        note(zero_note("bne.cl", what=a.keyword, extra=(
            f"{read} advertisement(s) were read of the {total} the API states.")))
        return
    note(f"{kept} emitted after reading {read} over {n} page(s) of {size}; the API states "
         f"{total} — " + ("all read." if total is not None and read >= total else
                          "raise --pages to read further."))


def resolve(a):
    if a.url:
        m = OFERTAS_RE.search(a.url)
        if m:
            return int(m.group(1))
        m = OLD_RE.search(a.url)
        if m:
            a.id = m.group(1)
    if a.id and CODE_RE.match(a.id):
        status, d = call(BY_CODE.format(a.id))
        if status in (404, 410) or not isinstance(d, dict) or d.get("idOferta") is None:
            die(f"advert {a.id}: the API resolves no live offer for this code "
                f"(HTTP {status}) — it was filled or pulled. Record it as discarded.",
                EXIT_GONE)
        return d["idOferta"]
    if a.id and a.id.isdigit():
        return int(a.id)
    die("give --id (the `YYYY-NNNNNN` code or the numeric idOferta) or a --url "
        "of the form /ofertas/<id>.")


def cmd_ad(a):
    ident = resolve(a)
    status, d = call(DETAIL.format(ident))
    if status in (404, 410):
        die(f"advert {ident}: HTTP {status} — it was filled or pulled.", EXIT_GONE)
    if status != 200 or not isinstance(d, dict) or not d.get("codigoOferta"):
        die(f"advert {ident}: HTTP {status}, no advert in the answer.")
    code = d["codigoOferta"]
    desc = html_mod.unescape(re.sub(r"<[^>]+>", " ", d.get("descripcion") or "")).strip()
    rec = {
        "id": code,
        "ledger_id": f"bne.cl:{code}",
        "id_oferta": d.get("idOferta"),
        "url": PAGE_URL.format(d.get("idOferta")),
        "title": (d.get("puesto") or "").strip() or None,
        # Shown only when the advert says so.
        "company": (d.get("nombreEmpresa") or None) if d.get("mostrarEmpresa") else None,
        "employer_shown": bool(d.get("mostrarEmpresa")),
        "location_text": " · ".join(x for x in (d.get("comunaNombre"), d.get("regionNombre"))
                                    if x) or None,
        "contract": d.get("tipoContratoNombre"),
        "schedule": d.get("tipoJornadaNombre"),
        "posted": d.get("fecPublicacionInicio"),
        "valid_through": d.get("fecPublicacionFin"),
        "state": d.get("estadoOferta"),
        "salary_min": d.get("salarioMinimo") if d.get("mostrarSueldo") else None,
        "salary_max": d.get("salarioMaximo") if d.get("mostrarSueldo") else None,
        "salary_currency": "CLP" if d.get("mostrarSueldo") and (
            d.get("salarioMinimo") or d.get("salarioMaximo")) else None,
        "description_chars": len(desc),
    }
    if a.with_text:
        rec["description"] = desc
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="the board, through its own API, in the order the API serves")
    s.add_argument("--keyword", help="matched locally on title, employer and place")
    s.add_argument("--pages", type=int, default=3)
    s.add_argument("--size", type=int, default=MAX_SIZE)
    s.add_argument("--limit", type=int)
    s.set_defaults(func=cmd_search)

    c = sub.add_parser("count", help="the total the API states — one request")
    c.set_defaults(func=cmd_count)

    d = sub.add_parser("ad", help="one advertisement, from the API's public detail")
    d.add_argument("--id", help="the `YYYY-NNNNNN` code, or the numeric idOferta")
    d.add_argument("--url")
    d.add_argument("--with-text", action="store_true", dest="with_text")
    d.set_defaults(func=cmd_ad)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
