#!/usr/bin/env python3
"""Tribuna de La Habana (`www.tribuna.cu`, Cuba): the Havana newspaper's «Empleo» offers, read on its own section page.
Issue #2755. OFF BY DEFAULT: its policy forbids automated access in writing (below); it runs only with
`terms_acknowledged: true`.

  tribuna_habana.py list [--limit N]

THE CLAUSE (`/politica-privacidad/`, «Política de privacidad», heading «Uso», linked from `/`, read 2026-12-22): the user
«Se compromete a no acceder, o intentar acceder, a ninguno de los servicios utilizando medios automatizados, incluidos
secuencias de comandos o rastreadores web». No sum, nothing on AI. `forbids-automation`: the owner's rule of
2026-12-10/11 (`shared/setup.md` §5j, #2273, #2350) — off by default, the clause said, the user's own
`terms_acknowledged: true` gives the reading back. `_refusal.stop()` is the first line of `gate()`. The section page this
adapter was written from was read once, on 2026-12-22 (Q56).

THE RULES (`robots.txt`, 200, 172 B, 2026-12-22): Yoast's block, `*` disallows nothing. No crawl delay; 2 s is ours.

THE LIST: `/tipo-de-oferta/empleo/` (linked from `/`) shows each offer as an `h5` title followed by a «Más información»
link to `/oferta/<slug>/`: 4 offers on 2026-12-22, from state employers (RadioCuba, the Centro de Información para la
Prensa, a driving school). No pager, no count, **no date on the list**: each record says so (`posted: null`), and the
run counts them as undated. The offer pages are not read.

THE RECORD: the slug (the ledger key), the offer page, the title.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent

HOST = "www.tribuna.cu"
BASE = f"https://{HOST}"
LIST = f"{BASE}/tipo-de-oferta/empleo/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
# The title stops at any h5 tag, and the link must follow before the next h5: the page has an h5 that never closes.
OFFER_RE = re.compile(r'(?s)<h5 class="elementor-heading-title[^"]*">((?:(?!</?h5).)*?)</h5>(?:(?!<h5).){0,1200}?'
                      r'href="(https://www\.tribuna\.cu/oferta/([a-z0-9%][a-z0-9%-]*)/)"')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
REFUSED = {"board": "tribuna-habana", "host": "www.tribuna.cu", "by": "terms",
           "clause": "privacy policy, «Uso»: automated means, scripts, web crawlers",
           "says": "Se compromete a no acceder, o intentar acceder, a ninguno de los servicios utilizando medios "
                   "automatizados, incluidos secuencias de comandos o rastreadores web",
           "means": "the user undertakes not to access, or try to access, any of the services by automated means, "
                    "scripts or web crawlers included",
           "at": "https://www.tribuna.cu/politica-privacidad/", "read": "2026-12-22"}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[tribuna-habana] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)     # the FIRST line: before the rules file is asked for
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url != LIST:
        die(f"{url}: only {LIST} is read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def offers(page):
    """Each offer once, in the page's order: (slug, url, title); an offer with no title is kept with None."""
    out, seen = [], set()
    for title, url, slug in OFFER_RE.findall(page):
        if slug not in seen:
            seen.add(slug)
            out.append((slug, url, text(title) or None))
    return out


def cmd_list(a):
    code, page = request(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL)
    found = offers(page)
    if not found:
        die(f"{LIST}: HTTP 200, no offer — the page changed shape, or the section is empty; INDETERMINATE, not a zero.",
            EXIT_PARTIAL)
    emitted, bad = 0, 0
    for slug, url, title in found:
        if title is None:
            bad += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps({"source": "tribuna-habana", "country": "CU", "ledger_id": f"tribuna-habana:{slug}", "id": slug,
                          "url": url, "title": title, "posted": None}, ensure_ascii=False))
        emitted += 1
    note(f"{len(found)} offer(s) on the section page: {emitted} emitted, all undated (the list carries no date), {bad} "
         "without a title; the section states no total and has no pager")
    if bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Tribuna de La Habana — the «Empleo» offers; off unless "
                                            "terms_acknowledged. Issue #2755.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every offer on the section page")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
