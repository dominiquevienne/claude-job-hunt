#!/usr/bin/env python3
"""99jobs (Brazil) — the first page of the public search of opportunities on `99jobs.com` (#2916).

  ninetyninejobs.py jobs [--limit N]

THE LIST

The home page links «busca mais vagas», `/opportunities/filtered_search`, a server-rendered page
that states «Foram encontrados <N> oportunidades» (also `<input name="count_opportunities"
value="N">`) and shows offers as `<a class="opportunity-card" href="https://<company>.99jobs.com/
vagas/<id>-<slug>?utm_…">`: the title in `<h1>` (cut with «...»), the level and the working mode
as `opportunity-label`s, the place in `opportunity-address`, the company in `<h2>`. A first block
of featured offers repeats offers of the main list. «Ver Mais» loads more in the browser; the page
links no next page, and the adapter composes none.

Measured 2026-12-26 on the one page fetched while building this adapter (03:35:46Z): 3 877
stated, 25 cards, **20 distinct offers**, all at Brazilian places. **No adapter run was made
against the host.**

A DECLARED SAMPLE: a run reads the 20 offers the page carries and prints them against the stated
total; it is never the board. The offer's address is kept without its `utm_` tracking query. A
title cut by the page keeps its «...» and the record says `title_truncated: true`. `country` is
BR when the place ends in a Brazilian state code («Guarulhos, SP»), otherwise null. An e-mail
address or a telephone number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a card with no address on a 99jobs host or no title. A page with no card is a
misreading, never an empty board.

The rules (2026-12-25): `robots.txt` has only comments — no group, so no rule refuses us. No
`Crawl-delay`, and a run makes one request. Terms: `no-clause` (see the card).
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

HOST = "99jobs.com"
BASE = f"https://{HOST}"
# The address as the home page links it (2026-12-26), tracking query included: never rebuilt.
LIST = (f"{BASE}/opportunities/filtered_search?utm_source=tagportal&utm_medium=ses_vagas"
        f"&utm_campaign=buscamaisvagas&utm_id=001")
SOURCE_NAME = "99jobs"

# A card is one `<a class="opportunity-card" href="…">…</a>`; nothing inside it is a link.
CARD = re.compile(r'<a class="opportunity-card" href="([^"]+)">(.*?)</a>', re.S)
AD = re.compile(r"^https://([a-z0-9-]+)\.99jobs\.com/vagas/(\d+)-[^?#]+")
TITLE = re.compile(r"<h1>(.*?)</h1>", re.S)
LABEL = re.compile(r'<span class="opportunity-label opportunity-label-([a-z-]+)">(.*?)</span>', re.S)
PLACE = re.compile(r'<div class="opportunity-address">.*?<p>(.*?)</p>', re.S)
COMPANY = re.compile(r'<div class="opportunity-company-infos">\s*<h2>(.*?)</h2>', re.S)
STATED = re.compile(r'name="count_opportunities" value="(\d+)"')
UF = {"AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA", "PB", "PR",
      "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"}

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: the offers of the first search page — a declared sample.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[99jobs] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "pt-BR,pt;q=0.9"})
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


def record(href, body):
    """One card → a record, or None when its address is not a 99jobs offer or it has no title."""
    m = AD.match(htmlmod.unescape(href))
    tm = TITLE.search(body)
    if not m or not tm:
        return None
    title = scrub(text(tm.group(1)))
    if not title:
        return None
    labels = {k: text(v) for k, v in LABEL.findall(body)}
    pm, cm = PLACE.search(body), COMPANY.search(body)
    place = text(pm.group(1)) if pm else None
    tail = (place or "").rsplit(",", 1)[-1].strip()
    return declare({
        "source": "99jobs",
        "country": "BR" if tail in UF else None,
        "ledger_id": f"99jobs:{m.group(2)}", "id": m.group(2),
        "url": m.group(0),
        "title": title,
        "title_truncated": title.endswith("..."),
        "employer": (scrub(text(cm.group(1))) or None) if cm else None,
        "location": place,
        "level": labels.get("level"),
        "workplace": labels.get("acting-mode"),
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    cards = CARD.findall(body or "")
    if not cards:
        die(f"{LIST}: no opportunity card in {len(body or '')} characters — a misreading, not an empty board.",
            EXIT_PARTIAL)
    sm = STATED.search(body)
    total = int(sm.group(1)) if sm else None
    partial, seen, unread, emitted = [], set(), 0, 0
    for href, card in cards:
        r = record(href, card)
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
    if unread:
        partial.append(f"{unread} card(s) with no 99jobs offer address or no title")
    note(f"{emitted} offer(s) emitted, {len(seen)} distinct on the first page of "
         f"{total if total is not None else 'an unstated number'} stated — a declared sample, never the board.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="99jobs (Brazil): the first page of the public search.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the offers of the first search page, a declared sample")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
