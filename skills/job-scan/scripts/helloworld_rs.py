#!/usr/bin/env python3
"""Serbia, HelloWorld.rs (`www.helloworld.rs`, the IT board of the Infostud group) — its job list, each card with its
deadline (#2188).

  helloworld_rs.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated use in writing (terms, below). Nothing is sent, not even for the
rules, until the user writes `boards.helloworld-rs.terms_acknowledged: true` in their own config (owner, Q46/Q48).

THE ROUTE: `/oglasi-za-posao/`, then `/oglasi-za-posao/stranica/<offset>` (30, 60, …) — 30 cards a page; the title
states the count («Posao (179 oglasa)» on 2026-12-23, 6 pages). **The sitemap is a trap** (a year old, none of the live
ids in it): never read. Every run sets the cards read against the stated count, and says which bound stopped it.

THE RECORD (the card only — no advert page is opened): id, address (`/posao/<title>/<employer>/<id>`), title,
employer, place and mode as printed («Beograd/Novi Sad | Hibrid»), deadline (`dd.mm.yyyy.` → ISO), country RS.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "deadline"), "sweep": ("list",)}

HOST = "www.helloworld.rs"
LIST = f"https://{HOST}/oglasi-za-posao/"
PER_PAGE = 30

REFUSED = {"board": "helloworld-rs", "host": "www.helloworld.rs", "by": "terms", "clause": "any automated use of the system",
           "says": "bilo koje automatsko korišćenje sistema, kao što je, ali ne ograničavajući se na korišćenje skripti "
                   "za slanje slika ili video zapisa",
           "means": "any automated use of the system, such as but not limited to the use of scripts to send images "
                    "or videos, is among the activities the terms forbid on the service.",
           "note": "among the examples of activity not allowed or forbidden on the Service; no penalty is stated",
           "at": "https://www.helloworld.rs/uslovi-koriscenja", "read": "2026-12-13"}

_PACE = Pace(HOST, own=2.0)

# #2188, the pilot's ruling of 2026-12-25: non-job notices are not marked, so they are not counted and no «0» is
# printed. A deadline IS printed on every card, so a past one is counted apart, from the page, with no request.
NOT_MARKED = "non-job notices: not marked by the source"


def today(now=None):
    """The read day (UTC). A deadline ON this day is still open; only one before it is past.

    The deadline is a Serbian date, and UTC is kept on purpose: Belgrade is always ahead of UTC (+1, +2 in summer),
    so the UTC day is Belgrade's or the day BEFORE it, never after. The only error UTC can make is to keep an
    advert open up to two hours past its last local day; it can never drop a live one. `zoneinfo` would need tzdata
    on Windows, which no script here depends on."""
    return (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc).date().isoformat()

def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[helloworld-rs] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}stranica/{(n - 1) * PER_PAGE}"


def is_list(url):
    m = re.fullmatch(re.escape(LIST) + r"(?:stranica/([1-9]\d{1,4}))?", url or "")
    return m is not None and (m.group(1) is None or int(m.group(1)) % PER_PAGE == 0)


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
        die(f"{url}: not a page of the job list — never sent", EXIT_REFUSED)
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def day_of(s):
    m = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})\.?", (s or "").strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def stated(body):
    m = re.search(r"Posao \((\d{1,6}) oglasa\)", text(body) or "")
    return int(m.group(1)) if m else None


def country_of(place):
    """RS for a place in Serbia; None for abroad («Inostranstvo»), Bosnia («(BiH)») or a bare «Remote»."""
    if not place or re.search(r"Inostranstvo|\(BiH\)", place) or re.fullmatch(r"(?i)remote", place):
        return None
    return "RS"


CARD = re.compile(r'<h3><a data-job-id="(\d{1,9})" href="/posao/([^"/?]{1,300})/([^"/?]{1,300})/\1\?[^"]*"[^>]*>(.*?)</a></h3>', re.S)


def cards(body):
    """`[(id, record or None)]` in page order."""
    out = []
    starts = list(CARD.finditer(body or ""))
    for i, m in enumerate(starts):
        blk = body[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(body)]
        ident, title = m.group(1), text(m.group(4))
        employer = text((re.search(r"<h4[^>]*>(.*?)</h4>", blk, re.S) or [0, ""])[1])
        facts = [text(p) for p in re.findall(r'<p class="text-sm font-semibold">(.*?)</p>', blk, re.S)]
        deadline = next((day_of(f) for f in facts if day_of(f)), None)
        if not (title and employer and deadline):
            out.append((ident, None))
            continue
        place = next((f for f in facts if f and not day_of(f)), None)
        out.append((ident, {
            "source": "helloworld-rs", "ledger_id": f"helloworld-rs:{ident}", "id": ident,
            "url": f"https://{HOST}/posao/{m.group(2)}/{m.group(3)}/{ident}", "title": title, "employer": employer,
            "place": place, "deadline": deadline, "country": country_of(place),
        }))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, said, why, n, past, day = [], set(), 0, None, None, 0, 0, today()
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        said = stated(body) if said is None else said
        got = cards(body)
        if not got and said is None:
            die(f"{url}: HTTP 200, no «Posao (N oglasa)» and no card — the page changed.")
        for ident, r in got:
            if ident in seen:
                continue
            seen.add(ident)
            if r is None:
                broken += 1
            elif r["deadline"] < day:
                past += 1                       # counted apart, not emitted
            else:
                out.append(r)
        if not got or (said is not None and n * PER_PAGE >= said):
            why = "the end of the list"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} advert(s) read on {n} page(s) against {said if said is not None else 'no'} stated, stopped at "
         f"{why}" + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + f"; {past} past their deadline (before {day}), counted apart and not emitted; {NOT_MARKED}.")
    if broken:
        note(f"{broken} card(s) did not read (no title, employer or deadline).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Serbia, HelloWorld.rs: the job list with deadlines (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, to the stated count")
    s_.add_argument("--pages", type=int, default=20, help="stop after this many pages (default 20)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
