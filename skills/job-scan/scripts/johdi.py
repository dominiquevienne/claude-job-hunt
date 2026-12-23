#!/usr/bin/env python3
"""JOHDI Suite (`ats.johdisuite.ch`, Switzerland) — the open offers an employer publishes through the JOHDI widget.

  johdi.py list --page URL [--limit N]

THE ROUTE (#2773): an employer's careers page carries the widget,
`<div id="ats-offers" data-locale="fr" data-company-hash-key="…" data-flow="web">`, and
`https://ats.johdisuite.ch/widget/js/ats-widget.js`. The bundle (read 2026-12-23) builds
`GET https://ats.johdisuite.ch/api/company/<companyHashKey>/publicationFlows/<flow>/offers/<locale>`,
which answers a JSON list, with no pager and no count. Measured on HOTELA
(`hotela.ch/carriere-et-offres-demploi/`, the owner's answer to Q89): 6 offers.

THE KEY IS READ, NEVER WRITTEN: `companyHashKey` is an opaque, encrypted string that the
employer's page publishes. The run reads it from the page every time (the Q78 precedent), so
nothing in this file names an employer.

THE RULES: `ats.johdisuite.ch` is `User-agent: *` / `Disallow:` (empty) (measured 2026-12-23 by
the owner's session); each employer's page is held against its own host's rules. THE TERMS: the
ATS root is a login page that links none (`none-found`, 2026-12-23); each employer's are read on
its own domain before its first run.

THE RECORD: address `<the employer's page>#/offer/<id>/<slug>` (never opened), title, the day
published, contract type, the rate («80-100%»), the place and canton, the sector, and the
introduction's LENGTH only: its text is never written. No application form is touched.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

ATS = "ats.johdisuite.ch"
WIDGET = re.compile(r'<div\b[^>]*\bid="ats-offers"[^>]*>', re.S)
KEY = re.compile(r"[A-Za-z0-9+/=_-]{20,1000}")
API = re.compile(r"https://ats\.johdisuite\.ch/api/company/([A-Za-z0-9+/=_-]{20,1000})/publicationFlows/([a-z]{1,20})/offers/([a-z]{2})")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-23 (HOTELA).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[johdi] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def fetch(url, accept="text/html"):
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or not p.hostname:
        die(f"{url}: not an https address", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(p.hostname, Pace(p.hostname, own=2.0)).wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": accept})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def widget(body):
    """`(key, flow, locale)` from the page's JOHDI widget, or None when the page carries none."""
    m = WIDGET.search(body or "")
    if not m:
        return None
    tag = m.group(0)

    def attr(name):
        a = re.search(r'\b' + name + r'="([^"]*)"', tag)
        return htmlmod.unescape(a.group(1)).strip() if a else ""
    return attr("data-company-hash-key"), attr("data-flow") or "web", attr("data-locale") or "fr"


def api_url(key, flow, locale):
    url = f"https://{ATS}/api/company/{key}/publicationFlows/{flow}/offers/{locale}"
    return url if API.fullmatch(url) else None


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(markup or "")))).strip() or None


def rate(lo, hi):
    lo, hi = text(lo), text(hi)
    if not lo and not hi:
        return None
    return f"{lo}%" if not hi or hi == lo else (f"{hi}%" if not lo else f"{lo}-{hi}%")


def record(page, row):
    """The record of one offer, or None when it lacks its id, slug, title or day."""
    ident, slug, title = str(row.get("id") or ""), str(row.get("slug") or ""), text(row.get("title"))
    day = str(row.get("publication_date") or "")
    if not (re.fullmatch(r"\d{1,9}", ident) and re.fullmatch(r"[a-z0-9-]{1,200}", slug) and title
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}", day)):
        return None
    base = page.split("#", 1)[0]
    return {
        "source": "johdi", "ledger_id": f"johdi:{ident}", "id": ident,
        "url": f"{base}#/offer/{ident}/{slug}", "title": title, "employer_page": base,
        "posted": day, "contract_type": text(row.get("contract_type")),
        "rate": rate(row.get("activity_from"), row.get("activity_to")),
        "place": text(row.get("work_place")) or text(row.get("city")), "canton": text(row.get("canton")),
        "sector": text(row.get("sector")), "introduction_chars": len(text(row.get("introduction")) or ""),
    }


def cmd_list(a, get=fetch):
    page = (a.page or "").strip()
    p = urllib.parse.urlsplit(page)
    if p.scheme != "https" or not p.hostname or p.hostname == ATS:
        die(f"--page {page!r}: the employer's own careers page, in https, is expected.", EXIT_REFUSED)
    code, body = get(page)
    if code != 200:
        die(f"{page}: HTTP {code}")
    w = widget(body)
    if w is None:
        die(f"{page}: HTTP 200 and no JOHDI widget (`div#ats-offers`) — not a JOHDI page, or it changed.")
    key, flow, locale = w
    url = api_url(key, flow, locale) if KEY.fullmatch(key or "") else None
    if url is None:
        die(f"{page}: the widget's key, flow or locale is not of the shape measured — refused before sending.",
            EXIT_REFUSED)
    code, body = get(url, "application/json")
    if code != 200:
        die(f"JOHDI offers route: HTTP {code}")
    try:
        rows = json.loads(body)
    except ValueError:
        die("JOHDI offers route: HTTP 200 and not JSON — the route changed.")
    if not isinstance(rows, list):
        die("JOHDI offers route: HTTP 200 and not a list of offers — the route changed.")
    out, seen, broken = [], set(), 0
    for row in rows:
        r = record(page, row) if isinstance(row, dict) else None
        if r is None:
            broken += 1
        elif r["id"] not in seen:
            seen.add(r["id"])
            out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{p.hostname}: {len(out)} offer(s) read; the route states no count, and the list has no pager"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} offer(s) did not read (no id, slug, title or day).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="JOHDI Suite: an employer's open offers, through its widget.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the employer's open offers")
    s_.add_argument("--page", required=True, help="the employer's careers page that carries the JOHDI widget")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
