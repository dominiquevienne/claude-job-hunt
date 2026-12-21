#!/usr/bin/env python3
"""Regione Liguria, annunci di lavoro (`flguest.regione.liguria.it`, Italy): the regional public
employment service's adverts still open, through the one public request its own list sends.

  liguria.py jobs [--limit N]

THE ROUTE (owner, 2026-12-21, Q79: «oui»; Q60 of 2026-12-14)

`/public/indexannunci` is an empty shell over plain HTTP; in a tab its list asks
`/services/api/DomandeLavoro?dataByOption=all&idProgramma=5&pageNumber=N&pageSize=15&stato=3`
(read in the tab's network view on 2026-12-19). **No key, no token, no session**: the app sets
no header of its own, and the visitor is `type: 'pubblico'` with `azToken: null`. Q60 allows a
public request with no key and no sign-in to be replayed once observed; this script sends that
request, with the page's own parameters, and nothing else.

THE RULES AND THE TERMS

`flguest.regione.liguria.it/robots.txt` answers 404: no rules (certain). The terms the list's
footer links (`www.regione.liguria.it/note-legali.html`) sit on the Region's institutional host,
whose `robots.txt` is `Disallow: /` for every agent, so they are not requested, by any route.
The owner let the adapter ship with the terms unread (Q79, 2026-12-21). No `Crawl-delay`
anywhere: the 2 s between requests are ours.

WHAT IS OPEN

The answer states `totalCount` and `totalPages`. Each item's own `dataScadenza` decides: **an
advert past its closing date is never emitted**; one without a closing date, or not
«Pubblicato» (`statoCod` 03), is counted and not emitted. Every page the answer names is read
(the list is sorted by creation), and the distinct codes read are set against `totalCount`.

EACH ADVERT

The advert's code (the only thing that tells two look-alike cards apart), the title, the
employer when the list names one, the town and province, the number of posts, the dates, and
two labels the site's cards carry: **traineeship** (a title that opens on «Tirocin…») and the
**protected categories** of Law 68/99 (`isLegge68`, `isLegge68Art18`), both kept and counted.
Province «EX» is a post abroad: `country` is then null. An advert has no address of its own in
the list, so `url` is the list's. **Never emitted:** the free text (`descrizione`, counted), the
contact (`contattoPresaInCarico`, `riferimentoAzienda`), the tokens.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "flguest.regione.liguria.it"
LIST = f"https://{HOST}/public/indexannunci"
API = f"https://{HOST}/services/api/DomandeLavoro"
PAGE_SIZE = 15                                   # the page's own `pageSize`
PUBLISHED = "03"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #2208: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# advert emitted. **SCOPE: the adverts whose own closing date is today or later, every page read.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[liguria] {msg}", file=sys.stderr)


_PACE = Pace(HOST, own=2.0)


def query(n):
    return API + "?" + urllib.parse.urlencode({
        "dataByOption": "all", "idProgramma": "5", "pageNumber": str(n),
        "pageSize": str(PAGE_SIZE), "stato": "3"})


def _ours(url):
    """The page's own request, with its own parameters, and nothing else."""
    s = urllib.parse.urlsplit(url)
    if s.scheme != "https" or s.netloc != HOST or s.path != urllib.parse.urlsplit(API).path:
        return False
    q = urllib.parse.parse_qs(s.query, keep_blank_values=True)
    n = q.get("pageNumber", [""])
    return len(n) == 1 and n[0].isdigit() and url == query(int(n[0]))


def _robots_gate(url):
    """The rules first, then the pace: one seam, so a bench can stub both."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    _PACE.wait()


def request(url):
    """Every request of a run goes through here: the address first, then the rules and the pace."""
    if not _ours(url):
        die(f"{url}: not the list's own request — never sent")
    return fetch(url)


def fetch(url):
    _robots_gate(url)
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(v or ""))
    return m.group(1) if m else None


def clean(v):
    return re.sub(r"\s+", " ", str(v or "")).strip() or None


def record(it):
    code = clean(it.get("codice"))
    fig = it.get("figuraProfessionale") if isinstance(it.get("figuraProfessionale"), dict) else {}
    title = clean(fig.get("tag"))
    if not code or not title:
        return None
    prov = clean(it.get("provincia"))
    try:
        posts = int(it.get("soggettiRichiesti"))
    except (TypeError, ValueError):
        posts = None
    law = ("L.68/99" if it.get("isLegge68") else "L.68/99 art.18" if it.get("isLegge68Art18") else None)
    return {
        "source": "liguria", "country": None if prov == "EX" else "IT",
        "ledger_id": f"liguria:{code}", "id": code, "url": LIST,
        "title": title,
        "employer": clean(it.get("azienda")),
        "town": clean(it.get("comune")), "province": prov,
        "posts": posts,
        "posted": day(it.get("createdAt")),
        "closes": day(it.get("dataScadenza")),
        "traineeship": bool(re.match(r"\s*tirocin", title, re.I)),
        "protected_category": law,
        "state": clean(it.get("statoCod")),
        # the free text: counted, never copied
        "description_chars": len(clean(it.get("descrizione")) or ""),
    }


def cmd_jobs(a, get=request, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    rep = {"total": None, "last": None, "pages": 0, "expired": 0, "undated": 0, "unpublished": 0,
           "unreadable": 0, "traineeship": 0, "protected": 0, "abroad": 0, "failed": None}
    seen, emitted, n = set(), 0, 1
    while True:
        url = query(n)
        code, body = get(url)
        try:
            d = json.loads(body) if code == 200 else None
        except ValueError:
            d = None
        items = d.get("items") if isinstance(d, dict) else None
        if not isinstance(items, list):
            rep["failed"] = f"page {n}: " + (f"HTTP {code}" if code != 200 else "not the answer's shape")
            if n == 1:
                die(f"{API} {rep['failed']}", EXIT_PARTIAL if code == 200 else EXIT_BROKEN)
            break
        if rep["total"] is None:
            rep["total"], rep["last"] = d.get("totalCount"), d.get("totalPages")
        rep["pages"] += 1
        new = 0
        for it in items:
            rec = record(it) if isinstance(it, dict) else None
            if rec is None:
                rep["unreadable"] += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            new += 1
            if rec["state"] != PUBLISHED:
                rep["unpublished"] += 1
                continue
            if rec["closes"] is None:
                rep["undated"] += 1
                continue
            if rec["closes"] < today:
                rep["expired"] += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            rep["traineeship"] += rec["traineeship"]
            rep["protected"] += rec["protected_category"] is not None
            rep["abroad"] += rec["country"] is None
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if not new or (rep["last"] and n >= rep["last"]) or (a.limit and emitted >= a.limit):
            break
        n += 1
    short = (rep["last"] or 0) - rep["pages"] if not a.limit else 0
    gap = (rep["total"] or 0) - len(seen) if not a.limit and not short else 0
    note(f"{emitted} advert(s) emitted, closing today ({today}) or later — {rep['traineeship']} traineeship(s), "
         f"{rep['protected']} for Law 68/99 categories, {rep['abroad']} abroad. The answer states {rep['total']} over "
         f"{rep['last']} page(s); {rep['pages']} page(s) read, {len(seen)} distinct codes: {rep['expired']} past "
         f"their closing date, {rep['undated']} without one, {rep['unpublished']} not «Pubblicato» (none of these "
         f"emitted), {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['failed']}" if rep["failed"] else "")
         + (f". **{short} page(s) the answer names were not read.**" if short > 0 else "")
         + (f". **{gap} of the {rep['total']} stated were not seen.**" if gap > 0 else "."))
    if rep["unreadable"] or rep["failed"] or short > 0 or gap > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Regione Liguria's open adverts, through its list's own request.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts whose closing date is today or later, every page read")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
