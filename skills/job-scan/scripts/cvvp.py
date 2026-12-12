#!/usr/bin/env python3
"""CVVP (`cvvp.nva.gov.lv`) — the CV and vacancy portal of Latvia's State Employment Agency (NVA), read through the data view its own vacancy grid asks, offset after offset, until a page comes back empty.

  cvvp.py list [--limit N] [--max-pages N]

THE RULES: `User-agent: *` `Allow: /`; `ClaudeBot` and two dozen other named crawlers are
refused, `Claude-User` is not named — so the declared client reads under `*` (07.09). The
file also carries `Content-Signal: search=yes,ai-train=no,use=reference`: nothing read here
trains anything; the run lists vacancies for one user.

THE DATA: the portal is an AngularJS shell; its vacancy grid (`PubVakListCtrl`, view
`pub_vakance_list`) asks `/data/pub_vakance_list?offset=O&limit=L` and receives a JSON list
of rows. The grid states no total and the API returns none: the walk reads 100 a page (500 is refused with a 400) until
a page brings fewer than asked or nothing new.

THE RECORD: id, address (`/#/pub/vakances/<id>` — never opened), title (the profession),
vacancy number, employer, posted (`publicesanas_laiks`), until (`aktuala_lidz`), pay as
printed (`alga_no_lidz`), and `place` — **the parts of `vieta` that carry no digit and no
street word**: «Raiņa iela 3, Sigulda, Siguldas nov.» leaves as «Sigulda, Siguldas nov.»;
and an address can name a property before its place, so **the place starts at the parish
(`pag.`), else at the town just before the municipality (`nov.`), else it is the last part
alone, and it ends at the municipality** («Rūja, Jeri, Jeru pag., Valmieras nov.» → «Jeru
pag., Valmieras nov.»; «Kļavulapas, Mārupe, Mārupes nov.» → «Mārupe, Mārupes nov.»).
The street, the house and the farm never leave. Requests go through `_gated` (#1607); two seconds
between requests.

Measured for #1792, 2026-12-08 16:30–16:40 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "cvvp.nva.gov.lv"
BASE = "https://cvvp.nva.gov.lv"
DATA = BASE + "/data/pub_vakance_list?offset={offset}&limit={limit}"
PAGE_SIZE = 100  # the view answers 400 to limit=500 (2026-12-08); 100 is served
MAX_PAGES = 300
STREET = re.compile(r"\d|\b(?:iela|gatve|prospekts|bulvāris|ceļš|laukums|šoseja|krastmala|aleja|līnija)\b", re.I)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cvvp] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except ValueError:
        return 200, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def place_of(vieta):
    """The parts of the place with no digit and no street word — never the street or the house."""
    parts = [p.strip() for p in (vieta or "").split(",")]
    parts = [p for p in parts if p and not STREET.search(p)]
    if not parts:
        return None
    # an address can name a property before its place («Rūja, Jeri, Jeru pag., Valmieras nov.»,
    # «Kļavulapas, Mārupe, Mārupes nov.»): a farm or a building cannot be told from a village, so the
    # place starts at the parish (`pag.`), else at the town just before the municipality (`nov.`), else
    # it is the last part alone — and it ends at the municipality
    parish = next((i for i, p in enumerate(parts) if p.endswith("pag.")), None)
    county = next((i for i, p in enumerate(parts) if p.endswith("nov.")), None)
    start = parish if parish is not None else (max(0, county - 1) if county is not None else len(parts) - 1)
    end = county + 1 if county is not None and county >= start else len(parts)
    return ", ".join(parts[start:end])


def record(row):
    return {
        "source": "cvvp", "country": "LV", "ledger_id": f"cvvp:{row['id']}", "id": str(row["id"]),
        "url": f"{BASE}/#/pub/vakances/{row['id']}",
        "title": row.get("kla_profesija_nosaukums"),
        "number": row.get("vakances_nr"),
        "employer": row.get("uzn_uznemums_nosaukums"),
        "posted": (row.get("publicesanas_laiks") or "")[:10] or None,
        "until": row.get("aktuala_lidz"),
        "pay": row.get("alga_no_lidz"),
        "place": place_of(row.get("vieta")),
    }


def cmd_list(a):
    kept, seen, page, repeats = [], set(), 0, 0
    while page < a.max_pages:
        url = DATA.format(offset=page * PAGE_SIZE, limit=PAGE_SIZE)
        page += 1
        code, data = get(url)
        if code != 200 or not isinstance(data, list):
            die(f"{url}: HTTP {code}, not a list — the view changed shape or refused.",
                EXIT_PARTIAL if kept else EXIT_BROKEN)
        new = 0
        for row in data:
            if not isinstance(row, dict) or "id" not in row:
                continue
            if row["id"] in seen:
                repeats += 1
                continue
            seen.add(row["id"])
            kept.append(record(row))
            new += 1
        if not new or len(data) < PAGE_SIZE:
            break
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    whole = page < a.max_pages or not new
    note(f"the vacancy view, {page} page(s) of {PAGE_SIZE}: **{len(kept)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + ("" if whole else f" — **stopped at --max-pages {a.max_pages}**, the view may hold more") + ".")
    note("the view states no total — nothing to compare" + ("; a zero here has no witness." if not kept else "."))   # #2366
    if not kept and page == 1 and data == []:
        note(stated_zero("the view answers an empty list"))   # #2366


def main():
    p = argparse.ArgumentParser(description="CVVP (Latvia, NVA) — the State Employment Agency's vacancy view, walked to its end; no vacancy page, no street address.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy, 100 a page")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
