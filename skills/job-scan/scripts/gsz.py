#!/usr/bin/env python3
"""ГСЗ, gsz.gov.by — Belarus's public employment portal (the national vacancy bank), read on its server-rendered search, 50 rows a page: a declared sample by default, the whole walk only when asked.

  gsz.py list [--limit N] [--max-pages N] [--all]

NOT THE HEADHUNTER NETWORK: the owner excluded the HeadHunter network on 14.09 by its
hosts (`hh.md`: `rabota.by`, `hh.ru`…). This host is the State's own portal; it is not
among them, and its pages name no `hh.ru` host.

THE LIST: `/registration/vacancy-search/?paginate_by=50&page=N` — the page's own
«Отображать на странице: 10 20 50». Each row (`div.job-block v2`) gives the title and
its address `/registration/vacancy/<uuid>/`, the pay as printed, the profession used
for search (when the row carries it), the employer, the rate («Ставка»), the number of
positions («Количество рабочих мест»), the education and the workplace address.

A SAMPLE BY DEFAULT: on 2026-12-08 the pager named **1 629 pages of 50** (≤ 81 450
rows); the whole walk is about 1 629 requests, near an hour at two seconds apart. The
default reads `--max-pages` (4: 200 rows) and **says it is a sample**; `--all` walks to
the last page the pager names. No total is ever rebuilt from a sample.

THE WITNESS: the bare search page (not the `paginate_by=50` view the walk asks)
states «Количество заявленных вакансий: 124833» (2026-12-08). It
is NOT the number of rows: the pager gives at most 81 450, and 186 positions were
stated on one page of 50 rows — neither adds up to it. The run prints the stated figure
beside what it read and compares nothing it cannot explain.

THE RECORD: id (the uuid), address, title, pay, profession, employer, rate, positions,
education, and `place` — **the workplace address cut to its region, district and
locality** (обл., р-н, г., аг., д. …): the street and the house number are never
emitted. **No advert page is opened** — it carries the contact block. Rules (1 627 B):
`*` `Allow: /`, the search open, certain; `/registration/vacancy-search/print-chosen/`
and the resume search are refused and never asked. Requests go through `_gated`
(#1607). Two seconds between requests.

Measured for #1776, 2026-12-08 15:02–15:04 UTC.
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

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "gsz.gov.by"
BASE = "https://gsz.gov.by"
LIST = BASE + "/registration/vacancy-search/?paginate_by={n}&page={page}"
PAGE_SIZE = 50
SAMPLE_PAGES = 4
ROW = re.compile(r'<div class="job-block v2')
TITLE = re.compile(r'<a href="/registration/vacancy/([0-9a-f-]{36})/"[^>]*>(.*?)</a>', re.S)
SALARY = re.compile(r'<span class="salary">(.*?)</span>', re.S)
PROFESSION = re.compile(r'title="Профессия/Должность для поиска">.*?</span>\s*<span>(.*?)</span>', re.S)
EMPLOYER = re.compile(r'href="/directory/business-entity/\d+/detail/public/">(.*?)</a>', re.S)
RATE = re.compile(r"Ставка:\s*([\d.,]+)")
PLACES = re.compile(r"Количество рабочих мест:\s*(\d+)")
EDUCATION = re.compile(r'fa-graduation-cap"></span>\s*<span>(.*?)</span>', re.S)
ADDRESS = re.compile(r'<span class="address">(.*?)</span>', re.S)
STATED = re.compile(r"Количество заявленных вакансий:\s*(\d+)")
PAGES = re.compile(r'vacancy-search/\?paginate_by=\d+&(?:amp;)?page=(\d+)')
# the parts of an address that name a place; «д.» is a village only when no digit follows (else a house)
LOCALITY = re.compile(r"^(?:обл\.|р-н|г\.|г\.п\.|аг\.|п\.|пос\.|рп\.|с/с|д\.(?!\s*\d))")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gsz] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def place_of(address):
    """Region, district and locality only — the street and the house number never leave."""
    parts = [p.strip() for p in (text(address) or "").split(",")]
    return ", ".join(p for p in parts if LOCALITY.match(p)) or None


def rows(body):
    out = []
    starts = [m.start() for m in ROW.finditer(body or "")] + [len(body or "")]
    for a, b in zip(starts, starts[1:]):
        blk = body[a:b]
        t = TITLE.search(blk)
        if not t:
            continue
        g = lambda rx: rx.search(blk)
        sal, prof, emp, rate, places, edu, addr = (g(SALARY), g(PROFESSION), g(EMPLOYER), g(RATE),
                                                   g(PLACES), g(EDUCATION), g(ADDRESS))
        out.append({
            "source": "gsz", "country": "BY", "ledger_id": f"gsz:{t.group(1)}", "id": t.group(1),
            "url": f"{BASE}/registration/vacancy/{t.group(1)}/",
            "title": text(t.group(2)),
            "pay": text(sal.group(1)) if sal else None,
            "profession": text(prof.group(1)) if prof else None,
            "employer": text(emp.group(1)) if emp else None,
            "rate": rate.group(1) if rate else None,
            "positions": int(places.group(1)) if places else None,
            "education": text(edu.group(1)) if edu else None,
            "place": place_of(addr.group(1)) if addr else None,
        })
    return out


def cmd_list(a):
    cap = 10 ** 6 if a.all else a.max_pages
    kept, seen, page, last, repeats, stated = [], set(), 0, 1, 0, None
    while page < cap:
        page += 1
        url = LIST.format(n=PAGE_SIZE, page=page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if kept else EXIT_BROKEN)
        found = rows(body)
        if page == 1:
            if not found and 'id="paginate_by_select"' not in (body or ""):
                die(f"{url}: HTTP 200 and no vacancy search — the page changed shape.", EXIT_PARTIAL)
            s = STATED.search(body or "")
            stated = int(s.group(1)) if s else None
        last = max([last] + [int(n) for n in PAGES.findall(body or "")])
        new = 0
        for r in found:
            if r["id"] in seen:
                repeats += 1
                continue
            seen.add(r["id"])
            kept.append(r)
            new += 1
        if not new or page >= last:
            break
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    whole = page >= last
    note(f"the vacancy search, {page} page(s) of {PAGE_SIZE} read of {last} the pager names: "
         f"**{len(kept)} distinct vacancy row(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + ("" if whole else f" — **A SAMPLE**: the first {page} page(s); `--all` walks to page {last}") + ".")
    if stated == 0 and not kept:
        note(stated_zero("the page states «Количество заявленных вакансий: 0»"))   # #2366
    if stated is not None:
        note(f"the page states «Количество заявленных вакансий: {stated}» — not a row count (the pager names at most "
             f"{last * PAGE_SIZE} rows); printed beside the run, compared with nothing.")
    elif not kept:
        note("the page stated no figure and carried no row — a zero here has no witness.")   # #2366
    else:
        note("this view (`paginate_by=50`) states no figure — the bare search page carries it; nothing to compare.")


def main():
    p = argparse.ArgumentParser(description="ГСЗ gsz.gov.by (Belarus) — the public employment portal's vacancy search, a declared sample by default; no advert page, no contact, no street address.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancy search, 50 a page")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=SAMPLE_PAGES)
    s_.add_argument("--all", action="store_true", help="walk to the last page the pager names (about an hour)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
