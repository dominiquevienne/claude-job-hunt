#!/usr/bin/env python3
"""Mediacongo (`www.mediacongo.net`), job adverts (DR Congo): `emplois.html` and the pages its
pager writes, `emploi-societe-*` rows only.

  mediacongo.py list [--limit N]

THE RULES (#1993): `*` allows the root, `emplois.html`, the pager and the adverts (token
`claude-user`); every URL is guarded with `agents=("claude-user",)`. **Never `appels.html`**
(calls for tenders) nor the classifieds: only `emploi-societe-<id>_<org>_<title>.html` rows of
the job table are read.

THE ROUTE

`emplois.html`, then `emplois-search--tri-offres_recentes-page-N.html` as the pages write it
(1–3 on 2026-12-09), until a page adds no new id. Each row of the table gives the title, the
reference «OEM<id>», the organisation, the place and «Publiée» (DD.MM.YYYY).

**HTML comments are removed before reading.** On 2026-12-09 the first page carried a pinned
advert (id 34626, a 2025 posting) inside `<!--- ici---- … --- end ici--->`: commented out,
not shown, and so not read.

DATES: the advert page states only «Publiée le DD/MM/YYYY» (checked on the oldest row,
2026-12-09); no deadline is written, so the record carries `posted` only, an advert posted more than
`--max-age` days ago (60 by default) is counted apart and not emitted, and the run line
prints the newest id and the oldest and newest posting days.

CONSULTANCIES: many adverts are consultancies («Consultant individuel chargé de…»). They are
emitted, and `kind` says what the title says: `consultancy` when the title names a consultant
or a consultancy, else null. 2 s between requests.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.mediacongo.net"
BASE = f"https://{HOST}"
FIRST = "/emplois.html"
PAGE = "/emplois-search--tri-offres_recentes-page-{}.html"
ROW = re.compile(r"<tr>\s*<td class=\"tdclas[^\"]*\">(.*?)</tr>", re.S)
TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
LINK = re.compile(r'href="(emploi-societe-(\d+)_[^"]+\.html)"')
CONSULT = re.compile(r"\bconsult(?:ant|ante|ants|antes|ance|ancy|ing)\b", re.I)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "ref", "url", "title", "employer", "place", "posted", "kind")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mediacongo] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "fr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def uncomment(page):
    return re.sub(r"<!--.*?-->", "", page, flags=re.S)


def rows(page):
    out = []
    for row in ROW.findall(uncomment(page)):
        link = LINK.search(row)
        cells = TD.findall("<td>" + row) if link else []
        if len(cells) < 5:
            continue
        title_cell = cells[1]
        ref = re.search(r'class="format_id_emploi">\s*([^<]+)<', title_cell)
        title = text(re.sub(r'<strong class="format_id_emploi">.*?</strong>', "", title_cell, flags=re.S))
        d = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", cells[4])
        out.append({"source": "mediacongo", "country": "CD", "ledger_id": f"mediacongo:{link.group(2)}", "id": link.group(2),
                    "ref": text(ref.group(1)) if ref else None, "url": f"{BASE}/{link.group(1)}", "title": title or None,
                    "employer": text(cells[2]) or None, "place": text(cells[3]) or None,
                    "posted": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else None,
                    "kind": "consultancy" if CONSULT.search(title) else None})
    return out


def set_aside(page):
    """(ids of job links inside an HTML comment, job rows too short to read) — counted, never emitted."""
    shown = uncomment(page)
    pinned = {m.group(2) for c in re.findall(r"<!--.*?-->", page, flags=re.S) for m in LINK.finditer(c)}
    short = sum(1 for row in ROW.findall(shown) if LINK.search(row) and len(TD.findall("<td>" + row)) < 5)
    return pinned, short


def pages_named(page):
    return {int(n) for n in re.findall(r'href="emplois-search--tri-offres_recentes-page-(\d+)\.html"', uncomment(page))}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    seen, emitted, consult, unread, dates = set(), 0, 0, [], []
    today, old = today or datetime.date.today(), 0
    pinned, short = set(), 0
    n_pages, last, n = 0, 1, 1
    while True:
        path = FIRST if n == 1 else PAGE.format(n)
        url = BASE + path
        code, page = get(url)
        got = rows(page) if code == 200 else []
        if code != 200 or (n == 1 and not got):
            if n == 1:
                die(f"{url}: HTTP {code}, no job row — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code} — not read, named here")
            break
        n_pages += 1
        p_ids, p_short = set_aside(page)
        pinned |= p_ids
        short += p_short
        new = [r for r in got if r["id"] not in seen]
        for rec in new:
            seen.add(rec["id"])
            if rec["posted"]:
                dates.append(rec["posted"])
                if (today - datetime.date.fromisoformat(rec["posted"])).days > a.max_age:
                    old += 1
                    continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            consult += rec["kind"] == "consultancy"
        last = max([last] + list(pages_named(page)))
        # the pager's «page-1» is emplois.html again: the walk goes on from page 2
        n += 1
        if (not new and n_pages > 1) or n > last:
            break
    newest = max(seen, key=int) if seen else None
    note(f"{n_pages} page(s) read, {len(unread)} unread; {len(seen)} distinct advert(s), newest id {newest}, posted "
         f"{min(dates) if dates else '?'} → {max(dates) if dates else '?'}; {consult} titled as a consultancy (emitted, `kind`); "
         f"set aside: {old} posted more than {a.max_age} days ago, {len(pinned - seen)} advert(s) pinned inside an HTML comment (not shown, not read), {short} job row(s) "
         f"with fewer than 5 cells; **{emitted} emitted**. Tenders and classifieds are never asked; no deadline is written.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Mediacongo: the job table of emplois.html and its pager.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk emplois.html and the pages it writes")
    s_.add_argument("--max-age", type=int, default=60, help="the board writes no close date: adverts posted more than N days ago are counted, not emitted (60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
