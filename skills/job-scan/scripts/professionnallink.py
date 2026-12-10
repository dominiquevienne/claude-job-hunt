#!/usr/bin/env python3
"""ProfessionnalLink (`professionnallink.com`) — a West African board of offers (and of CVs, never read), one page per country, read inside a declared publication window.

  professionnallink.py list --country BF|NE [--window-days N] [--limit N]

A PAGE PER COUNTRY, AN ARCHIVE PER PAGE, AN OPEN OFFER PER CARD

`/emplois/emploi-<country>/` lists that country's offers, ten a page,
newest first by «Publiée le», paginated by `?page=N` while a «Suivant» link
points there. Each card carries the title, the employer, the country and
city, the education level, the sector, «Limite : dd-mm-yyyy» and
«Publiée le dd-mm-yyyy». The page's «Offres disponibles» figure counts the
country's offers of every period, closed ones included: **10 178 for
Burkina Faso, 484 for Niger** (2026-12-07 14:30 UTC). It is printed, never
compared — it is an archive count, not the live list.

So the walk stops at the first page whose cards are all published before a
declared window (`--window-days`, 30 by default), and only the cards whose
own «Limite» is today or later are emitted. **Two countries are exercised,
so two are declared**: Burkina Faso (`burkina-faso`: the board's centre of
gravity, ten a day) and Niger (`niger`). On 2026-12-07 Niger's newest offer
was published 24-11-2026 and closed 30-11-2026 — **zero open**, said as such
with the closing date of the newest card: a zero that is the board's state,
not a failure of ours (#1398).

THE WITNESS: the open offers against the cards read in the window, and the
cards' own dates — the stated archive count printed beside, uncompared.

**NEVER READ: the «Demandes»** (`/la-liste-des-demandes-d-emploi/`,
`/recherche-de-profil/`) — they are candidates' CVs. The offer page itself
(`/emp/<slug>/`) is not fetched: the card carries the record, and contacts
are never read. Rules open (`/administration/`, `/parametre/`,
`/affiliation/…` refused); redirects are re-gated (#1605).

Measured for #1573 (opened under #1382), 2026-12-07 13:58–14:40 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
from _ua import UA
import _gated  # #1607

HOST = "professionnallink.com"
BASE = "https://professionnallink.com"
# the country pages exercised — and so declared in `countries:` — on 2026-12-07
COUNTRIES = {"BF": "burkina-faso", "NE": "niger"}
WINDOW_DAYS = 30
CARD_RE = re.compile(r'<article class="pl-offer-card">(.*?)</article>', re.S)
STATED_RE = re.compile(r'pl-offers-summary"><span>[^<]*</span><strong>(\d+)</strong>')
NEVER = ("/la-liste-des-demandes-d-emploi/", "/recherche-de-profil/", "/demande")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the open
# Burkina Faso cards of 2026-12-07 14:38 UTC (Niger emits none that day, said as such).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[professionnallink] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if any(n in parts.path for n in NEVER):
        die(f"{url}: a CV list — never read by this adapter.", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr,en;q=0.5"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def iso(d):
    m = re.fullmatch(r"\s*(\d{1,2})-(\d{1,2})-(\d{4})\s*", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def tag(card, kind):
    m = re.search(r'href="/emplois/' + kind + r'[^"]*"><i class="fa [^"]*"></i>\s*([^<]+)</a>', card)
    return text(m.group(1)) if m else None


def cards(body):
    out = []
    for c in CARD_RE.findall(body or ""):
        t = re.search(r'class="pl-offer-title" href="(/emp/([^"]+?)/?)">(.*?)</a>', c, re.S)
        if not t:
            continue
        comp = re.search(r'class="pl-offer-company">(.*?)</p>', c, re.S)
        slug = t.group(2)
        out.append({
            "source": "professionnallink", "ledger_id": f"professionnallink:{slug}", "id": slug,
            "url": BASE + t.group(1),
            "title": text(t.group(3)),
            "employer": text(comp.group(1)) if comp else None,
            "country_name": tag(c, "emploi-"),
            "city": tag(c, "ville/"),
            "education": tag(c, "niveau-etude/"),
            "sector": tag(c, "secteur/"),
            "posted": iso((re.search(r"Publiée le ([^<]+)", c) or [None, None])[1]),
            "closes": iso((re.search(r"Limite : ([^<]+)", c) or [None, None])[1]),
        })
    return out


def cmd_list(a):
    slug = COUNTRIES[a.country]
    first = f"{BASE}/emplois/emploi-{slug}/"
    today = dt.date.today()
    cut = (today - dt.timedelta(days=a.window_days)).isoformat()
    read, stated, page = [], None, 1
    while True:
        url = first if page == 1 else f"{first}?page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        found = cards(body)
        if page == 1:
            m = STATED_RE.search(body)
            stated = int(m.group(1)) if m else None
            if not found:
                die(f"{url}: HTTP 200 and no offer card — the page changed shape.", EXIT_PARTIAL)
        inside = [c for c in found if not c["posted"] or c["posted"] >= cut]
        read += [c for c in inside if c["id"] not in {r["id"] for r in read}]
        if len(inside) < len(found) or not found or f"?page={page + 1}" not in body:
            break
        page += 1
    iso_today = today.isoformat()
    rows = [dict(c, country=a.country) for c in read if not c["closes"] or c["closes"] >= iso_today]
    closed = [c for c in read if c["closes"] and c["closes"] < iso_today]
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"emploi-{slug}: the page states {stated if stated is not None else '?'} offer(s) of every period "
         f"(an archive count, printed, not compared).")
    note(f"{len(read)} card(s) published in the last {a.window_days} day(s), over {page} page(s): "
         f"**{len(rows)} open emitted**, {len(closed)} closed (their own «Limite» past)"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if not rows:
        newest = cards(get(first)[1])[:1] if not read else read[:1]
        if newest:
            n = newest[0]
            note(f"0 open today — the newest card, «{n['title']}», published {n['posted']}, closed {n['closes']}: "
                 "the board's state, not a failure." + (f" 0 open today among the {len(closed)} read." if closed else ""))


def main():
    p = argparse.ArgumentParser(description="ProfessionnalLink — a country page walked inside a publication window; only offers whose own «Limite» is not past are emitted. The CV lists are never read.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the open offers of one country, published in the window")
    s.add_argument("--country", choices=sorted(COUNTRIES), required=True)
    s.add_argument("--window-days", type=int, default=WINDOW_DAYS)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
