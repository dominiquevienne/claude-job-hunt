#!/usr/bin/env python3
"""Spain, Colegios.es «empleo de profesores» (`colegios.es/empleoprofesores/`) — teaching jobs in private and concertado
schools, page by page, against the count the list states (#2178).

  colegios_es.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses extraction in writing (terms, below). Nothing is sent, not even for the rules,
until the user writes `boards.colegios-es.terms_acknowledged: true` in their own config (owner, Q46/Q48).

THE ROUTE: `/empleoprofesores/`, then `/empleoprofesores/?pagina=N` — the list's own pager. 20 cards a page; the list
states its count and its pages («Total de ofertas: 80», «Página 1 de 4» on 2026-12-23). A run stops at the first of:
the last page the list names, no link to the next page, a page with no card not already read, or `--pages`; and it
says which, with what it read against the count stated.

THE RECORD (the card only — no advert page is opened): id (the slug), address, title, the day posted (`dd/mm/yyyy` →
ISO), province and region as printed, the card's categories, its terms (jornada, temporal, experiencia) as printed,
country ES. **No school**: the card prints none and adverts often mark it «confidential» — said, never guessed.
**A notice whose badge is not «Oferta abierta» is counted apart and not emitted** (the issue's «Done when»), and so is a
card whose data come from elsewhere than Colegios.es: both are named in the run's last line.

NEVER: the teachers' own pages (`empleo-docentes`, `directorio-docentes`), an advert page, a category or a search.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body_readable  # the page declares UTF-8 and serves a few Latin-1 bytes in a script
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "place"), "sweep": ("list",)}

HOST = "colegios.es"
LIST = f"https://{HOST}/empleoprofesores/"
AGENTS = ("claude-user",)
OPEN = "Oferta abierta"
OWN = "Colegios.es"

REFUSED = {"board": "colegios-es", "host": "colegios.es", "by": "terms", "clause": "Propiedad intelectual e industrial",
           "says": "Queda expresamente prohibida cualquier forma de reproducción, extracción, reutilización, "
                   "distribución, comunicación pública o apropiación, total o parcial, del contenido de este sitio web, "
                   "ya sea mediante medios manuales o automatizados (incluyendo, sin carácter limitativo, spiders, "
                   "técnicas de scraping, herramientas de indexación o extracción de datos)",
           "means": "any reproduction, extraction, reuse, distribution, public communication or appropriation, whole or "
                    "partial, of the site's content is expressly forbidden, by manual or automated means (spiders, "
                    "scraping, indexing or data-extraction tools included).",
           "note": "the job-offer information is named the exclusive property of Sitialia SitiosWeb S.L., and an "
                   "infringement «podrá dar lugar al ejercicio de acciones legales, tanto civiles como penales»; no sum "
                   "is stated",
           "at": "https://colegios.es/empleoprofesores/legal/", "read": "2026-12-23"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[colegios-es] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?pagina={n}"


def is_list(url):
    m = re.fullmatch(re.escape(LIST) + r"(?:\?pagina=([1-9]\d{0,3}))?", url or "")
    return m is not None and (m.group(1) is None or int(m.group(1)) >= 2)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the job list — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body_readable(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def stated(body):
    m = re.search(r"<p>Total de ofertas:\s*(\d{1,6})</p>", body or "")
    return int(m.group(1)) if m else None


def pages_named(body):
    m = re.search(r'class="pagina-actual">P(?:á|&aacute;)gina (\d{1,4}) de (\d{1,4})</p>', body or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def has_next(body, n):
    return f'href="{page_url(n + 1)}"' in (body or "")


def day_of(s):
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", s or "")
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


ARTICLE = re.compile(r'<article class="oferta-item">(.*?)</article>', re.S)
HEAD = re.compile(r'<h3[^>]*>\s*<a href="https://colegios\.es/empleoprofesores/([a-z0-9][a-z0-9-]{0,300})/"[^>]*>(.*?)</a>\s*</h3>'
                  r'\s*([0-9/]{6,12}) - Provincia: ([^<]{1,200})<br>', re.S)


def cards(body):
    """`[(id, record, why)]` in page order: `why` is None for a record, or what keeps the card out — "broken", "closed: <badge>",
    "elsewhere: <origin>"."""
    out = []
    for blk in ARTICLE.findall(body or ""):
        m = HEAD.search(blk)
        if not m:
            out.append((None, None, "broken"))
            continue
        slug, title, posted = m.group(1), text(m.group(2)), day_of(m.group(3).strip())
        place = text(m.group(4))
        if not (title and posted and place):
            out.append((slug, None, "broken"))
            continue
        badge = text((re.search(r"<span style=\"[^\"]*\">(.*?)</span>", blk, re.S) or [0, ""])[1])
        origin = text((re.search(r"Origen de los datos:\s*(.*?)</em>", blk, re.S) or [0, ""])[1])
        if badge != OPEN:
            out.append((slug, None, f"closed: {badge or 'no badge'}"))
            continue
        if origin != OWN:
            out.append((slug, None, f"elsewhere: {origin or 'no origin'}"))
            continue
        cats = re.search(r'<div class="categorias-listado"[^>]*>(.*?)</div>', blk, re.S)
        province, _, region = place.partition(" / ")
        tail = re.sub(r".*</div>", "", blk, flags=re.S)
        out.append((slug, {
            "source": "colegios-es", "ledger_id": f"colegios-es:{slug}", "id": slug, "url": f"{LIST}{slug}/",
            "title": title, "employer": None, "posted": posted, "place": place, "province": province or None,
            "region": region or None,
            "categories": [text(c) for c in re.findall(r"<a [^>]*>(.*?)</a>", cats.group(1), re.S)] if cats else [],
            "terms": [t for t in (text(x) for x in re.split(r"<br\s*/?>", tail)) if t], "country": "ES",
        }, None))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, apart, said, why, n = [], set(), {}, None, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        said = stated(body) if said is None else said
        got = cards(body)
        if not got and n == 1:
            die(f"{url}: HTTP 200, no card — the page changed." + ("" if said is not None else " No «Total de ofertas» either."))
        new = 0
        for ident, r, kept_out in got:
            if ident is not None and ident in seen:
                continue
            new += 1
            if ident is not None:
                seen.add(ident)
            if r is None:
                key = kept_out.split(":")[0]
                apart[key] = apart.get(key, 0) + 1
            else:
                out.append(r)
        named = pages_named(body)
        if not new:
            why = "a page with no card not already read"
            break
        if named and named[0] >= named[1]:
            why = f"the last page the list names ({named[1]})"
            break
        if not has_next(body, n):
            why = "the end of the pager"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    kept = ", ".join(f"{v} {k}" for k, v in sorted(apart.items()) if k != "broken")
    note(f"{len(out)} open offer(s) read on {n} page(s) against {said if said is not None else 'no'} stated"
         + (f"; counted apart and not emitted: {kept}" if kept else "") + f"; stopped at {why}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if apart.get("broken"):
        note(f"{apart['broken']} card(s) did not read (no address, title, day or province).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Spain, Colegios.es: teaching jobs (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, to the stated count")
    s_.add_argument("--pages", type=int, default=10, help="stop after this many pages (default 10)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
