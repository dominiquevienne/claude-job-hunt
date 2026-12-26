#!/usr/bin/env python3
"""Azdarar (`azdarar.am`, Armenia): the State's official site of public notices, run by the Ministry of Justice --
read here for the vacancies it files under «Աշխատանքի վերաբերյալ հայտարարություններ» (employment notices). Issue #2660.

  azdarar_am.py list [--query "իրավաբան"] [--pages 10] [--limit N]

WHY THIS HOST: the Civil Service Office (`cso.gov.am`), where the issue began, timed out to our client on 2026-12-21
and 2026-12-26. Azdarar carries the State's vacancy notices too, as two of its notice types:

  87  Պետական ծառայության թափուր պաշտոններ       (state service vacancies)   6 notices on 2026-12-26
  95  Քաղաքացիական ծառայության թափուր պաշտոններ   (civil service vacancies)   1 notice, dated 2025-04-18

Only those two are read (pilot, 2026-12-26). The other types of the employment branch (community service, the
prosecutor's office, tax, customs, rescue, corrections, State-owned companies...) are NOT read, and every run says
how many were left out.

THE ROUTE: `/hy/public-announcement/search/` is a GET form. Its tree of notice types links each type's own results
page (`search-result/?query=&announcement_type%5B%5D=<N>`): that link is READ from the page, never composed. A
results page is a table of 5 rows -- publisher, title, excerpt, attachments, date -- each row carrying the address
of its notice (`/hy/public-announcement/view/<uuid>`). The pager's «Հաջորդ» (next) link is followed only when it
names the same type and the page after the current one. The list states no total: a run says what it read, not
a ratio.

THE RECORD: the notice's id (its uuid) and address, the title AS PRINTED (the table cuts long ones and ends them
with «...»: the dots are dropped and the tag «title cut by the list» says so), the publisher as employer, the day
it was posted (the table prints Yerevan time, UTC+4, no summer time since 2012), the notice type as a tag, country
AM. The excerpt is cut too, and is not emitted. Never read:
a notice's own page, the sign-in (`/hy/login/`), the personal notices, the archive host.

Terms: none found (2026-12-26): the root links no terms page, its one legal entry («Անձնական տվյալների մշակում»)
points to a telephone number, and a web search found none on the domain. `robots.txt` is `Allow: /`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re

import _adverts
from _adverts import text

HOST = "azdarar.am"
SOURCE = "azdarar-am"
SEARCH = f"https://{HOST}/hy/public-announcement/search/"
TYPES = {"87": "Պետական ծառայության թափուր պաշտոններ", "95": "Քաղաքացիական ծառայության թափուր պաշտոններ"}
BRANCH = "Աշխատանքի վերաբերյալ հայտարարություններ"
YEREVAN = datetime.timezone(datetime.timedelta(hours=4))
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"

LEAF = re.compile(r'<a href="(https://azdarar\.am/hy/public-announcement/search-result/\?query=&(?:amp;)?'
                  r'announcement_type%5B%5D=(\d{1,4}))"[^>]{0,120}><span class="tree-view__text">([^<]{1,300})</span>')
GROUP = re.compile(r'<span class="tree-view__text">([^<]{1,300})</span></span>')
ROW = re.compile(r'(?s)<tr class="list__result-table-drow[^"]{0,80}" data-href="(https://azdarar\.am/hy/'
                 r'public-announcement/view/(' + UUID + r'))">(.*?)</tr>')
CELL = re.compile(r'(?s)<span class="list__result-table-content dib[ a-z-]{0,40}">(.*?)</span>')
WHEN = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4}) (\d{2}):(\d{2}):(\d{2})$")
NEXT = re.compile(r'<a\s+href="(https://azdarar\.am/hy/public-announcement/search-result\?announcement_type%5B0%5D='
                  r'(\d{1,4})&amp;page=(\d{1,4}))"[^>]{0,120}>\s*Հաջորդ\s*</a>')
CUT = "..."
TITLE_CUT = "title cut by the list"

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="hy-AM")


def leaves(page):
    """`{type: (results address, name)}` of the employment branch, and the number of its other types."""
    found, other, inside = {}, 0, False
    for m in re.finditer(GROUP.pattern + "|" + LEAF.pattern, page):
        if m.group(1) is not None:                      # a branch header
            inside = html.unescape(m.group(1)).strip() == BRANCH
            continue
        if not inside:
            continue
        kind = m.group(3)
        if kind in TYPES:
            found[kind] = (html.unescape(m.group(2)), html.unescape(m.group(4)).strip())
        else:
            other += 1
    return found, other


def cell(s):
    return text(html.unescape(re.sub(r"<br\s*/?>", " ", s)))


def rows(page, kind):
    """`[row]` of one results page; a row that does not read is `None`."""
    out = []
    for url, ident, body in ROW.findall(page):
        cells = [cell(c) for c in CELL.findall(body)]
        when = WHEN.match(cells[4]) if len(cells) == 5 else None       # publisher, title, excerpt, attachments, date
        if not when or not cells[1]:
            out.append(None)
            continue
        d, mo, y, h, mi, s = (int(g) for g in when.groups())
        try:
            at = datetime.datetime(y, mo, d, h, mi, s, tzinfo=YEREVAN)
        except ValueError:
            out.append(None)
            continue
        title = cells[1]
        cut = title.endswith(CUT)
        out.append({"source": SOURCE, "country": "AM", "id": ident, "ledger_id": f"{SOURCE}:{ident}", "url": url,
                    "title": title[:-len(CUT)].rstrip() if cut else title, "employer": cells[0] or None,
                    "posted": at.date().isoformat(), "tags": [TYPES[kind]] + ([TITLE_CUT] if cut else [])})
    return out


def next_page(page, kind, current):
    """The «Հաջորդ» address when it names `kind` and `current + 1`, else `None`."""
    m = NEXT.search(page)
    if not m or m.group(2) != kind or int(m.group(3)) != current + 1:
        return None
    return html.unescape(m.group(1))


def cmd_list(a, get=None):
    get = get or READER.get
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, page = get(SEARCH)
    found, other = leaves(page) if code == 200 else ({}, 0)
    if not found:
        READER.die(f"{SEARCH}: HTTP {code}, neither notice type 87 nor 95 found in the employment branch -- a "
                   f"misreading, not an empty board.")
    n = dict.fromkeys(("pages", "rows", "broken", "repeated", "asked", "emitted"), 0)
    per, stops, seen = {}, [], set()
    for kind in TYPES:
        if kind not in found:
            n["broken"] += 1
            stops.append(f"type {kind}: not linked by the search page")
            continue
        url, current, per[kind] = found[kind][0], 1, 0
        while url:
            code, page = get(url)
            got = rows(page, kind) if code == 200 else []
            n["pages"] += 1
            if code != 200:
                n["broken"] += 1
                stops.append(f"type {kind} page {current}: HTTP {code}")
                break
            for r in got:
                n["rows"] += 1
                if r is None:
                    n["broken"] += 1
                    continue
                per[kind] += 1
                if r["id"] in seen:
                    n["repeated"] += 1
                    continue
                seen.add(r["id"])
                if not _adverts.wanted(" ".join(filter(None, (r["title"], r["employer"]))), a.query):
                    n["asked"] += 1
                    continue
                if a.limit and n["emitted"] >= a.limit:
                    continue
                n["emitted"] += 1
                _adverts.emit(r)
            url = next_page(page, kind, current)
            if url and current >= a.pages:
                stops.append(f"type {kind}: --pages {a.pages} reached (the pager names page {current + 1})")
                break
            current += 1
    READER.note(f"{n['pages']} page(s) read; " + ", ".join(f"type {k}: {v} notice(s)" for k, v in per.items())
                + f"; {n['repeated']} met twice" + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} row(s) or page(s) that do not read; **{n['emitted']} notice(s) emitted**. "
                + f"The list states no total. {other} other type(s) of the employment branch are NOT read."
                + ("" if not stops else " Stopped: " + "; ".join(stops) + "."))
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Azdarar (azdarar.am), Armenia's official public notices: the state and "
                                            "civil service vacancies.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the notices of types 87 and 95")
    s.add_argument("--query", action="append", default=[],
                   help="emit only notices whose title or publisher carries these words; may be repeated")
    s.add_argument("--pages", type=int, default=10, help="read at most N pages per type (10)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
