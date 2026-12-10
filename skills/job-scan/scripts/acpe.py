#!/usr/bin/env python3
"""ACPE — Agence Congolaise Pour l'Emploi (`www.acpe.cg`, Congo-Brazzaville): the public
employment service's offers STILL OPEN, read newest first from the list its site renders.

  acpe.py jobs [--limit N]

THE LIST

`/offres-emplois` is rendered server-side: «4063 Offre(s) enregistrée(s)» on 2026-12-08 —
every offer ever registered, not the open ones — 12 cards a page, the site's own pager
`?page=N`, newest first (ids 4996–4985 on page 1, 4984–4972 on page 2).

**Each card states its deadline** («Date limite de dépôt des candidatures», dd-mm-yyyy). An
offer whose deadline has passed is never emitted. The list is ordered by registration, not by
deadline, so the walk does not stop at the first expired card: it stops after
`STOP_AFTER_EXPIRED` (24, two pages) expired cards IN A ROW — a declared bound, printed in
the run line (as `goafrica.py`, #1572). A card without a readable deadline is not emitted
and is counted apart. A run that finds nothing open says «0 open today» and exits 0.

The rules (2026-12-08): `User-agent: *` and an empty `Disallow:`. No `Crawl-delay`: 2 s are
ours.

EACH OFFER

From its card: the id and address `/details-offre-emplois/N`, the title, the employer, the
city, the contract, the salary as written, the deadline (`closes`). The advert page is not
read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "www.acpe.cg"
LIST = f"https://{HOST}/offres-emplois"
STOP_AFTER_EXPIRED = 24                  # expired cards in a row before the walk stops
CARD = re.compile(r'(?s)<h5 class="mb-0"><a[^>]*>(.*?)</a></h5>(.*?)Date limite de dépôt des candidatures'
                  r'</span>\s*<span[^>]*>\s*([^<]*?)\s*</span>.*?href="https://www\.acpe\.cg/details-offre-emplois/(\d+)"')
TAG = re.compile(r'(?s)<li class="job-cats[^"]*\b(fulltime|private|urgent)\b[^"]*">(.*?)</li>')
TITLE = re.compile(r'(?s)<h4 class="mb-1"><a[^>]*>(.*?)</a></h4>')
STATED = re.compile(r"(\d[\d\s ]*)\s*Offre\(s\) enregistrée\(s\)")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1805: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# offer emitted. **SCOPE: the offers still open (deadline today or later), newest first, the
# walk stopping after STOP_AFTER_EXPIRED expired cards in a row.** Zero open is a run that held.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[acpe] {msg}", file=sys.stderr)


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
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def stated(page):
    m = STATED.search(text(page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def day(s):
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", (s or "").strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def cards(page):
    """[(id, record or None)] in the page's order."""
    out = []
    for employer, body, deadline, oid in CARD.findall(page):
        t = TITLE.search(body)
        title = text(t.group(1)) if t else ""
        if not title:
            out.append((oid, None))
            continue
        tags = {k: text(v) for k, v in TAG.findall(body)}
        closes = day(text(deadline))
        out.append((oid, {
            "source": "acpe", "country": "CG",
            "ledger_id": f"acpe:{oid}", "id": oid, "url": f"https://{HOST}/details-offre-emplois/{oid}",
            "title": title,
            "employer": text(employer) or None,
            "location": tags.get("fulltime") or None,
            "contract": tags.get("private") or None,
            "salary": tags.get("urgent") or None,
            "closes": closes.isoformat() if closes else None,
        }))
    return out


def walk(get, today, limit=None):
    rep = {"stated": None, "pages": 0, "read": 0, "expired": 0, "undated": 0, "unreadable": 0,
           "stopped": None}
    out, seen, run, n = [], set(), 0, 1
    while True:
        url = page_url(n)
        code, page = get(url)
        if code != 200:
            rep["stopped"] = f"list page {n}: HTTP {code}"
            break
        if rep["stated"] is None:
            rep["stated"] = stated(page)
            if rep["stated"] is None:
                die(f"{url}: no «N Offre(s) enregistrée(s)» — the page changed; a misreading, not "
                    f"an empty board.", EXIT_PARTIAL)
        rep["pages"] += 1
        got = cards(page)
        if not got:
            if n == 1 and rep["stated"]:
                die(f"{url}: «{rep['stated']} Offre(s)» and no card — the page changed.", EXIT_PARTIAL)
            break
        new = 0
        for oid, rec in got:
            if oid in seen:
                continue
            seen.add(oid)
            new += 1
            rep["read"] += 1
            if rec is None:
                rep["unreadable"] += 1
                continue
            if rec["closes"] is None:
                rep["undated"] += 1
                run = 0
                continue
            if rec["closes"] < today:
                rep["expired"] += 1
                run += 1
                if run >= STOP_AFTER_EXPIRED:
                    rep["stopped"] = f"{STOP_AFTER_EXPIRED} expired cards in a row"
                    return out, rep
                continue
            run = 0
            out.append(rec)
            if limit and len(out) >= limit:
                rep["stopped"] = f"--limit {limit}"
                return out, rep
        if not new:
            break
        n += 1
    return out, rep


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    recs, rep = walk(get, today, a.limit)
    for r in recs:
        print(json.dumps(r, ensure_ascii=False))
    # `checked_run.py` takes a zero for the board's state only with the number of adverts read beside it
    read = rep["read"] - rep["unreadable"]
    head = f"0 open today among the {read} read" if not recs else f"{len(recs)} open offer(s) emitted"
    note(f"{head}. The list states {rep['stated']} offers registered (every date); {rep['pages']} "
         f"page(s), {rep['read']} card(s) read: {rep['expired']} past their deadline, "
         f"{rep['undated']} without a readable deadline (not emitted), {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['stopped']}" if rep["stopped"] else "") + ".")
    if rep["unreadable"] and rep["unreadable"] == rep["read"]:
        die("no card was readable — the list changed; a misreading.", EXIT_PARTIAL)
    if rep["unreadable"] or (rep["stopped"] or "").startswith("list page"):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="ACPE (Congo)'s open offers, newest first, from the list its site renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the offers still open, read newest first")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
