#!/usr/bin/env python3
"""Agence Emploi Jeunes — Côte d'Ivoire's public employment agency (`agenceemploijeunes.ci`), read from the server-rendered pages of its own offer list, against the total the same pages state.

  aej.py list [--limit N] [--max-pages N]

THE LIST (#2531): `/offres-emploi?show_all=1` is the address the page writes itself
(`all_offers_url`). It is a Laravel + Inertia page. The server renders its data into the page's
`data-page` attribute, so a plain GET carries the list; no request of the app's is replayed.
`props.offres` is a Laravel paginator: 12 a page, `total`, `last_page`, and a `next_page_url`
that the page writes. The adapter follows that address, page after page.

THE RULES: `robots.txt` is `User-agent: *` with an empty `Disallow:` (2026-12-19), so everything is
open. No `Crawl-delay` is written, so the 2 s are ours.
THE TERMS: `/conditions-generales`, read on 2026-12-19. They bind account holders («Respecter les
droits de propriété intellectuelle de l'AEJ»), and no clause names automated reading or copying
(`no-clause`).

THE WITNESS: the paginator's own `total`. The run compares the distinct references read with it.

THE RECORD: one offer per row.
- `id` is the offer's `reference` (e.g. `YOPO-182308-12-2026`).
- `url` is `/offres-emploi/<reference>`, the page's own route (`offres-emploi.show`); it is never
  opened.
- Fields: title, employer (null when the site writes «Entreprise confidentielle»), contract, sector,
  education level, place, regional agency, number of posts, posting day, last day (`date_fin`).
- `traineeship` is true when the contract is a «STAGE…».
The list carries no contact, and no offer page is opened.

A row whose last day is before today is counted apart and not emitted. Côte d'Ivoire keeps UTC all
year, so today is the UTC date.

PARTIAL (exit 6): the page cap reached while a next page is still written, or a later page that
did not carry the list. A first page without the list is a broken route (exit 2).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "agenceemploijeunes.ci"
BASE = f"https://{HOST}"
LIST = BASE + "/offres-emploi"
FIRST = LIST + "?show_all=1"
MAX_PAGES = 40
CONFIDENTIAL = "entreprise confidentielle"

DATA_PAGE = re.compile(r'data-page="([^"]*)"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-19. **SCOPE: every offer of the list the page writes (`show_all=1`), less those
# whose last day has passed.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "contract"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[aej] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def is_list_page(url):
    """Only the list, as the page writes it: `/offres-emploi?show_all=1[&page=N]`."""
    p = urllib.parse.urlsplit(url or "")
    if (p.scheme, p.netloc, p.path) != ("https", HOST, "/offres-emploi"):
        return False
    q = urllib.parse.parse_qs(p.query)
    return q.get("show_all") == ["1"] and set(q) <= {"show_all", "page"} and all(
        v.isdigit() for v in q.get("page", ["1"]))


def fetch(url):
    if not is_list_page(url):
        die(f"{url}: not a page of the offer list — never sent", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "fr-CI,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def paginator(body):
    """The page's `props.offres`, or None."""
    m = DATA_PAGE.search(body or "")
    if not m:
        return None
    try:
        page = json.loads(html.unescape(m.group(1)))
    except ValueError:
        return None
    o = (page.get("props") or {}).get("offres") if isinstance(page, dict) else None
    return o if isinstance(o, dict) and isinstance(o.get("data"), list) else None


def text(v):
    """The site writes Python-like strings for empties (`'None'`); those are no value."""
    v = str(v).strip() if v is not None else ""
    return None if v in ("", "None", "null") else v


def number(v):
    v = text(v)
    return int(v) if v and v.isdigit() else None


def day(v):
    v = text(v)
    return v if v and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) else None


def record(row):
    ref = text(row.get("reference")) or text(row.get("slug"))
    employer = text(row.get("entreprise"))
    contract = text(row.get("type_contrat"))
    return {
        "source": "aej", "country": "CI", "ledger_id": f"aej:{ref}", "id": ref,
        "url": f"{LIST}/{urllib.parse.quote(ref)}",
        "title": text(row.get("titre")),
        "employer": None if employer and employer.lower() == CONFIDENTIAL else employer,
        "contract": contract,
        "sector": text(row.get("secteur")),
        "education": text(row.get("niveau_etude")),
        "place": text(row.get("localisation")),
        "agency": text(row.get("agence_regionale")),
        "positions": number(row.get("nombre_places")),
        "posted": day(row.get("date_publication")),
        "closes": day(row.get("date_fin")),
        "traineeship": bool(contract and contract.upper().startswith("STAGE")),
    }


def cmd_list(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    kept, seen, past, undated, repeats, confidential = [], set(), 0, 0, 0, 0
    url, page, total, partial = FIRST, 0, None, None
    while url:
        if page >= a.max_pages:
            partial = f"the walk stopped at --max-pages {a.max_pages} with a next page still written"
            break
        code, body = get(url)
        page += 1
        o = paginator(body) if code == 200 else None
        if o is None:
            if page == 1:
                die(f"{url}: HTTP {code}, no offer list in the page data — the page changed shape or refused.")
            partial = f"page {page} answered HTTP {code} with no offer list"
            break
        if total is None and isinstance(o.get("total"), int):
            total = o["total"]
        for row in o["data"]:
            if not isinstance(row, dict):
                continue
            r = record(row)
            if not r["id"] or not r["title"]:
                continue
            if r["id"] in seen:
                repeats += 1
                continue
            seen.add(r["id"])
            if r["closes"] and r["closes"] < today:
                past += 1
                continue
            undated += r["closes"] is None
            confidential += r["employer"] is None
            kept.append(r)
        nxt = o.get("next_page_url")
        if nxt and not is_list_page(nxt):
            partial = f"page {page} wrote a next address outside the list ({nxt}) — not followed"
            break
        url = nxt
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the offer list, {page} page(s): {len(seen)} distinct offer(s) read, **{len(kept)} emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {past} past their last day ({today}, UTC), not emitted" if past else "")
         + (f"; {undated} with no last day, emitted with `closes: null`" if undated else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + f"; {sum(r['traineeship'] for r in kept)} traineeship(s) and {confidential} with the employer withheld"
         " by the site among those emitted.")
    if isinstance(total, int):
        if len(seen) == total:
            note(f"the list's own `total` is {total} — read in full.")
        elif len(seen) < total:
            note(f"the list's own `total` is {total} — **{total - len(seen)} fewer read**.")
        else:
            note(f"the list's own `total` is {total} — {len(seen) - total} MORE read than it states (the list grew under the walk).")
    else:
        note("the list stated no `total` — nothing to compare" + ("; a zero here has no witness." if not seen else "."))
    if total == 0 and not seen:
        note(stated_zero("the list's `total` is 0"))
    if partial:
        note(f"PARTIAL: {partial}.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Agence Emploi Jeunes (Côte d'Ivoire) — the public employment agency's offer list, page after page against its own total; no offer page, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every offer of the list, 12 a page, as the site orders them")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
