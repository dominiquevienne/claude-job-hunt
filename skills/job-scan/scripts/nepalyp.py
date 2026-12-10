#!/usr/bin/env python3
"""NepalYP Jobs (`www.nepalyp.com`, Nepal), the jobs board of Nepal Yellow Pages: `/jobs/all` and
each `rel="next"` page it writes, read from the list.

  nepalyp.py list [--max-age DAYS] [--limit N]

THE RULES (#2019): both tokens fall under `*`, which allows `/jobs/all` and the adverts. Never asked:
`/create-business-listing`, `/jobs/post-a-job`, sign-in — refused in `gate()` before any request.
Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: `/jobs` is a front page; its «Browse all N jobs» button links `/jobs/all`, which states
«We found N job offers», shows 20 cards a page and writes `rel="next"` to the next one. The walk
follows `rel="next"` until a page writes none. No number is composed.

THE RECORD comes from the card: title, the POSTER (the «JOB BY» account, `/company/<id>/<slug>`),
the age as shown («5 days ago»), the kind and hours as shown. **The excerpt is never emitted.** The
run line prints the count per poster account: on 2026-12-09 one account, «Kantipurjob.com», posted
most of the list. Those are NepalYP adverts posted by that account; their pages link no kantipurjob
host, so **no `same_as`** is written. The board writes no close date, so **only adverts at most
`--max-age` days old (60 by default) are emitted**; the older are set aside and counted, and the run
line names the cut. The age is shown three ways: «5 days ago» and «13 Jun, 2026» give `posted`; «3
month(s) ago» is not a day, so `posted` stays null and it counts as its maximal age (30N+29 days:
«1 month» is emitted at 60, «2 months» is not). An advert with no readable age is emitted and counted. No advert page is opened: its application form (CV upload) is
never touched, and its Cloudflare-obfuscated e-mails are never decoded.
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

HOST = "www.nepalyp.com"
BASE = f"https://{HOST}"
LIST = BASE + "/jobs/all"
MAX_AGE = 60
NEVER = ("/create-business-listing", "/jobs/post-a-job", "/login", "/signin", "/register", "/cdn-cgi/")
CARD = re.compile(r'<div class="company"><div class="company_header">(.*?)(?=<div class="company"><div class="company_header">|'
                  r'<div class="pages_container|</main>|\Z)', re.S)
NEXT = re.compile(r'<a href="(/jobs/all/\d+)"[^>]*rel="next"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "poster", "poster_url", "posted", "posted_as_shown",
        "kind_as_shown", "hours_as_shown")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "nepalyp", "host": "www.nepalyp.com", "by": "terms", "clause": "the list of what users must not do",
           "says": "access Nepal Business Directory Website through any automated means (including, without limitation, "
                   "through the use of scripts or webcrawlers)",
           "at": "https://www.nepalyp.com/terms-of-use", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nepalyp] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    if any(parts.path.startswith(x) for x in NEVER):
        die(f"{url}: never asked (#2019)", EXIT_REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def stated(page):
    m = re.search(r"We found <b>([\d,]+)</b> job offers?", page)
    return int(m.group(1).replace(",", "")) if m else None


MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}


def posted(shown, today):
    """(date or None, age in days at MOST or None). «N days ago» and «13 Jun, 2026» are exact; a coarse
    «N month(s)/year(s) ago» has no day and counts as its maximal age (30N+29, 365N+364), so rounding
    never lets an advert past the cut — the rule `punajuaj.py` applies (#1853)."""
    s = (shown or "").strip().lower()
    d = None
    if s in ("today", "just now"):
        d = today
    m = re.fullmatch(r"(\d+)\s+(minute|hour|day|month|year)\(?s?\)?\s+ago", s)
    if m:
        n, unit = int(m.group(1)), m.group(2)
        if unit == "month":
            return None, 30 * n + 29
        if unit == "year":
            return None, 365 * n + 364
        d = today - datetime.timedelta(days=n if unit == "day" else 0)
    m = re.fullmatch(r"(\d{1,2})\s+([a-z]{3})[a-z]*,?\s+(\d{4})", s)
    if m and m.group(2) in MONTHS:
        try:
            d = datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            d = None
    return d, (today - d).days if d else None


def cards(page):
    out = []
    for block in CARD.findall(page):
        t = re.search(r'<h3><a href="(/job/(\d+)/[^"]*)">(.*?)</a></h3>', block, re.S)
        if not t:
            out.append(None)
            continue
        by = re.search(r'JOB BY</b></span>\s*<strong><a href="(/company/\d+/[^"]*)">(.*?)</a>', block, re.S)
        stats = [text(x) for x in re.findall(r'<div class="s"><i class="[^"]*"[^>]*></i><span>(.*?)</span></div>', block, re.S)]
        icons = re.findall(r'<div class="s"><i class="([^"]*)"', block)
        by_icon = dict(zip(icons, stats))
        out.append({"id": t.group(2), "url": BASE + t.group(1), "title": text(t.group(3)) or None,
                    "poster": text(by.group(2)) if by else None, "poster_url": BASE + by.group(1) if by else None,
                    "posted_as_shown": next((v for k, v in by_icon.items() if "fa-calendar" in k), None),
                    "kind_as_shown": next((v for k, v in by_icon.items() if "fa-suitcase" in k), None),
                    "hours_as_shown": next((v for k, v in by_icon.items() if "fa-clock" in k), None)})
    return out


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    seen, emitted, dup, missed, unread, count, pages = set(), 0, 0, 0, [], None, 0
    posters, old, undated = collections.Counter(), 0, 0
    url, visited = LIST, set()
    while url and url not in visited:
        visited.add(url)
        code, page = get(url)
        got = cards(page) if code == 200 else []
        if not got:
            if url == LIST:
                die(f"{url}: HTTP {code}, no card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            break
        pages += 1
        if url == LIST:
            count = stated(page)
        for c in got:
            if c is None:
                missed += 1
                continue
            if c["id"] in seen:
                dup += 1
                continue
            seen.add(c["id"])
            posters[c["poster"] or "(no poster named)"] += 1
            d, age = posted(c["posted_as_shown"], today)
            if age is not None and age > a.max_age:
                old += 1
                continue
            undated += age is None
            if a.limit and emitted >= a.limit:
                continue
            rec = dict(c, source="nepalyp", country="NP", ledger_id=f"nepalyp:{c['id']}", posted=d.isoformat() if d else None)
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
        nxt = NEXT.search(page)
        url = BASE + nxt.group(1) if nxt else None
    top = ", ".join(f"{p} {n}" for p, n in posters.most_common(5))
    note(f"{pages} page(s) read by rel=\"next\", {len(unread)} unread; {len(seen)} distinct ({dup} repeated), {missed} card(s) "
         f"that do not read; {old} set aside as older than {a.max_age} days (`--max-age`; the board writes no close date), "
         f"{undated} emitted without a readable age; by poster account, all read: {top}{' …' if len(posters) > 5 else ''} ({len(posters)} account(s)); "
         f"**{emitted} emitted**, the page states «We found {count} job offers».")
    if not emitted and old and not missed:
        note(f"0 open today: every advert read is older than {a.max_age} days — the board's state, not a failure (#1398). 0 open today among the {old} read.")
    elif not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="NepalYP Jobs: /jobs/all and each rel=next page it writes.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /jobs/all by rel=next and emit every card")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"emit only adverts at most this many days old (default {MAX_AGE}); «N month(s) ago» counts as 30N+29")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
