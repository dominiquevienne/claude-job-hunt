#!/usr/bin/env python3
"""Emploi.nc (`emploi.nc`, New Caledonia) — the government's online employment service: every offer, page by page.

  emploinc.py jobs [--limit N]

THE LIST IS SERVER-RENDERED

The home page is a React Router application, but it renders on the server
(`"ssr":true`): `/offers/search`, linked by the home page, carries its ten
offers in the HTML and states the extent, «123 résultats trouvés. Page 1 sur
13» (2026-12-08). The application's own pager (`public-offers-page-*.js`)
writes `?page=N`; the rules are `User-agent: *` / `Allow: /`, so every page is
open. `jobs` walks the pages until the stated count and reports what it read
against it.

EACH CARD

`/offers/<id>` the address; `<h3>` the title as written (it often begins with
the number of posts); the employer as the card names it («Anonyme» when the
employer is withheld by the service); the commune; «Expire le», «Publiée le»,
«Débute le»; the contract (`CDD`, `CDI` …). The page's loader data also holds
the advisers' e-mail addresses: they are never read. The title is free text
and goes through the e-mail and telephone scrub (New Caledonian numbers are six
digits, written in pairs); any marker is declared.

No `Crawl-delay`; 2 s are ours.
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
from _withheld import taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "emploi.nc"
LIST = f"https://{HOST}/offers/search"
STATED = re.compile(r"(\d+)\s*résultats?\s*trouvés?")
PAGES = re.compile(r"Page\s*(\d+)\s*sur\s*(\d+)")
CARD = re.compile(r'(?s)<a [^>]*href="/offers/([0-9a-z]{8,})(?:#top)?"[^>]*>(.*?)</a>')
H3 = re.compile(r"(?s)<h3[^>]*>(.*?)</h3>")
P = re.compile(r"(?s)<p[^>]*>(.*?)</p>")
DAY = re.compile(r"(\d{2})/(\d{2})/(\d{4})")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# New Caledonian numbers: six digits, written in pairs (`27 12 34`, `27.12.34`), optionally +687.
PHONE_RE = re.compile(r"(?<![\d/])(?:\+?687[\s.]?)?\d{2}[\s.]\d{2}[\s.]\d{2}(?![\d/])")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1568: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[emploinc] {msg}", file=sys.stderr)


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
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.7"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<!--.*?-->", "", s or "")))).strip()


def iso(s):
    m = DAY.search(s or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s or ""))


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def cards_of(page):
    """[(id, record or None)] for each offer card after the results header."""
    i = page.find("résultat")
    out = []
    for oid, body in CARD.findall(page[i:] if i >= 0 else ""):
        h3 = H3.search(body)
        title = scrub(text(h3.group(1))) if h3 else ""
        if not title:
            out.append((oid, None))
            continue
        ps = [text(x) for x in P.findall(body[h3.end():])]
        closes = next((p for p in ps if p.startswith("Expire le")), None)
        posted = next((p for p in ps if p.startswith("Publiée le")), None)
        starts = next((p for p in ps if p.startswith("Débute le")), None)
        k = ps.index(closes) if closes in ps else -1
        employer = ps[k - 2] if k >= 2 else None
        commune = ps[k - 1] if k >= 1 else None
        contract = ps[k + 1] if 0 <= k < len(ps) - 1 and not ps[k + 1].startswith(("Publiée", "Débute")) else None
        rec = {
            "source": "emploinc", "country": "NC",
            "ledger_id": f"emploinc:{oid}", "id": oid, "url": f"https://{HOST}/offers/{oid}",
            "title": title, "employer": employer, "location": commune, "contract": contract,
            "posted": iso(posted), "starts": iso(starts), "closes": iso(closes),
        }
        held = taken(rec)
        if held:
            rec["withheld_fields"] = held
            if withheld_a_contact(held):
                rec["contacts_withheld"] = True
        out.append((oid, rec))
    return out


def cmd_jobs(a):
    seen, emitted, bad, pages_read, stated, last, failed = set(), 0, 0, 0, None, None, None
    n = 1
    while True:
        url = page_url(n)
        code, page = fetch(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if stated is None:
            t, p = STATED.search(text(page)), PAGES.search(text(page))
            if not t or not p:
                die(f"{url}: no «N résultats trouvés» or «Page 1 sur M» — the page changed; "
                    f"a misreading, not an empty board.", EXIT_PARTIAL)
            stated, last = int(t.group(1)), int(p.group(2))
        pages_read += 1
        got = cards_of(page)
        if not got:
            failed = f"page {n}: no card"
            break
        for oid, rec in got:
            if rec is None:
                bad += 1
                continue
            if oid in seen:
                continue
            seen.add(oid)
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        n += 1
        if n > last or (a.limit and emitted >= a.limit):
            break
    short = (stated or 0) - len(seen) if not a.limit else 0
    note(f"{pages_read} page(s) of {last} read; the service states {stated}; {len(seen)} distinct, "
         f"{emitted} emitted, {bad} card(s) unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the service states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="New Caledonia's public-employment offers from Emploi.nc, page by page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the service lists, against the count it states")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
