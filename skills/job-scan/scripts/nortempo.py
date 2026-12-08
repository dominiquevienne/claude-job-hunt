#!/usr/bin/env python3
"""Nortempo (`empleo.nortempo.com`, Spain) — the staffing network's public offers, through the
search its own page runs.

  nortempo.py jobs [--limit N]

THE ROUTE IS THE PAGE'S OWN

`/search_offers/0/` is a React shell. Its bundle (`/static/js/main.<hash>.chunk.js`) calls
`GET <BASE_URL_CANDIDATOS>/api/oferta/buscar?palabrasClave=&provincia=0&idioma=88`:
`BASE_URL_CANDIDATOS` comes from `/env-config.js` (`https://empleo.nortempo.com/candidatos`),
`provincia=0` is the page's «all provinces», and `idioma` is the bundle's own mapping of the
language (`es` → 88). One answer is the whole list: 569 offers, 569 distinct `idOferta`, on
2026-12-08 12:52:42Z. The rules (`User-agent: *`, an empty `Disallow:`) close nothing.

THE KEY, AND HOW IT IS HANDLED

The call carries an `Ocp-Apim-Subscription-Key` header — an Azure API Management key that the
bundle embeds as a literal and sends with every anonymous search (its header set for the search
has no `Authorization`). **Owner's decision of 2026-12-08 (Q17, «&nbsp;construit aussi pour la
17&nbsp;», #1025)**: the adapter sends it the way the page sends it, under three limits:

- the key is **read again from the public bundle on every run**, after checking that the shell
  served the bundle to an anonymous visitor (no cookie, no login);
- it is **never written** into the repository, a cache or a log, and **never printed** — no
  message of this module carries a header;
- if the bundle stops carrying it, or the search starts asking for a login, the run stops
  (exit 6) and nothing is guessed.

WHAT IS CARRIED

`titulo`, the occupation (`puesto.nombre`), the sector (`sector.nombre`), the date
(`fechaPublicacion`), the city when the offer names one (`ciudad`, empty on many), and the
plain-text description through the e-mail and telephone scrub (3 of 569 carried an e-mail on
2026-12-08), any marker declared. `url` is the page's own route `/offer/<idOferta>`. The
province and locality are numeric ids whose names come from no anonymous endpoint the bundle
calls; they are not guessed. **The page states no total**: the count is what one answer served.

No `Crawl-delay` is declared; four requests a run, 2 s apart, are ours.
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

HOST = "empleo.nortempo.com"
SHELL = f"https://{HOST}/search_offers/0/"
ENV = f"https://{HOST}/env-config.js"
OFFER = f"https://{HOST}/offer/{{}}"
ALL_PROVINCES = "0"
BUNDLE = re.compile(r'src="(/static/js/main\.[0-9a-f]+\.chunk\.js)"')
CANDIDATOS = re.compile(r'BASE_URL_CANDIDATOS\s*:\s*["\'](https://[^"\']+)["\']')
KEY_VAR = re.compile(r'"Ocp-Apim-Subscription-Key"\s*:\s*([A-Za-z_$][\w$]*)\s*,\s*"Content-Type"'
                     r'\s*:\s*"application/json"\s*\}')
LANG_ES = re.compile(r'case\s*"es"\s*:\s*return\s*(\d+)\s*;\s*case\s*"en"')
SEARCH_CALL = "/api/oferta/buscar?palabrasClave="

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 9               # Spanish numbers: nine digits

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1025 (Nortempo, owner's Q17): what a `jobs` run must produce to count as working — measured
# LIVE on 2026-12-08: title, url, ledger_id filled on every offer emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nortempo] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url, headers=None):
    """(code, body). **No message of this function names a header**: the key travels in
    `headers` and must never reach a log."""
    gate(url)
    _PACE.wait()
    h = {"User-Agent": UA, "Accept-Language": "es-ES,es;q=0.9"}
    h.update(headers or {})
    req = urllib.request.Request(wire_url(url), headers=h)
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{urllib.parse.urlsplit(url).path}: {type(e).__name__}")


def key_from(bundle):
    """The literal the bundle binds to the header of its anonymous search, or None."""
    m = KEY_VAR.search(bundle)
    if not m:
        return None
    # The LAST assignment of that name before the header set, whatever it is: a minified bundle
    # reuses names, and an earlier literal bound to the same letter is another value. Only when
    # that last assignment IS the 32-hex literal is it the key.
    sets = list(re.finditer(r'(?<![\w$.=!<>])' + re.escape(m.group(1)) + r'\s*=(?!=)\s*([^,;]+)',
                            bundle[:m.start()]))
    last = sets[-1].group(1).strip() if sets else ""
    lit = re.fullmatch(r'"([0-9a-f]{32})"', last)
    return lit.group(1) if lit else None


def language_id(bundle):
    m = LANG_ES.search(bundle)
    return m.group(1) if m else None


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s or ""))


def name(v, key="nombre"):
    return (v.get(key) or None) if isinstance(v, dict) else None


def record(x):
    oid = x.get("idOferta")
    if oid in (None, "") or not (x.get("titulo") or "").strip():
        return None
    rec = {
        "source": "nortempo", "country": "ES",
        "ledger_id": f"nortempo:{oid}", "id": str(oid), "url": OFFER.format(oid),
        "title": x["titulo"].strip(),
        "occupation": name(x.get("puesto")),
        "sector": name(x.get("sector")),
        "posted": str(x.get("fechaPublicacion") or "")[:10] or None,
        "location": (x.get("ciudad") or "").strip() or None,
        "description": scrub(re.sub(r"\s+", " ", x.get("descripcion") or "").strip()) or None,
    }
    held = taken(rec)
    if held:
        rec["withheld_fields"] = held
        if withheld_a_contact(held):
            rec["contacts_withheld"] = True
    return rec


def route(get=fetch):
    """(search URL, headers) read from the page itself, or a stop (exit 6) naming what moved.
    The key never appears in what this returns to a message."""
    code, shell = get(SHELL)
    if code != 200:
        die(f"{SHELL}: HTTP {code}.")
    b = BUNDLE.search(shell)
    if not b:
        die(f"{SHELL}: no `main.<hash>.chunk.js` in the shell — the page changed.", EXIT_PARTIAL)
    code, env = get(ENV)
    base = CANDIDATOS.search(env or "") if code == 200 else None
    if not base or urllib.parse.urlsplit(base.group(1)).netloc != HOST:
        die(f"{ENV}: no `BASE_URL_CANDIDATOS` on {HOST} — the page changed; nothing is guessed.",
            EXIT_PARTIAL)
    code, bundle = get(f"https://{HOST}{b.group(1)}")
    if code != 200:
        die(f"{b.group(1)}: HTTP {code}.")
    if SEARCH_CALL not in bundle:
        die("the bundle no longer calls `/api/oferta/buscar` — the page changed.", EXIT_PARTIAL)
    key, lang = key_from(bundle), language_id(bundle)
    if not key or not lang:
        die("the bundle no longer carries the search's key or its language id for `es` — the "
            "page changed, or the search now needs a login; nothing is guessed.", EXIT_PARTIAL)
    url = (f"{base.group(1)}/api/oferta/buscar?palabrasClave=&provincia={ALL_PROVINCES}"
           f"&idioma={lang}")
    return url, {"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/json",
                 "Accept": "application/json"}


def cmd_jobs(a, get=fetch):
    url, headers = route(get)
    code, body = get(url, headers)
    if code in (401, 403):
        die(f"the search answered HTTP {code} with the page's own key — it now asks for more "
            f"than the page sends; nothing is guessed.", EXIT_REFUSED)
    if code != 200:
        die(f"the search answered HTTP {code}.")
    try:
        items = json.loads(body)
    except ValueError:
        die(f"the search answered {len(body)} characters that are not JSON — a misreading.",
            EXIT_PARTIAL)
    if not isinstance(items, list):
        die(f"the search answered a {type(items).__name__}, not the list the page reads.",
            EXIT_PARTIAL)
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
    note(f"{len(items)} offer(s) in one answer; {len(seen)} distinct, {emitted} emitted, {bad} "
         f"unreadable. **The page states no total**: this is what one answer served. The key "
         f"was read from the public bundle for this run and is not kept.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Nortempo's public offers (Spain), through the search its own page runs.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the page's own search returns")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
