#!/usr/bin/env python3
"""India, Internshala (`internshala.com`, Scholiverse Educare) — its job list in its own order, under Claude-User (#2848).

  internshala.py list [--pages N] [--limit N]

THE NAME WE SEND: the rules refuse `/job/…` and query strings to `*`, and to `ClaudeBot` and `Anthropic-AI` they refuse
everything but the blog; a group headed «Allowing user related AI Bots» gives **`Claude-User` `Allow: /`**. Every request
carries Claude-User (our user-driven name, the one the rules open — Q41) and every URL is guarded for `claude-user`.
The terms forbid scraping and every AI use without written consent; the rules allow our name in writing, and the more
permissive text applies (owner, Q52; pilot, 2026-12-23). **If that group goes, the terms apply and the board is off.**

THE ROUTE: `/jobs/`, then `/jobs/page-N/` — about 40 to 50 cards a page in the site's order (fresh posts first, but not sorted by date: the 400
read on 2026-12-23 ran from «Few hours ago» to «3 weeks ago» mixed), pages overlapping by a few cards
(deduplicated by id). The title states the count («6123 Jobs» on 2026-12-23, 154 pages). A run reads the first
`--pages` (default 10) and sets what it read against the stated count.

THE RECORD (the card only — no job page is opened): id, address (`/job/detail/<slug>`), title, employer, places, the
salary as printed with its range in INR a year, experience, the card's age as printed («4 days ago»), country IN.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "internshala.com"
LIST = f"https://{HOST}/jobs/"
AGENTS = ("claude-user",)            # Q41: the name the rules open the job pages to, and the one we send
_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[internshala] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}page-{n}/"


def is_list(url):
    return url == LIST or re.fullmatch(re.escape(LIST) + r"page-([2-9]|[1-9]\d{1,3})/", url or "") is not None


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if a.get("group") != "claude-user":
        die(f"{url}: the rules no longer name Claude-User (group `{a.get('group')}`): the publisher's terms forbid "
            "automated access, and only that group allowed it (Q52) — the board is off; never sent", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the job list — never sent", EXIT_REFUSED)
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


def stated(body):
    m = re.search(r"(\d[\d,]{0,9}) Jobs", text(body) or "")
    return int(m.group(1).replace(",", "")) if m else None


def amounts(s):
    got = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]{2,12}", s or "")]
    return (got[0], got[-1]) if got else (None, None)


def cards(body):
    """`[(id, record or None)]` in page order — job cards only."""
    out = []
    for blk in re.split(r'<div class="container-fluid individual_internship', body or "")[1:]:
        m = re.search(r'internshipId="(\d{1,12})" employment_type="job"', blk)
        if not m:
            continue
        ident = m.group(1)
        t = re.search(r'<a class="job-title-href"[^>]*href="(/job/detail/[a-z0-9-]{1,400})"[^>]*>(.*?)</a>', blk, re.S)
        title = text(t.group(2)) if t else None
        employer = text((re.search(r'<p class="company-name">(.*?)</p>', blk, re.S) or [0, ""])[1])
        if not (t and title and employer):
            out.append((ident, None))
            continue
        places = [text(a) for a in re.findall(r"<a[^>]*>(.*?)</a>",
                                              (re.search(r'class="row-1-item\s+locations">(.*?)</p>', blk, re.S) or [0, ""])[1], re.S)]
        salary = text((re.search(r'<i class="ic-16-money"></i>\s*<span class="desktop">(.*?)</span>', blk, re.S) or [0, ""])[1])
        low, high = amounts(salary)
        out.append((ident, {
            "source": "internshala", "ledger_id": f"internshala:{ident}", "id": ident, "url": f"https://{HOST}{t.group(1)}",
            "title": title, "employer": employer, "places": [p for p in places if p],
            "salary": salary, "salary_min": low, "salary_max": high, "salary_currency": "INR" if low else None,
            "salary_period": "year" if low else None,
            "experience": text((re.search(r'<i class="ic-16-briefcase"></i>\s*<span>(.*?)</span>', blk, re.S) or [0, ""])[1]),
            "age": text((re.search(r'<i class="ic-16-reschedule"></i>\s*<span>(.*?)</span>', blk, re.S) or [0, ""])[1]),
            "country": "IN",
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
        if not got and said is None:
            die(f"{url}: HTTP 200, no «N Jobs» and no job card — the page changed.")
        for ident, r in got:
            if ident in seen:
                continue
            seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if not got:
            why = "the end of the list"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} job(s) read on {n} page(s) in the site's order, against {said if said is not None else 'no'} stated; "
         f"stopped at {why}" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title, address or employer).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="India, Internshala: the first pages of its jobs, under Claude-User (Q41/Q52).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first pages of the job list")
    s_.add_argument("--pages", type=int, default=10, help="stop after this many pages (default 10)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
