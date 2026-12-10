#!/usr/bin/env python3
"""VisiDarbi (`www.visidarbi.lv`, Latvia): an AGGREGATOR's list, read from its cards, a
declared sample by default and every page under `--full`; the sources it aggregates are named
from the page's own «Avots» filter.

  visidarbi.py list [--max-pages N] [--full] [--limit N]

THE ROUTE (#1977, pilot's ruling 2026-12-09: navigation, the DYPA class)

`/darba-sludinajumi/kur:latvija` (linked from the home page) is server-rendered, about 17
cards a page. Its pager writes `<a href="#" data-page="N">` with no `href`; the page's own
`front_search_js` turns a click into a full-page navigation to
`Routing.generate("front_search_location.lv", {slug, page})`, and the route table the page loads
(`/js/routing`) gives `front_search_location.lv` = `/darba-sludinajumi/kur:{slug}`, the page
going as a query: `?page=N`. The response is the same complete page, with no header borrowed.
The adapter asks `?page=N` only for N the page itself writes as `data-page` (checked on page 1),
up to the «Pēdējā» (last) number.

THE COUNT AND ITS SOURCES

The page states «Atrastas N vakances» (11 499 on 2026-12-09 16:5xZ) and its «Avots» filter
attributes them to sources, with a count each: VisiDarbi.lv 157, NVA.gov.lv 3 784, SS.com
3 659, CV.lv 1 804, Prakse.lv 1 737, and four smaller — summing exactly to the stated count.
**An aggregated card names its source** — `<span class="source">avots: cv.lv</span>` — and the
record carries it as `aggregated_from`; VisiDarbi's own and premium cards carry none (null).
The source's own id is written nowhere (not on the card, not on the advert page, whose
application is a modal on VisiDarbi itself), so **no `same_as`** is emitted. The run line prints
the page's «Avots» attribution and the `aggregated_from` counts actually read. **Nothing is deduplicated across sources**: an advert another board also lists
is emitted here as VisiDarbi shows it, and the run says so. Within a walk, an advert met twice
(the premium cards repeat across pages) is emitted once and the repeats are counted.

THE SAMPLE

**The list shows VisiDarbi's own adverts first**: on 2026-12-09 the first 10 pages held 140 of its own
157 and no aggregated card, which first appears deeper. A sample is therefore NOT representative of
the stated count, and the run line says so whenever the sample holds no aggregated card.

**The host asks a `Crawl-delay` of 10 s** (read by `_robots`, honoured by `_pace`; measured
2026-12-09: the 10-page sample took 91 s), so 822 pages are about 2 h 20 min. The default reads
`SAMPLE_PAGES` (10) and says it is a sample; `--full` reads them all (as `quebecemploi.py`), and
the run line states the time from the spacing actually in force.

**Some list pages render empty.** A `--full` walk (2026-12-09, 16:58Z on, interrupted at page
546 at 18:29Z) met 57 pages that answer 200 with the site's shell and no card: first page 358,
denser the deeper it goes (all of 543–546). It is deterministic, not a reaction to our pace:
page 403, re-read alone at 18:49Z, was empty again, and page 404 held 12 cards. Each such page is
named as unread and the run exits partial (6); the walk goes on to the next page.

THE RECORD — FROM THE CARD

Id (the trailing token of `/darba-sludinajums/<slug>/<id>`), title, company, place, salary as
shown, «added» as shown (relative: «pirms 1 dienas»), and the deadline «Termiņš DD.MM». The
deadline writes no year: it is taken in the run's year, or the next one when that date is
more than 31 days past (a January deadline read in December). **An advert past its deadline is
not emitted.** Only `KEEP` leaves (#75). The host's `Crawl-delay` (10 s) over our own 2 s.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.visidarbi.lv"
BASE = f"https://{HOST}"
LIST = f"{BASE}/darba-sludinajumi/kur:latvija"
SAMPLE_PAGES = 10
STATED = re.compile(r'Atrastas\s*<i class="number">\s*([\d\s ]+)</i>\s*vakances')
PAGE_LINK = re.compile(r'data-page="(\d+)"')
LAST = re.compile(r'data-page="(\d+)"[^>]*>\s*Pēdējā')
ITEM = re.compile(r'<div class="item(?: [^"]*)?">(.*?)(?=<div class="item(?: [^"]*)?">|</main>|\Z)', re.S)
TITLE = re.compile(r'<h3>\s*<a\b[^>]*?href="(?:https://www\.visidarbi\.lv)?(/darba-sludinajums/[^"/]+/([0-9a-z]+))"[^>]*>(.*?)</a>', re.S)
CARD_SOURCE = re.compile(r'<span class="source">\s*avots:\s*([^<]+?)\s*</span>')
LI = re.compile(r'<li class="(location|added|salary|company|duedate)">(.*?)</li>', re.S)
SOURCES = re.compile(r'<div class="filter-category filter-\d+ filter-source">(.*?)</ul>', re.S)
SOURCE = re.compile(r'title="([^"]+)">\s*<span>[^<]*</span>\s*<div class="pull-right">\s*<i class="badge">([\d\s ]+)</i>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location",
        "salary_as_shown", "added_as_shown", "closes", "aggregated_from")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "visidarbi", "host": "www.visidarbi.lv", "by": "terms", "clause": "the paragraph on the database, before § 2.6",
           "says": "Lietotājs nav tiesīgs izveidot nekādus Datubāzes izrakstus vai kopijas vai izmantot to jebkādiem citiem "
                   "nolūkiem, tajā skaitā, bet ne tikai, izmantojot jebkādas datorprogrammas (lietotnes, šifrus, "
                   "komandrindu pieprasījumus utt.).",
           "means": "users may not make any extract or copy of the database, nor use it for any other purpose, by any "
                   "computer program (applications, ciphers, command-line requests and so on) among other means",
           "at": "https://www.visidarbi.lv/dokuments/lietosanas-noteikumi-un-privatuma-politika", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[visidarbi] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "lv,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def num(s):
    return int(re.sub(r"\D", "", s))


def deadline(s, today):
    m = re.search(r"(\d{1,2})\.(\d{1,2})", s or "")
    if not m:
        return None
    try:
        d = datetime.date(today.year, int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None
    if d < today - datetime.timedelta(days=31):
        try:
            d = d.replace(year=today.year + 1)
        except ValueError:
            return None
    return d


def cards(page, today, missed=None):
    """The cards' records; a card whose title does not read is counted in `missed`, never silent."""
    out = []
    for block in ITEM.findall(page):
        t = TITLE.search(block)
        if not t:
            if missed is not None:
                missed.append(1)
            continue
        li = {k: text(v) for k, v in LI.findall(block)}
        d = deadline(li.get("duedate"), today)
        out.append({"source": "visidarbi", "country": "LV", "ledger_id": f"visidarbi:{t.group(2)}", "id": t.group(2),
                    "url": BASE + t.group(1), "title": text(t.group(3)) or None,
                    "employer": li.get("company") or None, "location": li.get("location") or None,
                    "salary_as_shown": li.get("salary") or None, "added_as_shown": li.get("added") or None,
                    "closes": d.isoformat() if d else None,
                    "aggregated_from": text(CARD_SOURCE.search(block).group(1)) if CARD_SOURCE.search(block) else None})
    return out


def sources(page):
    m = SOURCES.search(page)
    return [(name, num(n)) for name, n in SOURCE.findall(m.group(1))] if m else []


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    code, page = get(LIST)
    st = STATED.search(page) if code == 200 else None
    if not st or not cards(page, today):
        die(f"{LIST}: HTTP {code}, no «Atrastas N vakances» or no card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    stated = num(st.group(1))
    last = LAST.search(page)
    if not last or "2" not in PAGE_LINK.findall(page):
        die(f"{LIST}: the page no longer writes its pager as `data-page` up to «Pēdējā» — not composed.", EXIT_PARTIAL)
    last = int(last.group(1))
    srcs = sources(page)
    walk = last if a.full else min(last, a.max_pages or SAMPLE_PAGES)
    seen, emitted, dup, expired, undated, unread, n, missed = set(), 0, 0, 0, 0, [], 1, []
    by_source = collections.Counter()
    stop = False
    while True:
        for rec in cards(page, today, missed):
            if rec["id"] in seen:
                dup += 1
                continue
            seen.add(rec["id"])
            if rec["closes"] is None:
                undated += 1
            elif rec["closes"] < today.isoformat():
                expired += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            by_source[rec["aggregated_from"] or "none named (VisiDarbi's own or premium)"] += 1
            if a.limit and emitted >= a.limit:
                stop = True
                break
        if stop or n >= walk:
            break
        n += 1
        url = f"{LIST}?page={n}"
        code, page = get(url)
        if code != 200 or not cards(page, today):
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            page = ""
    named = ", ".join(f"{k} {v}" for k, v in srcs) or "none read"
    total = sum(v for _, v in srcs)
    note(f"{n} page(s) read of {last}" + ("" if a.full else f" — a SAMPLE (`--full` reads all {last}, about {round(last * _PACE.delay / 60)} min at {_PACE.source()})")
         + f", {len(unread)} unread; {len(seen)} distinct ({dup} repeated on a later page), {expired} past their deadline "
         f"(not emitted), {undated} without a readable deadline, {len(missed)} card(s) without a readable title; **{emitted} emitted**, the page states {stated}.")
    note(f"An AGGREGATOR: the page's «Avots» filter attributes its {stated} to {len(srcs)} source(s) ({named}"
         + ("" if total == stated else f"; they sum to {total}") + "). Emitted by the source the card names: "
         + (", ".join(f"{k} {v}" for k, v in by_source.most_common()) or "none")
         + ". No source id is written, so no `same_as`; nothing is deduplicated across sources.")
    if not a.full and emitted and not (set(by_source) - {"none named (VisiDarbi's own or premium)"}):
        note("The sample holds NO aggregated card: the list shows VisiDarbi's own adverts first (measured 2026-12-09: "
             "the first 10 pages held only its own), so a sample is not representative of the stated count — `--full` is.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="VisiDarbi: the aggregator's list, from its cards; a sample by default, --full for every page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the list's pages (a sample unless --full)")
    s_.add_argument("--max-pages", type=int, help=f"the sample: N pages (default {SAMPLE_PAGES})")
    s_.add_argument("--full", action="store_true", help="every page up to «Pēdējā»")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
