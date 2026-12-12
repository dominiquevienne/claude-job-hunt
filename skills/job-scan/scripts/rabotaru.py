#!/usr/bin/env python3
"""Rabota.ru (`www.rabota.ru`) — a Russian job board outside the HeadHunter network, read on the vacancy list it serves for its default region, 30 schema.org JobPosting cards a page: a declared sample by default, the walk to the last page its pager names only when asked.

  rabotaru.py list [--limit N] [--max-pages N] [--all]

NOT THE HEADHUNTER NETWORK: the owner excluded the HeadHunter network on 14.09 by its
hosts (`hh.md`: `hh.ru`, `zarplata.ru`, `rabota.by`…). This host is not among them,
its pages name no `hh.ru` host, and the operator it names is «ООО «РДВ-софт»».

THE LIST: `/vacancy/`, then `/?page=N` — the addresses its own pager names, and the
only query the rules leave open (`Disallow: /*?`, `Allow: */?page=*`). Promoted cards
come back on later pages (2 of 30 on page 2): they are counted as repeats. It is the list **for the region the site serves
by default — Moscow on 2026-12-08** («Работа и свежие вакансии в Москве»); no regional
host is ever composed. Each card is `article[itemtype=schema.org/JobPosting]`: the title
and its address `/vacancy/<id>/`, the employer (`hiringOrganization`), `datePosted`, the
pay when given (`baseSalary` min / max / currency) and the location line.

A SAMPLE BY DEFAULT: on 2026-12-08 the pager named 138 pages of 30. The default reads
`--max-pages` (4: 120 cards) and **says it is a sample**; `--all` walks to the last page
the pager names. No total is stated in the markup, so none is compared.

THE RECORD: id, address (without the `?search_id=` the card adds — that form is refused
by the rules), title, employer, posted, pay_min, pay_max, currency, and `place` — **the
locality only**: the first part of the location line without its «м.»/«г» prefix
(«Москва», «Удалённая работа»). The location line can carry the street and the house
(«Открытое шоссе, д 23 к 6»); they are never emitted. **No advert page is opened.**
Requests go through `_gated` (#1607). Two seconds between requests.

Measured for #1777, 2026-12-08 15:02–15:10 UTC.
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

import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal  # #2273
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.rabota.ru"
BASE = "https://www.rabota.ru"
LIST = BASE + "/vacancy/"
SAMPLE_PAGES = 4
CARD = re.compile(r'<article itemscope="itemscope" itemtype="http://schema\.org/JobPosting"(.*?)</article>', re.S)
TITLE = re.compile(r'<h3 itemprop="title"[^>]*>\s*<a href="/vacancy/(\d+)/[^"]*"[^>]*>(.*?)</a>', re.S)
EMPLOYER = re.compile(r'itemprop="hiringOrganization".*?(?:<meta itemprop="name" content="([^"]*)"|title="([^"]*)")', re.S)
POSTED = re.compile(r'<meta itemprop="datePosted" content="(\d{4}-\d{2}-\d{2})')
PAY_MIN = re.compile(r'<meta itemprop="minValue" content="(\d+)"')
PAY_MAX = re.compile(r'<meta itemprop="maxValue" content="(\d+)"')
CURRENCY = re.compile(r'<meta itemprop="currency" content="([A-Z]{3})"')
LOCATION = re.compile(r'class="vacancy-preview-location__address-text"[^>]*>(.*?)</', re.S)
PAGES = re.compile(r'href="(?:https://www\.rabota\.ru)?/(?:vacancy/)?\?page=(\d+)"')  # the pager links `/?page=N`

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the cards of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[rabotaru] {msg}", file=sys.stderr)


REFUSED = {"board": "rabota-ru", "host": "www.rabota.ru", "by": "terms", "clause": "§ 7.9",
           "says": "Не допускается использование программных средств (скриптов, роботов) для считывания информации с Сайта.",
           "means": "the use of programs (scripts, robots) to read information from the site is not allowed",
           "at": "https://www.rabota.ru/pages/5231", "read": "2026-12-12"}


def gate(url):
    _refusal.stop(REFUSED)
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


def locality(line):
    """The first part of the location line, without its «м.»/«г» prefix — never the street or the house."""
    first = (text(line) or "").split(",")[0].strip()
    return re.sub(r"^(?:м\.|г\.?)\s*", "", first) or None


def cards(body):
    out = []
    for m in CARD.finditer(body or ""):
        b = m.group(1)
        t = TITLE.search(b)
        if not t:
            continue
        e, d, lo, hi, cur, loc = (EMPLOYER.search(b), POSTED.search(b), PAY_MIN.search(b), PAY_MAX.search(b),
                                  CURRENCY.search(b), LOCATION.search(b))
        out.append({
            "source": "rabotaru", "country": "RU", "ledger_id": f"rabotaru:{t.group(1)}", "id": t.group(1),
            "url": f"{BASE}/vacancy/{t.group(1)}/",
            "title": text(t.group(2)),
            "employer": text(e.group(1) or e.group(2)) if e else None,
            "posted": d.group(1) if d else None,
            "pay_min": int(lo.group(1)) if lo else None,
            "pay_max": int(hi.group(1)) if hi else None,
            "currency": cur.group(1) if cur and (lo or hi) else None,
            "place": locality(loc.group(1)) if loc else None,
        })
    return out


def cmd_list(a):
    cap = 10 ** 6 if a.all else a.max_pages
    kept, seen, page, last, repeats = [], set(), 0, 1, 0
    while page < cap:
        page += 1
        url = LIST if page == 1 else f"{BASE}/?page={page}"  # the address the pager itself names
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if kept else EXIT_BROKEN)
        found = cards(body)
        if page == 1 and not found and "vacancy-preview-card" not in (body or ""):
            die(f"{url}: HTTP 200 and no vacancy card — the page changed shape.", EXIT_PARTIAL)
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
    note(f"the vacancy list of the default region, {page} page(s) read of {last} the pager names: "
         f"**{len(kept)} distinct vacancy card(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + ("" if whole else f" — **A SAMPLE**: the first {page} page(s); `--all` walks to page {last}") + ".")
    note("the markup states no total — nothing to compare" + ("; a zero here has no witness." if not kept else "."))   # #2366


def main():
    p = argparse.ArgumentParser(description="Rabota.ru (Russia, not the HeadHunter network) — the default region's vacancy list, a declared sample by default; no advert page, no street address.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancy list, 30 a page")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=SAMPLE_PAGES)
    s_.add_argument("--all", action="store_true", help="walk to the last page the pager names")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
