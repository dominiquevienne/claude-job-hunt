#!/usr/bin/env python3
"""GOV.SI, Delovna mesta (`www.gov.si/zbirke/delovna-mesta/`) — the Slovenian State administration's own vacancy collection, read on its server-rendered table with the page's own «in progress» filter, every row kept only on the status it prints.

  govsi.py list [--limit N] [--max-pages N]

THE LIST: `/zbirke/delovna-mesta/?status=ongoing&nrOfItems=100&start=N` — the form
of the page itself (`status` = `*` / `ongoing` / `complete`, `nrOfItems` 20 / 50 /
100, pager `start`). The table gives, per row: the title and its address
`/zbirke/delovna-mesta/<slug>/`, «Datum objave» (published), «Rok za prijavo»
(deadline), «Institucija», «Tip objave» (internal / public competition, posts
abroad, international organisations…), «Način zaposlitve» (permanent / fixed
term), «Tip zaposlitve» (full / part time) and «Status». On 2026-12-08 10:42 UTC:
**49 rows, one page, all printed «V teku»**. The walk asks the next `start` only
when a page came back full (100 rows).

THE FILTER IS CHECKED, NOT TRUSTED: the collection holds closed notices beside
open ones (#1432). A row is emitted only when its own «Status» cell says «V teku»;
any other row is counted and said, never emitted. No date is ever inferred.

THE WITNESS: the page states no count. The run prints the rows read, the rows
kept on their printed status and the rows dropped — a filter that stopped
filtering shows as dropped rows, not as a larger list.

THE RECORD: id (the slug), address, title, published and deadline (ISO dates from
the page's «d. m. yyyy»), institution, notice type, contract, working time,
status. **No advert page is opened** — it carries the contact person of each
competition. Rules: 112 B, `*` refuses `/admin`, `/resources`, `/pomoc`; the list
and its query string are open, certain. Requests go through `_gated` (#1607). Two
seconds between requests.

Measured for #1432, 2026-12-08 10:42 UTC.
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

from _open import kept_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.gov.si"
BASE = "https://www.gov.si"
LIST = BASE + "/zbirke/delovna-mesta/?status=ongoing&nrOfItems={n}&start={start}"
PAGE_SIZE = 100
MAX_PAGES = 30
OPEN = "V teku"
ROW = re.compile(r"<tr>\s*(<td class=\"td-title\".*?)</tr>", re.S)
CELL = re.compile(r'<td class="[^"]*" data-key="([^"]+)">\s*<div class="cell">(.*?)</div>\s*</td>', re.S)
LINK = re.compile(r'<a href="(/zbirke/delovna-mesta/([^"/?#]+)/)"[^>]*>(.*?)</a>', re.S)
DATE = re.compile(r"^(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})$")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "published", "deadline"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[govsi] {msg}", file=sys.stderr)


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


def iso(d):
    m = DATE.match(d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def rows_of(body):
    """(record, status) per table row; the record is None when the row has no vacancy link."""
    out = []
    for r in ROW.findall(body or ""):
        cells = {k: v for k, v in CELL.findall(r)}
        link = LINK.search(cells.get("Naziv", ""))
        status = text(cells.get("Status"))
        if not link:
            out.append((None, status))
            continue
        path, slug, title = link.groups()
        out.append(({
            "source": "govsi", "country": "SI", "ledger_id": f"govsi:{slug}", "id": slug,
            "url": BASE + path,
            "title": text(title),
            "employer": text(cells.get("Institucija")),
            "published": iso(text(cells.get("Datum objave"))),
            "deadline": iso(text(cells.get("Rok za prijavo"))),
            "notice_type": text(cells.get("Tip objave")),
            "contract": text(cells.get("Način zaposlitve")),
            "working_time": text(cells.get("Tip zaposlitve")),
            "status": status,
        }, status))
    return out


def cmd_list(a):
    kept, seen, start, pages, read, dropped, repeats = [], set(), 0, 0, 0, {}, 0
    while pages < a.max_pages:
        url = LIST.format(n=PAGE_SIZE, start=start)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if pages else EXIT_BROKEN)
        pages += 1
        found = rows_of(body)
        if pages == 1 and 'class="td-title"' not in (body or "") and "<table" not in (body or ""):
            die(f"{url}: HTTP 200 and no vacancy table — the page changed shape.", EXIT_PARTIAL)
        for rec, status in found:
            read += 1
            if rec is None or status != OPEN:
                dropped[status or "no status"] = dropped.get(status or "no status", 0) + 1
                continue
            if rec["id"] in seen:
                repeats += 1
                continue
            seen.add(rec["id"])
            kept.append(rec)
        if len(found) < PAGE_SIZE:
            break
        start += PAGE_SIZE
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the «in progress» list, {pages} page(s) of up to {PAGE_SIZE}: {read} row(s) read, "
         f"**{len(kept)} emitted on their printed status «{OPEN}»**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + (f"; the walk stopped at --max-pages {a.max_pages} with a full last page" if pages >= a.max_pages and read and read % PAGE_SIZE == 0 else "")
         + ".")
    if dropped:
        note("dropped, the filter notwithstanding: " + ", ".join(f"{n} «{k}»" for k, n in sorted(dropped.items()))
             + " — the page's own filter returned rows it does not call open.")
    note("the page states no count — nothing to compare" + ("; a zero with no row read has no witness." if not read else "."))   # #2366
    if read and not kept:
        note(kept_zero(read))   # every row read carried a status other than «{OPEN}»


def main():
    p = argparse.ArgumentParser(description="GOV.SI Delovna mesta (Slovenia) — the State administration's vacancies in progress, kept on the status each row prints; no advert page opened.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the «in progress» list shows")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
