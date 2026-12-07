#!/usr/bin/env python3
"""ECyL — Servicio Público de Empleo de Castilla y León (`empleo.jcyl.es`, Spain): the newest offers only.

  ecyl.py jobs

THE FIRST PAGE, AND WHY NOT THE OTHERS

The offers search, `/web/jcyl/Empleo/es/PlantillaBuscadorContenidos/1284872979757/
OfertasEmpleo/1284730393895/_`, answers the ten newest offers and states the
extent: «Resultados del 1 al 10 de un total de 868» (2026-12-07). **Every
further page goes through the site's results engine**,
`/web/jcyl?…pagename=Comun17%2FBuscadores%2FSEResultadosBuscador17…&posicion=10`,
and the host's `robots.txt` writes `Disallow: */SEResultadosBuscador17` for `*`
and for its own crawler. Our rules reader answers `True` on that address only
because the query spells the slash `%2F`: a Disallow with a hole in it, whose
intent is plain — the results engine is closed. **That intent is honoured.**
The adapter reads page 1 and nothing else, and it never rebuilds the list from
filtered first pages (decision of the pilot, 2026-12-07, #1016).

There is no `Sitemap:` line, no RSS and no export on the search pages; the
detail pages (`Plantilla100Detalle/…/OfertasEmpleo/…`) are allowed and are each
record's `url`.

The Sistema Nacional de Empleo lists 709 Castilla y León offers in national
diffusion the same evening (`sne.py`, #1650); this board states 868 of its own.
A user who switches on the rest goes through `override_robots`, the owner's to
grant, never ours.

EACH RESULT

`<dt><a href=detail>TITLE</a></dt><dd>… <li class="ecyl">SOURCE.</li>
<li>PROVINCE.</li><li>7 de diciembre de 2026</li></dd>`.

No `Crawl-delay` is declared; one page is one request, and 2 s are ours anyway.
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

HOST = "empleo.jcyl.es"
SEARCH = (f"https://{HOST}/web/jcyl/Empleo/es/PlantillaBuscadorContenidos/1284872979757/"
          "OfertasEmpleo/1284730393895/_")
CLOSED_ENGINE = "SEResultadosBuscador17"
TOTAL = re.compile(r"Resultados del (\d+) al (\d+) de un total de (\d+)")
ITEM = re.compile(r'(?s)<dt>\s*<a href="([^"]+/OfertasEmpleo/[^"]+)"[^>]*>(.*?)</a>\s*</dt>\s*<dd>(.*?)</dd>')
LI = re.compile(r"(?s)<li[^>]*>(.*?)</li>")
CONTENT_ID = re.compile(r"/OfertasEmpleo/(\d+)/")
MONTHS = {m: i for i, m in enumerate(("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
                                      "agosto", "septiembre", "octubre", "noviembre", "diciembre"), 1)}
LONG_DATE = re.compile(r"^(\d{1,2}) de ([a-z]+) de (\d{4})$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1016: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07:
# title, url, ledger_id filled on every offer emitted. **SCOPE: the 10 newest of the N the
# board states; the pagination is refused by robots.txt** (`*/SEResultadosBuscador17`).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ecyl] {msg}", file=sys.stderr)


def gate(url):
    if CLOSED_ENGINE in urllib.parse.unquote(url):
        die(f"{url}: the results engine `{CLOSED_ENGINE}` is refused by the host's robots.txt "
            f"(`Disallow: */{CLOSED_ENGINE}`); a `%2F` in the query does not open it.", EXIT_REFUSED)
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
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def iso(day):
    m = LONG_DATE.match((day or "").strip().lower())
    if not m or m.group(2) not in MONTHS:
        return None
    return f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"


def records(page, stated):
    out = []
    for href, title, dd in ITEM.findall(page):
        url = urllib.parse.urljoin(SEARCH, html_mod.unescape(href))
        cid = CONTENT_ID.search(url)
        lis = [text(x).rstrip(".") for x in LI.findall(dd)]
        out.append({
            "source": "ecyl", "country": "ES",
            "ledger_id": f"ecyl:{cid.group(1) if cid else url}", "id": cid.group(1) if cid else None,
            "url": url, "title": text(title) or None,
            "published_by": lis[0] if len(lis) > 0 else None,
            "province": lis[1] if len(lis) > 1 else None,
            "posted": iso(lis[2]) if len(lis) > 2 else None,
            "listing_scope": f"newest page only, of {stated} stated; pagination refused by robots.txt",
        })
    return out


def cmd_jobs(a):
    code, page = fetch(SEARCH)
    if code != 200:
        die(f"{SEARCH}: HTTP {code}.")
    t = TOTAL.search(text(page))
    if not t:
        die(f"{SEARCH}: no «de un total de N» — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
    lo, hi, stated = int(t.group(1)), int(t.group(2)), int(t.group(3))
    recs = records(page, stated)
    for r in recs:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(recs)} offer(s) read — the newest page, {lo}–{hi} of {stated} the board states. "
         f"**The other {max(0, stated - len(recs))} are not read: every further page goes through "
         f"`{CLOSED_ENGINE}`, which the host's robots.txt refuses.**")
    if not recs:
        die("the page states results and none was read — a misreading.", EXIT_PARTIAL)
    if len(recs) != hi - lo + 1:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Castilla y León's public-employment offers from ECyL — the newest page only; "
                    "the rest is behind a results engine the host's robots.txt refuses.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the newest page of offers, against the total the board states")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
