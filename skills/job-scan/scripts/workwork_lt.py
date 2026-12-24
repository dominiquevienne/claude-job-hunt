#!/usr/bin/env python3
"""Lithuania, workwork.lt («Jobs in Lithuania for English speakers», a Jobboardly board) — its job list and pager
(#2296).

  workwork_lt.py list [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated access in writing (terms, below). Nothing is sent, not even for the
rules, until the user writes `boards.workwork-lt.terms_acknowledged: true` in their own config (owner, Q46/Q48).

THE ROUTE: the root `/`, which IS the list, then its own pager `/jobs?page=N`. 50 cards a page. **The page states no
total**, so a run reads to the end of the pager (no link to the next page), a page with no card not already read, or
`--pages`; and it says which.

THE RECORD (the card only — no advert page is opened): id (the slug), address, title, employer, contract type,
workplace (On-site / Remote / Hybrid), place, salary as printed, the age as printed («2 days» — the card gives no date
and none is invented), country LT.

THE SAME PLATFORM AS ETcareers (#2297, PR #2860): the card is read the way `etcareers.py` reads it, and with its trap —
**an employer's initial in a `<span>` BEFORE the title** (a card without a logo) is never a field: spans are read after
the title only. The two parsers differ where the boards differ: ETcareers prints a dated day, workwork an age.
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
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}

HOST = "workwork.lt"
BASE = f"https://{HOST}"
AGENTS = ("claude-user",)

REFUSED = {"board": "workwork-lt", "host": "workwork.lt", "by": "terms", "clause": "user representations, (3)",
           "says": "you will not access the Services through automated or non-human means, whether through a bot, "
                   "script or otherwise",
           "note": "one of the representations a user makes by using the Services; the list of prohibited activities "
                   "also names any automated system, spider, robot, scraper or offline reader; no penalty is stated",
           "at": "https://workwork.lt/terms-of-service", "read": "2026-12-23"}

CARD = re.compile(r'<li>\s*<a class="block rounded-xl border"[^>]*href="(/jobs/([a-z0-9][a-z0-9-]{0,200}))">(.*?)</a>\s*</li>',
                  re.S)
TITLE = re.compile(r"<h3\b[^>]*>(.*?)</h3>\s*<p\b[^>]*>(.*?)</p>", re.S)
SPANS = re.compile(r"<span\b[^>]*>(.*?)</span>", re.S)
PARAS = re.compile(r"<p\b[^>]*>(.*?)</p>", re.S)
AGE = re.compile(r"(?i)^(?:\d{1,3} (?:minute|hour|day|week|month|year)s?|today|yesterday)$")
WORKPLACE = ("On-site", "Remote", "Hybrid")

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[workwork-lt] {msg}", file=sys.stderr)


def page_url(n):
    return f"{BASE}/" if n == 1 else f"{BASE}/jobs?page={n}"


def is_list(url):
    if url == f"{BASE}/":
        return True
    m = re.fullmatch(re.escape(BASE) + r"/jobs\?page=([1-9]\d{0,3})", url or "")
    return m is not None and int(m.group(1)) >= 2


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not the list or its pager — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def has_next(body, n):
    return re.search(r'href="/jobs\?page=' + str(n + 1) + r'"', body or "") is not None


def cards(body):
    """`[(id, record or None)]` in page order."""
    out = []
    for path, slug, blk in CARD.findall(body or ""):
        t = TITLE.search(blk)
        paras = [text(p) for p in PARAS.findall(blk)]
        age = paras[-1] if paras and AGE.match(paras[-1] or "") else None
        if not t or not text(t.group(1)) or not text(t.group(2)) or not age:
            out.append((slug, None))
            continue
        spans = [text(s) for s in SPANS.findall(blk[t.end():])]   # before the title: a logo's initial, never a field
        work = next((s for s in spans if s in WORKPLACE), None)
        kind = spans[0] if spans and spans[0] not in WORKPLACE else None
        employer = text(t.group(2))
        rest = [p for p in paras[1:-1] if p and p != kind and p not in WORKPLACE]
        salary = next((p for p in rest if "€" in p or re.search(r"\bEUR\b", p)), None)
        place = next((p for p in rest if p != salary), None)
        if not place:
            out.append((slug, None))
            continue
        out.append((slug, {
            "source": "workwork-lt", "ledger_id": f"workwork-lt:{slug}", "id": slug, "url": BASE + path,
            "title": text(t.group(1)), "employer": employer, "type": kind, "workplace": work, "place": place,
            "salary": salary, "age": age, "country": "LT",
        }))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, why, n = [], set(), 0, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        got = cards(body)
        if not got and n == 1:
            die(f"{url}: HTTP 200, no card — the page changed.")
        new = 0
        for ident, r in got:
            if ident in seen:
                continue
            new += 1
            seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if not new:
            why = "a page with no card not already read"
            break
        if not has_next(body, n):
            why = "the end of the pager"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}; the pager goes on"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} advert(s) read on {n} page(s) — the site states no total — stopped at {why}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title, employer, place or age).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Lithuania, workwork.lt: jobs for English speakers (off by default).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the list and its pager, to the end")
    s_.add_argument("--pages", type=int, default=20, help="stop after this many pages (default 20)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
