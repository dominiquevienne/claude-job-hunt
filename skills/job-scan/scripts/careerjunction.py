#!/usr/bin/env python3
"""CareerJunction (`www.careerjunction.co.za`, South Africa): the server-rendered results
list, page by page as far as its own pager names.

  careerjunction.py list [--limit N] [--pages N]

THE LIST (#1976)

`/jobs/results` is the search form's own `action` (read on the home page). It is server-rendered,
25 adverts a page, and writes its pager `/jobs/results?page=N`; the adapter reads that FORM on
page 1 before asking any page beyond it, and walks to the highest page number the pages it reads
name (22 on page 1, 2026-12-09). **The site states no total**: the run line prints «emitted N»
next to the pager's last page × 25 and says so. The `?PerPage=100` link is `rel="nofollow"` and
is never followed.

THE RECORD — FROM THE CARD, NO ADVERT PAGE IS READ

Each card (`div.module.job-result`): the `jobId`, the title link `/<slug>-job-<id>.aspx`, the
employer (`h3`), salary as shown, position, place, «Posted DD Mon YYYY» and «Expires in N
days» (the run's date + N gives `closes`). **Expired adverts stay on the list**: measured
2026-12-09, 21 of 538 cards read «Job expired on YYYY/MM/DD» (as old as 2023); their date is
read as `closes` and they are never emitted, counted in the run line. A card whose expiry does
not read is emitted without `closes`, and its phrasing is named. **Only `KEEP` leaves** (#75); no description, no
contact is on the card or read. 2 s between requests; no `Crawl-delay`.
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.careerjunction.co.za"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/results"
PAGER = re.compile(r'href="(?:https://www\.careerjunction\.co\.za)?/jobs/results\?page=(\d+)"')
PER_PAGE = 25
CARD = re.compile(r'<div class="module job-result\s*">(.*?)(?=<div class="module job-result\s*">|\Z)', re.S)
TITLE = re.compile(r'<a\s+jobId="(\d+)"\s+href="(/[^"]*-job-\1\.aspx)"[^>]*>(.*?)</a>', re.S)
EMPLOYER = re.compile(r"<h3>\s*(?:<a [^>]*>)?(.*?)(?:</a>)?\s*</h3>", re.S)
LI = re.compile(r'<li class="(salary|position|location|updated-time|expires)">(.*?)</li>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "salary_as_shown",
        "position", "location", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "careerjunction", "host": "www.careerjunction.co.za", "by": "terms",
           "clause": "«Restrictions on Website usage»",
           "says": "using any robot, spider, other automatic device or manual process to monitor or copy any part "
                   "of the Website",
           "at": "https://www.careerjunction.co.za/about/terms", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[careerjunction] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en-ZA,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def posted_day(s):
    m = re.search(r"Posted (\d{1,2} [A-Z][a-z]{2} \d{4})", s or "")
    try:
        return datetime.datetime.strptime(m.group(1), "%d %b %Y").date().isoformat() if m else None
    except ValueError:
        return None


def closes_day(s, today):
    m = re.search(r"Expires in (\d+) days?", s or "")
    if m:
        return (today + datetime.timedelta(days=int(m.group(1)))).isoformat()
    if re.search(r"Expires today", s or "", re.I):
        return today.isoformat()
    m = re.search(r"Job expired on (\d{4})/(\d{2})/(\d{2})", s or "")   # measured 2026-12-09: 21 of 538 cards
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
        except ValueError:
            return None
    return None


def cards(page, today):
    out = []
    for block in CARD.findall(page):
        t = TITLE.search(block)
        if not t:
            continue
        li = {k: text(v) for k, v in LI.findall(block)}
        e = EMPLOYER.search(block)
        jid = t.group(1)
        out.append({"source": "careerjunction", "country": "ZA", "ledger_id": f"careerjunction:{jid}", "id": jid,
                    "url": BASE + t.group(2), "title": text(t.group(3)) or None,
                    "employer": (text(e.group(1)) if e else "") or None,
                    "salary_as_shown": li.get("salary") or None, "position": li.get("position") or None,
                    "location": li.get("location") or None, "posted": posted_day(li.get("updated-time")),
                    "closes": closes_day(li.get("expires"), today), "_expires": li.get("expires")})
    return out


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    code, page = get(LIST)
    if code != 200 or not cards(page, today):
        die(f"{LIST}: HTTP {code}, no job-result card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    named = {int(n) for n in PAGER.findall(page)}
    if not named:
        die(f"{LIST}: the page no longer writes its pager as `/jobs/results?page=N` — not composed.", EXIT_PARTIAL)
    last, n = max(named), 1
    seen, emitted, dup, unread, odd, expired = set(), 0, 0, [], {}, 0
    stop = False
    while True:
        for rec in cards(page, today):
            if rec["id"] in seen:
                dup += 1
                continue
            seen.add(rec["id"])
            if rec["closes"] is None:
                odd[rec["_expires"]] = odd.get(rec["_expires"], 0) + 1
            elif rec["closes"] < today.isoformat():
                expired += 1
                continue
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            if a.limit and emitted >= a.limit:
                stop = True
                break
        if stop or n >= last or (a.pages and n >= a.pages):
            break
        n += 1
        url = f"{LIST}?page={n}"
        code, page = get(url)
        if code != 200 or not cards(page, today):
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            page = ""
            continue
        last = max([last] + [int(k) for k in PAGER.findall(page)])
    note(f"{n} page(s) read of the {last} the pager names, {len(unread)} unread; {len(seen)} distinct "
         f"({dup} repeated on a later page), {expired} expired (not emitted); **{emitted} emitted**, against the pager's {last} × {PER_PAGE} = "
         f"{last * PER_PAGE} at most — the site states no total."
         + (f" {sum(odd.values())} card(s) whose expiry does not read (no `closes`): "
            + ", ".join(f"«{k}» ×{v}" for k, v in sorted(odd.items(), key=lambda kv: -kv[1])) + "." if odd else ""))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="CareerJunction: the results list, as far as its own pager names, from the cards.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /jobs/results to the last page the pager names")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--pages", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
