#!/usr/bin/env python3
"""NepalYP Jobs (`www.nepalyp.com`, Nepal), the jobs board of Nepal Yellow Pages: `/jobs/all` and
each `rel="next"` page it writes, read from the list.

  nepalyp.py list [--limit N]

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
host, so **no `same_as`** is written. The board writes no close date: a listed advert is taken as
open, and the run line counts those shown as posted a month or more ago. The age is shown three ways:
«5 days ago» and «13 Jun, 2026» give `posted`; «3 month(s) ago» is not a day, so `posted` stays null
(it still counts as a month or more). No advert page is opened: its application form (CV upload) is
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.nepalyp.com"
BASE = f"https://{HOST}"
LIST = BASE + "/jobs/all"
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


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nepalyp] {msg}", file=sys.stderr)


def gate(url):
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
    """(date or None, at least a month old?) — «N days ago» and «13 Jun, 2026» are exact; «N month(s) ago»
    is not a day, so its date stays None while its age is known to be a month or more."""
    s = (shown or "").strip().lower()
    if s in ("today", "just now"):
        return today, False
    m = re.fullmatch(r"(\d+)\s+(hour|day)\(?s?\)?\s+ago", s)
    if m:
        d = today - datetime.timedelta(days=int(m.group(1)) if m.group(2) == "day" else 0)
        return d, (today - d).days >= 30
    if re.fullmatch(r"\d+\s+(?:month|year)\(?s?\)?\s+ago", s):
        return None, True
    m = re.fullmatch(r"(\d{1,2})\s+([a-z]{3})[a-z]*,?\s+(\d{4})", s)
    if m and m.group(2) in MONTHS:
        try:
            d = datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            return None, False
        return d, (today - d).days >= 30
    return None, False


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
    posters, old = collections.Counter(), 0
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
            d, aged = posted(c["posted_as_shown"], today)
            old += aged
            if a.limit and emitted >= a.limit:
                continue
            rec = dict(c, source="nepalyp", country="NP", ledger_id=f"nepalyp:{c['id']}", posted=d.isoformat() if d else None)
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
        nxt = NEXT.search(page)
        url = BASE + nxt.group(1) if nxt else None
    top = ", ".join(f"{p} {n}" for p, n in posters.most_common(5))
    note(f"{pages} page(s) read by rel=\"next\", {len(unread)} unread; {len(seen)} distinct ({dup} repeated), {missed} card(s) "
         f"that do not read; {old} shown as posted a month or more ago (no close date is written; emitted, a listed advert is "
         f"taken as open); by poster account: {top}{' …' if len(posters) > 5 else ''} ({len(posters)} account(s)); "
         f"**{emitted} emitted**, the page states «We found {count} job offers».")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="NepalYP Jobs: /jobs/all and each rel=next page it writes.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /jobs/all by rel=next and emit every card")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
