#!/usr/bin/env python3
"""Empregos.com.br (`www.empregos.com.br`, Brazil): a national board. Emits a search's adverts
that the board itself flags as open, `active: true`. **No advert carries a closing date**, so
openness is the board's flag, declared as such.

  empregos.py jobs --q "ajudante geral" [--pages N] [--limit N]

THE LIST

A search is the board's own address `/vagas/<term>`, page N `/vagas/<term>/N`. The board links
to it itself (`/vagas/ajudante-geral`, `/vagas/auxiliar-administrativo`…), and the next page is
its own `<link rel="next">`. The page is a Nuxt page rendered server-side:
- its `<title>` states the total («52.620 vagas de emprego para Ajudante Geral em todo o
  Brasil»), the witness;
- its `__NUXT_DATA__` payload holds the adverts, 20 a page (2026-12-08).

A run reads `--pages` list pages (default 1, declared in the run line).

WHAT IS OPEN (#1835)

Each advert object has `active`, `status`, `createdAt` and `lastUpdatedAt`, and **no expiry**.
The advert page's JSON-LD `JobPosting` has `datePosted` and **no `validThrough`**. So an advert
is emitted only when the board flags it `active: true`, and the record says so:
`"open_by": "board-active-flag"`, with no `closes`. **It is never presented as a deadline**
(pilot, 2026-12-08). An object without `active: true` is counted, not emitted.

THE ADDRESS

The advert's own page is `/vaga/<id>/<slug>`. The list links to it itself, and so do its share
buttons. It is read from the list's links and never built. An advert whose link the list does not
carry is counted as unreadable. `/formulario-curriculo?vg=<id>` is the application form, not
the advert.

The rules (2026-12-08): `*` refuses `/bin/`, `/m/`, `/curriculos/`, `/cursos/`, `/pagamento/`…
None is asked. No `Crawl-delay`: 2 s are ours. The sitemap the rules declare answers 404.

EACH ADVERT

From the payload: the id (`referenceId`), the title, the employer (`company.name`), the city and
state, the salary as the board formats it, and `createdAt` (`posted`).

**The description is the employer's text: not copied.** On 2026-12-08, 2 descriptions out of 20
carried a phone-like number. A number in the title or the employer's name is withheld.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.empregos.com.br"
BASE = f"https://{HOST}"
DEFAULT_PAGES = 1
PAYLOAD = re.compile(r'(?s)<script[^>]*id="__NUXT_DATA__"[^>]*>(.*?)</script>')
ADDRESS = re.compile(r'"(/vaga/(\d+)/[a-z0-9-]+)"')
NEXT = re.compile(r'<link rel="next" href="(?:https://www\.empregos\.com\.br)?(/vagas/[a-z0-9-]+/(\d+))"')
STATED = re.compile(r"<title>\s*([\d.]+)\s+vagas? de emprego")
OPEN_BY = "board-active-flag"

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
WITHHELD_MARKERS = (("telephone", "[telephone withheld]"),)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every advert
# emitted. **SCOPE: the adverts of --pages list pages of ONE search that the board flags
# `active: true` — open according to the board, no deadline exists.** Zero is a run that held.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[empregos] {msg}", file=sys.stderr)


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
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", s or "")


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def slug(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def search_url(q, page=1):
    if not slug(q):
        die("--q has no letter or digit once accents are removed.")
    return f"{BASE}/vagas/{slug(q)}" + (f"/{page}" if page > 1 else "")


def payload(page):
    """The Nuxt payload resolved into plain values, or None."""
    m = PAYLOAD.search(page or "")
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
    except ValueError:
        return None
    if not isinstance(d, list):
        return None
    wrappers = {"Reactive", "ShallowReactive", "Ref", "ShallowRef", "EmptyRef", "EmptyShallowRef"}

    def res(i, depth=0):
        if depth > 40 or not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(d):
            return None
        x = d[i]
        if isinstance(x, dict):
            return {k: res(v, depth + 1) for k, v in x.items()}
        if isinstance(x, list):
            if len(x) == 2 and x[0] in wrappers:
                return res(x[1], depth + 1)
            if x and isinstance(x[0], str):          # Date, Set, Map…: not an advert's shape
                return None
            return [res(v, depth + 1) for v in x]
        return x
    return d, res


def adverts(page):
    """[(id, object)] for every object of the payload shaped like an advert, in order."""
    p = payload(page)
    if p is None:
        return None
    d, res = p
    out, seen = [], set()
    for i, x in enumerate(d):
        if isinstance(x, dict) and {"referenceId", "title", "active", "createdAt"} <= set(x):
            o = res(i)
            rid = str(o.get("referenceId") or "")
            if rid and rid not in seen:
                seen.add(rid)
                out.append((rid, o))
    return out


def record(rid, o, address):
    loc = (o.get("location") or [None])[0] if isinstance(o.get("location"), list) else None
    loc = loc if isinstance(loc, dict) else {}
    where = " / ".join(x for x in (loc.get("city"), loc.get("stateAbbreviation") or loc.get("state")) if x)
    comp = o.get("company") if isinstance(o.get("company"), dict) else {}
    sal = o.get("salary") if isinstance(o.get("salary"), dict) else {}
    return declare({
        "source": "empregos", "country": "BR",
        "ledger_id": f"empregos:{rid}", "id": rid, "url": BASE + address,
        "title": scrub(text(o.get("title"))),
        "employer": scrub(text(comp.get("name"))) or None,
        "location": where or None,
        "salary": text(sal.get("format")) or None,
        "posted": str(o.get("createdAt") or "")[:10] or None,
        "open_by": OPEN_BY,
    })


def cmd_jobs(a, get=fetch):
    rep = {"stated": None, "pages": 0, "read": 0, "inactive": 0, "unreadable": 0, "stopped": None}
    seen, emitted, n, url = set(), 0, 1, search_url(a.q)
    while n <= a.pages:
        code, page = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}" + (" (the search has no page)" if code == 404 else ""))
            rep["stopped"] = f"list page {n}: HTTP {code}"
            break
        if n == 1:
            m = STATED.search(page)
            rep["stated"] = int(m.group(1).replace(".", "")) if m else None
        got = adverts(page)
        if got is None:
            die(f"{url}: no `__NUXT_DATA__` payload — the page changed; a misreading, not an empty search.",
                EXIT_PARTIAL)
        if not got:
            if n == 1 and rep["stated"]:
                die(f"{url}: «{rep['stated']} vagas» and no advert in the payload — the page changed.",
                    EXIT_PARTIAL)
            break
        rep["pages"] += 1
        links = {i: p for p, i in ADDRESS.findall(page)}
        for rid, o in got:
            if rid in seen:
                continue
            seen.add(rid)
            rep["read"] += 1
            if o.get("active") is not True:
                rep["inactive"] += 1
                continue
            if rid not in links or not text(o.get("title")):
                rep["unreadable"] += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(record(rid, o, links[rid]), ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            rep["stopped"] = f"--limit {a.limit}"
            break
        nx = NEXT.search(page)
        if not nx:
            break
        n, url = int(nx.group(2)), BASE + nx.group(1)
    # `checked_run.py` takes a zero for the board's state only with the number of adverts read beside it
    read = rep["read"] - rep["unreadable"]
    head = f"0 open today among the {read} read" if not emitted else f"{emitted} advert(s) emitted"
    note(f"{head}, open by the board's `active` flag (no deadline exists). Search {search_url(a.q)} "
         f"states {rep['stated']} vagas; {rep['pages']} page(s) read (--pages {a.pages}), {rep['read']} "
         f"advert(s): {rep['inactive']} not flagged active (not emitted), {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['stopped']}" if rep["stopped"] else "") + ".")
    if rep["unreadable"] or (rep["stopped"] or "").startswith("list page"):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Empregos.com.br (Brazil): a search's adverts the board flags active.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts of one search the board flags active")
    j.add_argument("--q", required=True, help="the search term, as the board's /vagas/<term>")
    j.add_argument("--pages", type=int, default=DEFAULT_PAGES, help="list pages to read (20 adverts each)")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
