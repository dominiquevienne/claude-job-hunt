#!/usr/bin/env python3
"""KarirJakarta (`karir.jakarta.go.id`): the job portal of the DKI Jakarta provincial government, the
public service of Indonesia's capital. Issue #2538.

  karir_jakarta.py list [--query "akuntansi"] [--pages 5] [--limit N]

**OFF BY DEFAULT.** The site's terms forbid robots in writing (`shared/boards/karir-jakarta.md`, `REFUSED`):
the script stops before any request, and `checked_run.py` answers «off», until the user writes
`boards.karir-jakarta.terms_acknowledged: true`. The adapter was written from one reading of a few pages,
under the owner's decision of 2026-12-14 (Q56): the root, the terms, `/jobs`, one batch and one advert.

THE ROUTE is the list's own «Muat Lebih Banyak» (load more) button:
1. `GET /jobs`: 18 cards, newest first, and the button's cursor `data-page="1" data-id="3953"`.
2. `GET /loadmore?page=<page>&id=<id>`: the next 18 cards, and a hidden `#get-id-page` with the next
   `data-id` (3931 after 3953 on 2026-12-20). As in the page's own script, the page number goes up only
   when that id is 0. A batch with no card ends the walk.

A card gives the title, the employer, the kind of contract («Full Time», «Part Time», «Kontraktual»,
«Magang» — an internship) and the address. **It gives no date**: the date is on the advert's own page,
which is not opened. On the 36 cards read on 2026-12-20, the place was always «Indonesia» and the pay
always «Competitive», so neither is emitted. Newest first is read from the slugs that carry a Unix time.

`robots.txt` is `User-Agent: *` / `Allow: *`; its `Sitemap:` names another host (the Jobpilot theme's
demo) and is not followed.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

import _adverts
import _refusal
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "karir.jakarta.go.id"
SOURCE = "karir-jakarta"
FIRST = f"https://{HOST}/jobs"
PAGES = 5
CARD = re.compile(r'(?s)<a href="https://karir\.jakarta\.go\.id/job/([a-z0-9][a-z0-9-]{0,200})"\s+'
                  r'class="tw-h-full card[^"]*">(.*?)</a>')
TITLE = re.compile(r'(?s)tw-text-lg tw-font-medium">(.*?)</span>')
EMPLOYER = re.compile(r'(?s)tw-card-title">(.*?)</span>')
KIND = re.compile(r'(?s)tw-rounded-\[3px\]">(.*?)</span>')
BUTTON = re.compile(r'<button id="load-more-button" data-page="(\d+)" data-id="\s*(\d+)\s*"')
NEXT = re.compile(r'<button id="get-id-page" data-page="(\d+)"\s+data-id="\s*(\d+)\s*"')
INTERNSHIP = "Magang"

REFUSED = {"board": "karir-jakarta", "host": "karir.jakarta.go.id", "by": "terms", "clause": "03. Users",
           "says": "Using automated computer code, program processes, robots, net crawlers, spiders, data processors, "
                   "trawlers or alternative screen scraping computer code, processes, programs or systems",
           "at": "https://karir.jakarta.go.id/terms-condition", "read": "2026-12-20"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="id-ID")


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def more_url(page, ident):
    return f"https://{HOST}/loadmore?page={page}&id={ident}"


def cards(body):
    """`[row]` of the cards in a page or a batch; a card without a title is `None`, so it is counted."""
    out = []
    for slug, block in CARD.findall(body):
        title = text(TITLE.search(block).group(1)) if TITLE.search(block) else ""
        if not title:
            out.append(None)
            continue
        kinds = [text(k) for k in KIND.findall(block)]
        kind = next((k for k in kinds if k and k != "Baru"), None)
        emp = EMPLOYER.search(block)
        out.append({"source": SOURCE, "country": "ID", "ledger_id": f"{SOURCE}:{slug}", "id": slug,
                    "url": f"https://{HOST}/job/{slug}", "title": title,
                    "employer": (text(emp.group(1)) or None) if emp else None, "region": None,
                    "posted": None, "closes": None, "employment_type": kind, "training": kind == INTERNSHIP})
    return out


def cursor(body, first):
    """`(page, id)` of the next batch, or `None` when the page does not say it."""
    m = (BUTTON if first else NEXT).search(body)
    return (int(m.group(1)), int(m.group(2))) if m else None


def cmd_list(a, get=None):
    _refusal.stop(REFUSED)          # before any request, the rules file's included
    get = get or READER.get
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, body = get(FIRST)
    found = cards(body) if code == 200 else []
    if not found:
        READER.die(f"{FIRST}: HTTP {code}, no job card read -- a misreading, not an empty board.")
    seen = set()
    n = dict.fromkeys(("pages", "cards", "broken", "repeated", "asked", "emitted"), 0)
    at = cursor(body, True)
    stop = "the page cap"
    while True:
        n["pages"] += 1
        for r in found:
            n["cards"] += 1
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if not _adverts.wanted(f"{r['title']} {r['employer'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if n["pages"] >= a.pages:
            break
        if at is None:
            n["broken"] += 1
            stop = f"page {n['pages']}, whose next batch is not said"
            break
        page, ident = at
        code, body = get(more_url(page, ident))
        if code != 200:
            n["broken"] += 1
            stop = f"batch {n['pages'] + 1}, HTTP {code}"
            break
        found = cards(body)
        if not found:
            stop = f"batch {n['pages'] + 1}, which holds no card: the end of the list"
            break
        nxt = cursor(body, False)
        at = None if nxt is None else ((page + 1, ident) if nxt[1] == 0 else (page, nxt[1]))
    READER.note(f"{n['pages']} page(s) of 18 read, {n['cards']} card(s); stopped at {stop}; set aside: "
                f"{n['repeated']} met twice"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) or batch(es) that do not read; **{n['emitted']} advert(s) emitted**, "
                  f"undated: the date is on each advert's page, which is not opened.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="KarirJakarta (karir.jakarta.go.id), Jakarta's public job portal: the newest "
                                            "cards of its list. OFF until boards.karir-jakarta.terms_acknowledged: true.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the newest adverts of the list")
    s.add_argument("--query", action="append", default=[],
                   help="emit only adverts whose title or employer carries these words; may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of 18 ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
