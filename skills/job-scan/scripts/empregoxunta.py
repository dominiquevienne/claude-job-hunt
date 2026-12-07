#!/usr/bin/env python3
"""Emprego Xunta (`emprego.xunta.gal`) — the Galician public employment service.

  empregoxunta.py jobs [--limit N]

ONE POST, THE PAGE'S OWN

The search page is a Drupal form (`buscador_emprego_form_id`). The board's own
«Ver todas» (`selector_provincia=1`) and «Data» order (`selector_orden=4` — the
VALUE; the label is refused) are posted to `?ajax_form=1` with the
`form_build_id` read on the page in the same pass. The answer is a list of
Drupal AJAX commands; the largest `insert` is the result table. Measured
2026-12-07: GET 200, POST 200 (739 269 B), **286 offers, 286 distinct
identifiers** (297 on 2026-10-05). `bin/fetch-body.py` only GETs, so the POST
is carried here, under the same disciplines: rules on the exact URL, our
declared identity, the code tested.

*Do not start from the root:* `https://…/` redirects to `http://…/gl`, which
redirects to `http://…/gl/`, which answers 400 — a healthy site that reads as a
broken one (#994). The form's own `https://` address answers 200 directly.

EACH OFFER IS TWO ROWS

`tr.tr-parent` carries the identifier, the trade, the locality and a date;
`tr.tr-son` with the same `data-id` carries a `<dl>`: «Identificador da
Oferta», «Detalles», «Cargo», «Medio de Contacto». The date is what the board
prints in its «Data» column; **no offer states it is open** and the board states
no total, so 286 is OUR count.

NO OFFER HAS A PUBLIC PAGE

The only per-offer link is «SOLICITAR», which opens the candidate login
(`/openampro/UI/Login?goto=…idOferta=…`) — 286 of 286. `url` is therefore the
search page with the identifier as a fragment, and `apply_url` the board's own
link, behind its login.

WHAT IS NEVER CARRIED

«Medio de Contacto» — an address or a number to reach a recruiter, filled on
283 of 286 — leaves the record; its KIND is declared in `withheld_fields`. The
helpline the Xunta prints under every offer (012) is not a recruiter's and is
not carried either. «Detalles» is carried with any e-mail address or telephone
number in it replaced by a marker (13 of 286 held an address, 2 a nine-digit
number, 2026-12-07), and the marker is declared.

The host declares no `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import http.cookiejar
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

HOST = "emprego.xunta.gal"
FORM = f"https://{HOST}/gl/demandantes/busca-emprego/busca-emprego-en-galicia"
POST = FORM + "?ajax_form=1&_wrapper_format=drupal_ajax"
FORM_ID = "buscador_emprego_form_id"
ALL_PROVINCES, BY_DATE = "1", "4"

PARENT = re.compile(r'(?s)<tr class="tr-parent" data-id="(\d+)"[^>]*>(.*?)</tr>')
SON = re.compile(r'(?s)<tr class="tr-son" data-id="(\d+)"[^>]*>(.*?)</tr>')
CELL = re.compile(r"(?s)<td[^>]*>(.*?)</td>")
PAIR = re.compile(r"(?s)<dt>\s*(.*?)\s*</dt>\s*<dd>(.*?)</dd>")
BUILD_ID = re.compile(r'name="form_build_id" value="([^"]+)"')
DAY = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 9

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #994: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[empregoxunta] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host declares no `Crawl-delay`; this spacing is ours, and declared as ours.
_PACE = Pace(HOST, own=2.0)
# Drupal keeps the form's cache per visitor: the POST goes with the GET's cookies.
_OPENER = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, data=None):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept-Language": "gl-ES,gl;q=0.9,es;q=0.8,en;q=0.7"}
    if data is not None:
        headers.update({"X-Requested-With": "XMLHttpRequest", "Accept": "application/json",
                        "Content-Type": "application/x-www-form-urlencoded"})
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(wire_url(url), data=data, headers=headers)
    try:
        with _OPENER.open(req, timeout=180) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def _is_a_dated_span(g):
    """`01/01/2027-31/03/2027`: two dates joined by a dash WITHOUT spaces, which `is_date`
    does not read as a range — a span of dates, not a number (bench, 2026-12-07)."""
    parts = re.split(r"\s*[-\u2013\u2014]\s*", g.strip())
    return len(parts) == 2 and all(is_date(x) for x in parts)


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g) or _is_a_dated_span(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    """The text with its e-mail addresses and telephone numbers withheld."""
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s))


def iso(day):
    m = DAY.match(day or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def table_of(answer):
    """The result table from the AJAX commands, or None."""
    try:
        cmds = json.loads(answer)
    except ValueError:
        return None
    inserts = [c.get("data") for c in cmds if isinstance(c, dict) and c.get("command") == "insert"
               and isinstance(c.get("data"), str)] if isinstance(cmds, list) else []
    found = [d for d in inserts if "tr-parent" in d]
    return max(found, key=len) if found else None


def records(table):
    """(records, rows whose detail was missing) from the result table."""
    sons = {k: v for k, v in SON.findall(table)}
    out, orphans = [], 0
    for did, row in PARENT.findall(table):
        cells = [text(c) for c in CELL.findall(row)]
        if len(cells) < 4:
            orphans += 1
            continue
        oid, trade, place, day = cells[:4]
        son = sons.get(did)
        if son is None:
            orphans += 1
        pairs = {text(k).rstrip(":"): v for k, v in PAIR.findall(son or "")}
        apply = re.search(r'href="([^"]+)"', son or "")
        medium = text(pairs.get("Medio de Contacto"))
        held = []
        if medium:
            held.append("contact_email" if "@" in medium else "contact_phone")
        rec = {
            "source": "empregoxunta", "country": "ES",
            "ledger_id": f"empregoxunta:{oid}", "id": oid,
            "url": f"{FORM}#{urllib.parse.quote(oid, safe='')}",
            "apply_url": html_mod.unescape(apply.group(1)) if apply else None,
            "apply_behind_login": bool(apply and "/UI/Login" in apply.group(1)),
            "title": trade or text(pairs.get("Cargo")) or None,
            "location": place or None,
            "dated": iso(day),
            "details": scrub(text(pairs.get("Detalles"))) or None,
        }
        held = sorted(set(held) | set(taken(rec)))
        if held:
            rec["withheld_fields"] = held
            if withheld_a_contact(held):
                rec["contacts_withheld"] = True
        out.append(rec)
    return out, orphans


def cmd_jobs(a):
    code, page = fetch(FORM)
    if code != 200:
        die(f"{FORM}: HTTP {code}. **The form's own https address, not the root** — see the docstring.")
    m = BUILD_ID.search(page)
    if not m or FORM_ID not in page:
        die(f"{FORM}: no `form_build_id` for `{FORM_ID}` — the form changed; a misreading, not an empty board.")
    code, answer = fetch(POST, {"selector_provincia": ALL_PROVINCES, "selector_orden": BY_DATE,
                                "form_build_id": m.group(1), "form_id": FORM_ID,
                                "_triggering_element_name": "op"})
    if code != 200:
        die(f"{POST}: HTTP {code}.")
    table = table_of(answer)
    if table is None:
        die(f"{POST}: {len(answer)} characters and no result table among the AJAX commands — "
            f"a reading that failed, not an empty board.", EXIT_PARTIAL)
    recs, orphans = records(table)
    seen, emitted = set(), 0
    for r in recs:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    held = sum(1 for r in recs if r.get("contacts_withheld"))
    note(f"{len(recs)} row(s), {len(seen)} distinct identifier(s), {emitted} emitted; {held} with a "
         f"contact withheld; {orphans} row(s) without their detail. **The board states no total and no "
         f"offer states it is open** — {len(seen)} is OUR count.")
    if not recs:
        die("the result table holds no offer row — a misreading until shown otherwise.", EXIT_PARTIAL)
    if orphans:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Galician public-employment offers from Emprego Xunta, through the form its search page posts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer of the four provinces, in ONE post")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
