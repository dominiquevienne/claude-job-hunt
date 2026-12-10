#!/usr/bin/env python3
"""Prakse.lv (`www.prakse.lv`, Latvia): internships AND jobs, the board's own two types, read
from the list's server-rendered pages `/vacancies/N`.

  prakse_lv.py list [--limit N] [--max-pages N]

THE ROUTE (#1978)

`/vacancy/list` (linked from the home page) states «N results» (129 on 2026-12-09) and shows 25
adverts inside `<div class="load-more-pager list" data-href="/vacancies/2"
data-href-base="/vacancies/1">`: the page writes the address of its next results. `/js/*` is
refused to `*`, so the load-more script is never read; the route ruled for it (issue #1978) is
`/vacancies/1, 2, …` as plain pages, sent with no extra header, until a page adds no new id.
The adapter checks on page 1 that the page still writes `data-href="/vacancies/2"`.

**Only the list is read.** Below it a «Recommended vacancies» block repeats other adverts; it is
cut off and never counted.

THE TYPES ARE THE BOARD'S OWN

Each card writes «Internship» or «Work» (`icon internship` / `icon vacancy`). Both are emitted,
with `type` as the board writes it, and the run line counts each — no internship is dropped.

THE RECORD — FROM THE CARD

Id (`/vacancy/<id>/…`), title, employer, type, «till DD.MM.YYYY» (`closes`), place. An advert
past its date is not emitted. **Only `KEEP` leaves** (#75). 2 s between requests.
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

HOST = "www.prakse.lv"
BASE = f"https://{HOST}"
LIST = f"{BASE}/vacancy/list"
PAGE = "/vacancies/{n}"
MAX_PAGES = 50                                  # a bound on a walk that would not end; 129 / 25 is 6
STATED = re.compile(r"(\d[\d\s ]*)\s*(?:&nbsp;)?\s*results")
REGION = re.compile(r'class="load-more-pager list"(.*?)(?:Recommended vacancies|\Z)', re.S)
CARD = re.compile(r'<h2 class="item-middle-title"><a href="(/vacancy/(\d+)/[^"]+)"[^>]*>(.*?)</a></h2>(.*?)</article>', re.S)
EMPLOYER = re.compile(r'<h5 class="item-middle-subtitle">(.*?)</h5>', re.S)
TYPE = re.compile(r'<i class="icon (internship|vacancy)" aria-hidden="true"></i>&nbsp;([^<•]+)')
TILL = re.compile(r"till(?:&nbsp;|\s)+(\d{2})\.(\d{2})\.(\d{4})")
PLACE = re.compile(r"till(?:&nbsp;|\s)+\d{2}\.\d{2}\.\d{4}\s*•\s*([^<]+)")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "type", "location", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[prakse_lv] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en,lv;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def cards(page):
    """The list's cards (never the «Recommended vacancies» block); None when the list is not found."""
    m = REGION.search(page or "")
    if not m:
        return None
    out = []
    for url, cid, title, rest in CARD.findall(m.group(1)):
        t, d, e, p = TYPE.search(rest), TILL.search(rest), EMPLOYER.search(rest), PLACE.search(rest)
        try:
            closes = datetime.date(int(d.group(3)), int(d.group(2)), int(d.group(1))).isoformat() if d else None
        except ValueError:
            closes = None
        out.append({"source": "prakse_lv", "country": "LV", "ledger_id": f"prakse_lv:{cid}", "id": cid,
                    "url": BASE + url, "title": text(title) or None, "employer": (text(e.group(1)) if e else "") or None,
                    "type": text(t.group(2)) if t else None, "location": text(p.group(1)) if p else None, "closes": closes})
    return out


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.date.today()).isoformat()
    code, page = get(LIST)
    got = cards(page) if code == 200 else None
    st = STATED.search(re.sub(r"<[^>]+>", " ", page or ""))
    if not got or not st:
        die(f"{LIST}: HTTP {code}, no list cards or no «N results» — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    if f'data-href="{PAGE.format(n=2)}"' not in page:
        die(f"{LIST}: the page no longer writes `data-href=\"{PAGE.format(n=2)}\"` — not composed.", EXIT_PARTIAL)
    stated = int(re.sub(r"\D", "", st.group(1)))
    bound = min(MAX_PAGES, a.max_pages or MAX_PAGES)
    seen, emitted, expired, undated, types, unread, n = set(), 0, 0, 0, {}, [], 1
    stop, why = False, "a page added no new id"
    while True:
        new = 0
        for rec in got:
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            new += 1
            if rec["closes"] is None:
                undated += 1
            elif rec["closes"] < today:
                expired += 1
                continue
            types[rec["type"]] = types.get(rec["type"], 0) + 1
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                stop, why = True, f"--limit {a.limit}"
                break
        if stop or (n > 1 and not new):
            break
        if n >= bound:
            why = f"the bound of {bound} pages"
            break
        n += 1
        url = BASE + PAGE.format(n=n)
        code, page = get(url)
        got = cards(page) if code == 200 else None
        if got is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, no list — not read, named here; the walk stops")
            why = "an unread page"
            break
    kinds = ", ".join(f"{k} {v}" for k, v in sorted(types.items(), key=lambda kv: -kv[1])) or "none"
    diff = "" if a.limit or a.max_pages else (" — equal" if len(seen) == stated else
                                              f" — {abs(stated - len(seen))} {'short' if len(seen) < stated else 'over'}")
    note(f"{n} page(s) read (stopped: {why}), {len(unread)} unread; {len(seen)} distinct read, the list states {stated}{diff}; "
         f"{expired} past their date (not emitted), {undated} without a date; **{emitted} emitted** — by the board's own type: {kinds}.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Prakse.lv: internships and jobs, from the list's own pages.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /vacancies/N until a page adds no new id")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
