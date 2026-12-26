#!/usr/bin/env python3
"""Trabajos Diarios Honduras — the public list of offers on `hn.trabajosdiarios.com` (#2944).

  trabajosdiarios.py jobs [--limit N]

THE LIST

`/ofertas-trabajo` (the link the hn. home page gives) states «Ofertas de Empleo: 1 - 12 de N
resultados» and renders each offer as `<div class="card shadow-sm border-0 mb-3">`: the link
`/trabajo/<id>/<slug>`, the title in `<h3>`, the company in the `<p>` under it, a contract badge
(«Tiempo Completo»…), the place («San Pedro Sula, Cortés») and the date (DD/MM/YYYY). Pages
`/ofertas-trabajo?page=N` are followed only when the page links them (cap 20).

Measured 2026-12-26 on the one list page fetched while building this adapter (03:29:10Z):
«1 - 12 de 77 resultados», 12 cards, links to pages 2–7. **No adapter run was made against the
host.** Only the hn. instance is exercised; the network's other countries are not in this table.

The card's excerpt is not carried. An e-mail address or a telephone number in a title or a
company is withheld and declared (`contacts_withheld`). The phone scrubber catches the 8-digit
Honduran numbers.

PARTIAL (exit 6): a card with no link or no title, a linked page that fails, the page cap reached
with a next page linked, or fewer offers than the first page states. A first page with no card is
a misreading, never an empty board.

The rules (2026-12-25): `robots.txt` opens `/` with `Crawl-delay: 2`, which the pacer honours.
Terms: `no-clause` — the network's terms on es.trabajosdiarios.com (see the card).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "hn.trabajosdiarios.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/ofertas-trabajo"
SOURCE_NAME = "Trabajos Diarios"
PAGE_CAP = 20

CARD_SPLIT = re.compile(r'(?=<div class="card shadow-sm border-0 mb-3">)')
LINK = re.compile(r'<a href="(/trabajo/(\d+)/[^"?#]+)"')
TITLE = re.compile(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", re.S)
# The page breaks the line inside the tag: `<span\n    class="badge badge_celeste_suave …">`.
BADGE = re.compile(r'<span\s+class="badge badge_celeste_suave[^"]*">(.*?)</span>', re.S)
SPANS = re.compile(r'<span\s+class="text-dark">(.*?)</span>', re.S)
DATE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
STATED = re.compile(r"\d+\s*-\s*\d+\s+de\s+(\d+)\s+resultados?")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{6,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every card of the list and of each page it links, up to PAGE_CAP.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[trabajosdiarios] {msg}", file=sys.stderr)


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
    _pace.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "es-HN,es;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def stated(html):
    m = STATED.search(text(html))
    return int(m.group(1)) if m else None


def next_page(html, n):
    url = f"{LIST}?page={n + 1}"
    return url if f'href="{url}"' in (html or "") else None


def record(card):
    """One card → a record, or None when it has no link or no title."""
    lm, tm = LINK.search(card), TITLE.search(card)
    if not lm or not tm:
        return None
    title = scrub(text(tm.group(1)))
    if not title:
        return None
    place = posted = None
    for s in (text(x) for x in SPANS.findall(card)):
        d = DATE.match(s)
        if d:
            try:
                posted = datetime.date(int(d.group(3)), int(d.group(2)), int(d.group(1))).isoformat()
            except ValueError:
                pass
        elif s and place is None:
            place = s
    badge = BADGE.search(card)
    return declare({
        "source": "trabajosdiarios",
        "country": "HN",
        "ledger_id": f"trabajosdiarios:{lm.group(2)}", "id": lm.group(2),
        "url": BASE + lm.group(1),
        "title": title,
        "employer": scrub(text(tm.group(2))) or None,
        "location": place,
        "contract": text(badge.group(1)) if badge else None,
        "posted": posted,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    url, n, total, partial, pages = LIST, 1, None, [], 0
    seen, unread, emitted = set(), 0, 0
    while url:
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"page {n} ({url}) answered HTTP {code}")
            break
        pages += 1
        cards = CARD_SPLIT.split(body or "")[1:]
        if n == 1:
            if not cards:
                die(f"{url}: no offer card in {len(body or '')} characters — a misreading, not an empty board.",
                    EXIT_PARTIAL)
            total = stated(body)
        for c in cards:
            r = record(c)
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
        url = next_page(body, n)
        if url and n >= PAGE_CAP:
            partial.append(f"stopped at the page cap ({PAGE_CAP}) with page {n + 1} still linked")
            break
        n += 1
    if unread:
        partial.append(f"{unread} card(s) with no link or no title")
    if total is not None and len(seen) < total and not partial:
        partial.append(f"{len(seen)} offer(s) read against {total} stated")
    note(f"{emitted} offer(s) emitted. {len(seen)} read on {pages} page(s) against "
         f"{total if total is not None else 'no'} stated.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Trabajos Diarios Honduras: the public list of offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer on the list and the pages it links")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
