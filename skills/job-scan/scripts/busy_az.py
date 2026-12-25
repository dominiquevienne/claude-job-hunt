#!/usr/bin/env python3
"""Azerbaijan, Busy.az (`busy.az`, a general board) — its vacancy list, page by page, against the count it states
(#2293).

  busy_az.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated collection in writing (terms, below). Nothing is sent, not even for
the rules, until the user writes `boards.busy-az.terms_acknowledged: true` in their own config (owner, Q46/Q48).

THE ROUTE: `/vacancies`, then `/vacancies?page=N` — **the publisher's own `Allow: /vacancies?page=`**, carved out of
its `Disallow: /*?*`; any other query string (filters, search, `lang=`) is refused there and never built here. 24 cards
a page; the title states the count («1223 aktiv elan» on 2026-12-23). The run stops at the first of: no «next» arrow
in the pager, the stated count reached, a page with no card it had not seen, or `--pages`; and it says which.

THE RECORD (the card only — no advert page is opened): id, address (`/vacancy/<id>/<slug>`), title, employer, place
as printed, the age as printed («10 saat əvvəl» — the site gives no date on the card, so none is invented), whether the
card is a paid «Premium» one (those are pinned and come back on later pages: counted once), country AZ.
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

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}

HOST = "busy.az"
LIST = f"https://{HOST}/vacancies"

REFUSED = {"board": "busy-az", "host": "busy.az", "by": "terms", "clause": "automated collection of vacancies",
           "says": "Xidmətin məzmununu və ya məlumatlarını (o cümlədən vakansiyaları, CV-ləri, şirkət və əlaqə "
                   "məlumatlarını) icazəsiz köçürmək, avtomatlaşdırılmış vasitələrlə (botlar, skreypinq və s.) "
                   "toplamaq, yenidən istifadə etmək və ya onların əsasında məlumat bazaları yaratmaq",
           "means": "copying the Service's content or data (vacancies, CVs, company and contact details included) "
                    "without permission, collecting it by automated means (bots, scraping and the like), reusing it "
                    "or building databases from it is prohibited.",
           "note": "item (b) of the list of prohibited uses; no penalty is stated",
           "at": "https://busy.az/terms-and-conditions", "read": "2026-12-23"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[busy-az] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def is_list(url):
    m = re.fullmatch(re.escape(LIST) + r"(?:\?page=([1-9]\d{0,4}))?", url or "")
    return m is not None and (m.group(1) is None or int(m.group(1)) >= 2)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the vacancy list — never sent", EXIT_REFUSED)
    return a


def fetch(url):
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<!--.*?-->|<[^>]+>", " ", markup or "", flags=re.S))).strip() or None


def stated(body):
    m = re.search(r"<title>[^<]{0,200}?(\d{1,6}) aktiv elan", body or "")
    return int(m.group(1)) if m else None


def has_next(body, n):
    """The pager's «next» arrow, pointing at the page after this one."""
    return re.search(r'<li class="pagination-arrow"><a href="/vacancies\?page=' + str(n + 1) + r'"', body or "") is not None


START = re.compile(r'<div class="job-card( premium)?\s*"')
LINK = re.compile(r'<h3><a href="/vacancy/(\d{1,9})/([^"/?#]{1,300})">(.*?)</a></h3>', re.S)


def _span(blk, icon):
    m = re.search(r'<span><i class="' + icon + r'"></i>(.*?)</span>', blk, re.S)
    return text(m.group(1)) if m else None


def cards(body):
    """`[(id, record or None)]` in page order; a card with no `/vacancy/` link is `(None, None)`."""
    out = []
    starts = list(START.finditer(body or ""))
    for i, s in enumerate(starts):
        blk = body[s.end():starts[i + 1].start() if i + 1 < len(starts) else len(body)]
        m = LINK.search(blk)
        if not m:
            out.append((None, None))
            continue
        ident, title = m.group(1), text(m.group(3))
        employer = text((re.search(r'<div class="job-card-meta"><p>(.*?)</p>', blk, re.S) or [0, ""])[1])
        place = _span(blk, "icon-material-outline-location-on")
        if not (title and employer and place):
            out.append((ident, None))
            continue
        out.append((ident, {
            "source": "busy-az", "ledger_id": f"busy-az:{ident}", "id": ident,
            "url": f"https://{HOST}/vacancy/{ident}/{m.group(2)}", "title": title, "employer": employer,
            "place": place, "age": _span(blk, "icon-material-outline-access-time"), "premium": bool(s.group(1)),
            "country": "AZ",
        }))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, said, why, n = [], set(), 0, None, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        said = stated(body) if said is None else said
        got = cards(body)
        if not got and n == 1:
            die(f"{url}: HTTP 200, no card — the page changed." + ("" if said is not None else " No «N aktiv elan» either."))
        new = 0
        for ident, r in got:
            if ident is not None and ident in seen:
                continue
            new += 1
            if ident is not None:
                seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if not new:
            why = "a page with no card not already read"
            break
        if said is not None and len(seen) >= said:
            why = "the stated count"
            break
        if not has_next(body, n):
            why = "the end of the pager"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} advert(s) read on {n} page(s) against {said if said is not None else 'no'} stated, stopped at "
         f"{why}" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no vacancy link, title, employer or place).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Azerbaijan, Busy.az: the vacancy list (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, to the stated count")
    s_.add_argument("--pages", type=int, default=60, help="stop after this many pages (default 60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
