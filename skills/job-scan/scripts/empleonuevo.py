#!/usr/bin/env python3
"""EmpleoNuevo (Mexico) — the newest public vacancies on `m.empleonuevo.com/empleos` (#2924).

  empleonuevo.py jobs [--limit N]

THE PAGE

`/empleos` is a Nuxt application rendered on the server. Its state ships in the page as
`window.__NUXT__=(function(a,b,…){return {…}}(null,0,false,"Tijuana",…));` — an object literal
whose repeated values are passed as the function's arguments. `searchPublications.publications`
holds the newest vacancies, 20 of them (`skipAmount: 20`): `publication_id`, `publication_date`,
`city_job`, `state_job`, `hide_vacancies_from_bots`, `vacancy.{id, title, is_confidential,
contract, working_day}` and `company.fiscal_name`. Each one is linked on the page as
`/empleo/<state>/<city>/<slug>/<publication_id>`. The page's heading states the total
(«<b>2275</b> empleos disponibles»). No login, key or token.

A DECLARED SAMPLE: the page links no second page — more vacancies load as the reader scrolls,
from the site's API, which this adapter does not call. A run emits the 20 newest and says so
against the total the page states.

**`hide_vacancies_from_bots`** is the site's own flag on each publication. A publication that sets
it is never emitted, and the summary counts it (0 of 20 on 2026-12-26). `is_confidential`
withholds the company: `employer` is null on such a vacancy.

Measured 2026-12-26 on the one page fetched while building this adapter: 2275 stated, 20
publications, all 20 linked on the page, none flagged for bots, none confidential, 20 in Baja
California. **No adapter run was made against the host.** The requirements and descriptions
carry addresses and e-mail addresses to send a CV to; they are never carried. An e-mail address
or a telephone number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a publication with no title or no link on the page, or one whose values could
not be resolved. A page with no `__NUXT__` state or no publication is a misreading, never an
empty board.

The rules (2026-12-26): `m.empleonuevo.com/robots.txt` refuses only `/confidenciales/*` to `*`;
`/empleos` is permitted with `certain: True`. No `Crawl-delay`. Terms: `no-clause` (see the card).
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "m.empleonuevo.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/empleos"
SOURCE_NAME = "EmpleoNuevo"

HEAD = re.compile(r"window\.__NUXT__=\(function\(([^)]*)\)\{return ")
TAIL = re.compile(r"\}\((.*)\)\);\s*</script>", re.S)
TOTAL = re.compile(r'h1Content:"\\u003Cb\\u003E(\d+)\\u003C\\u002Fb\\u003E empleos')
# A value in the literal: a JSON-compatible string, a number, or the name of an argument.
VALUE = r'("(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|[A-Za-z_$][\w$]*)'
TOKEN = re.compile(r'\s*("(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|null|true|false|void 0)\s*(?:,|$)')

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every vacancy
# emitted. **SCOPE: the newest 20 the page renders, not the board.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

UNRESOLVED = object()


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[empleonuevo] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "es-MX,es;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def arguments(html):
    """{parameter name: value} from the `__NUXT__` call, or None when it is not there."""
    h = HEAD.search(html or "")
    t = TAIL.search(html or "", h.end()) if h else None
    if not h or not t:
        return None
    names = [n.strip() for n in h.group(1).split(",") if n.strip()]
    raw, values, pos = t.group(1), [], 0
    while pos < len(raw):
        m = TOKEN.match(raw, pos)
        if not m:
            return None
        tok = m.group(1)
        values.append(None if tok in ("null", "void 0") else True if tok == "true"
                      else False if tok == "false" else json.loads(tok))
        pos = m.end()
    return dict(zip(names, values)) if len(values) == len(names) else None


def resolve(tok, args):
    if tok is None:
        return None
    if tok.startswith('"') or re.fullmatch(r"-?\d+(?:\.\d+)?", tok):
        return json.loads(tok)
    if tok in ("null", "void"):
        return None
    if tok in ("true", "false"):
        return tok == "true"
    return args.get(tok, UNRESOLVED)


def field(block, name, args):
    m = re.search(r"(?<![\w$])" + re.escape(name) + r":" + VALUE, block)
    return resolve(m.group(1), args) if m else None


def publications(html, args):
    i = (html or "").find("searchPublications:{")
    if i < 0:
        return []
    j = html.find("publications:[", i)
    if j < 0:
        return []
    k = closing(html, j + len("publications:"))
    seg = html[j:k] if k else ""
    return ["{publication_id:" + b for b in seg.split("{publication_id:")[1:]]


def closing(s, start):
    """The index of the bracket that closes the one at `start`, strings skipped; None if unclosed."""
    depth, i, n = 0, start, len(s)
    while i < n:
        c = s[i]
        if c == '"':
            i += 1
            while i < n and s[i] != '"':
                i += 2 if s[i] == "\\" else 1
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return None


def links(html):
    """{publication_id: link} for every vacancy the page links."""
    out = {}
    for link, pid in re.findall(r'href="(/empleo/[^"]+/([0-9a-f]{8}-[0-9a-f-]{27,}))"', html or ""):
        out.setdefault(pid, link)
    return out


def truthy(v):
    return v not in (None, False, 0, "0", "", UNRESOLVED)


def record(block, args, linked):
    """One publication → (record, why-not): why-not is 'bots', 'unread' or None."""
    pid = field(block, "publication_id", args)
    vac = block[block.find("vacancy:{"):] if "vacancy:{" in block else ""
    comp = block[block.find("company:{"):] if "company:{" in block else ""
    title = field(vac, "title", args)
    bots = field(block, "hide_vacancies_from_bots", args)
    if bots is UNRESOLVED:
        return None, "unread"
    if truthy(bots):
        return None, "bots"
    vals = [pid, title, field(block, "publication_date", args), field(block, "city_job", args),
            field(block, "state_job", args), field(vac, "is_confidential", args),
            field(vac, "contract", args), field(comp, "fiscal_name", args)]
    if any(v is UNRESOLVED for v in vals):
        return None, "unread"
    pid, title, date, city, state, confidential, contract, company = vals
    if not isinstance(title, str) or not title.strip() or not isinstance(pid, str) or pid not in linked:
        return None, "unread"
    day = date[:10] if isinstance(date, str) and re.match(r"\d{4}-\d{2}-\d{2}", date) else None
    place = ", ".join(x for x in (city, state) if isinstance(x, str) and x.strip()) or None
    named = not truthy(confidential) and isinstance(company, str) and bool(company.strip())
    return declare({
        "source": "empleonuevo",
        "country": "MX",
        "ledger_id": f"empleonuevo:{pid}", "id": pid,
        "url": BASE + linked[pid],
        "title": scrub(htmlmod.unescape(title).strip()),
        "employer": company.strip() if named else None,
        "employer_named": named,
        "location": place,
        "contract": contract if isinstance(contract, str) else None,
        "posted": day,
        "published_by": SOURCE_NAME,
    }), None


def cmd_jobs(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    args = arguments(body)
    pubs = publications(body, args or {})
    if args is None or not pubs:
        die(f"{LIST}: no `__NUXT__` publication in {len(body or '')} characters — a misreading, not "
            f"an empty board.", EXIT_PARTIAL)
    m = TOTAL.search(body)
    total = int(m.group(1)) if m else None
    linked = links(body)
    emitted, bots, unread, seen = 0, 0, 0, set()
    for b in pubs:
        r, why = record(b, args, linked)
        if why == "bots":
            bots += 1
            continue
        if r is None:
            unread += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} vacancy(ies) emitted of the {len(pubs)} newest the page renders — a declared "
         f"sample — against {total if total is not None else 'no'} stated; {bots} flagged "
         f"`hide_vacancies_from_bots` and not emitted.")
    if unread:
        note(f"PARTIAL: {unread} publication(s) with no title, no link on the page, or a value not "
             f"resolved.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="EmpleoNuevo (Mexico): the newest public vacancies.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the newest vacancies the list page renders")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
