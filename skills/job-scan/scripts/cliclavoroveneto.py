#!/usr/bin/env python3
"""ClicLavoro Veneto — the Centri per l'Impiego offers of the Veneto region (Italy).

  cliclavoroveneto.py jobs [--limit N]

THE OFFERS LIVE ON ANOTHER HOST

`www.cliclavoroveneto.it/cerca-offerte-lavoro-lavoratori` (Liferay) carries no
offer: it loads `https://cpi-lavoratore.cliclavoroveneto.it/cpi/assets/ricercaOfferte.js`,
which frames `https://cpi-lavoratore.cliclavoroveneto.it/cpi/ricercaOfferte`
(a server-rendered Grails application). **That host is the one guarded**: its
rules are `User-agent: *` / `Disallow:` (24 bytes, 2026-12-08) — nothing refused,
no `Crawl-delay`; 2 s are ours.

THE LIST STATES ITS TOTAL

«Risultati trovati: 1003» (2026-12-08), with a count per province, twelve
cards a page, paged by the site's own `index?format=&offset=N&max=12`. `jobs`
walks the offsets to the stated total and reports what it read against it.

EACH CARD

`/cpi/ricercaOfferte/show/<id>` (the id is the ledger key; the `ret=` query is
dropped), the occupation as the title («CAMERIERI DI RISTORANTE»), the place
and its province code («ROANA (VI)»), «Pubblicato il: 04/12/2026». Nothing else
is read, so no contact can be carried.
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

HOST = "cpi-lavoratore.cliclavoroveneto.it"
INDEX = f"https://{HOST}/cpi/ricercaOfferte/index"
SHOW = f"https://{HOST}/cpi/ricercaOfferte/show/{{}}"
PAGE_SIZE = 12                       # the site's own pager
STATED = re.compile(r"Risultati trovati:\s*(?:<[^>]+>\s*)*(\d+)")
CARD = re.compile(r'(?s)<div class="risultato[^"]*">(.*?)</div>\s*</div>\s*</div>')
LINK = re.compile(r'href="/cpi/ricercaOfferte/show/(\d+)[^"]*"[^>]*>\s*<span class="titolo">(.*?)</span>')
AREA = re.compile(r'(?s)<div class="area">(.*?)</div>')
DATE = re.compile(r"Pubblicato il:\s*(\d{2})/(\d{2})/(\d{4})")
PLACE = re.compile(r"^(.*?)\s*\(([A-Z]{2})\)$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1058: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cliclavoroveneto] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "it-IT,it;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(offset):
    return f"{INDEX}?format=&offset={offset}&max={PAGE_SIZE}"


def cards_of(page):
    out = []
    for body in CARD.findall(page):
        link = LINK.search(body)
        if not link or not text(link.group(2)):
            out.append(None)
            continue
        area = text(AREA.search(body).group(1)) if AREA.search(body) else ""
        place = PLACE.match(area)
        d = DATE.search(body)
        oid = link.group(1)
        out.append({
            "source": "cliclavoroveneto", "country": "IT",
            "ledger_id": f"cliclavoroveneto:{oid}", "id": oid,
            "url": SHOW.format(oid),
            "title": text(link.group(2)),
            "location": (place.group(1) if place else area) or None,
            "province": place.group(2) if place else None,
            "posted": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else None,
            "region": "VENETO",
        })
    return out


def cmd_jobs(a):
    seen, emitted, bad, pages, offset, stated, failed = set(), 0, 0, 0, 0, None, None
    while True:
        url = page_url(offset)
        code, page = fetch(url)
        if code != 200:
            failed = f"offset {offset}: HTTP {code}"
            break
        if stated is None:
            s = STATED.search(page)
            if not s:
                die(f"{url}: no «Risultati trovati: N» — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
            stated = int(s.group(1))
        pages += 1
        got = cards_of(page)
        if not got:
            failed = f"offset {offset}: no card"
            break
        for rec in got:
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
        offset += PAGE_SIZE
        if offset >= stated or (a.limit and emitted >= a.limit):
            break
    short = (stated or 0) - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read; the list states {stated}; {len(seen)} distinct, {emitted} emitted, {bad} unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the list states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Veneto's public-employment offers, from the CPI search that ClicLavoro Veneto frames.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the search states, page by page")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
