#!/usr/bin/env python3
"""My Job Concierge (`lr.myjobconcierge.com`, Liberia): the Liberia instance of a job aggregator, read on its own list.
Issue #2762.

  myjobconcierge.py list [--limit N]

THE RULES (`robots.txt`, 200, 2 120 B, 2026-12-23): every named AI agent and `*` get `Allow: /` with `/admin/`,
`/api/`, `/accounts/`, `/checkout/` refused. So the JSON API is never asked; the HTML list is. No crawl delay; 2 s is ours.

THE TERMS (`/terms/`, «Last updated: 28 April 2026», read 2026-12-23 before any list page): nothing on robots, scraping
or automated access. «Attempt to reverse-engineer, copy, or resell any part of the platform» limits copying and reselling,
not reading. `no-clause`.

THE LIST: `/jobs/` (linked from `/`) states «N jobs found in Liberia» and shows every card on one page (6 on 2026-12-23,
no pager). A card `<a href="/jobs/<slug>/" class="job-card">` gives the title, the company, maybe a place, a relative age
(«2 days, 22 hours ago», «1 month ago») and maybe «Deadline: Mon D, YYYY». The run compares the cards with the stated
number; a card whose deadline has passed is stale, counted and not emitted. The offer pages are not read.

THE RECORD: the slug (the ledger key), the offer page, title, company, place, the age as the page says it, the deadline.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "lr.myjobconcierge.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
CARD_RE = re.compile(r'(?s)<a href="/jobs/([A-Za-z0-9][A-Za-z0-9_-]*)/" class="job-card">(.*?)</a>')   # slugs end in upper hex
STATED_RE = re.compile(r"(\d[\d,]*)\s+jobs?\s+found\s+in\s+Liberia")
DEADLINE_RE = re.compile(r"Deadline:\s*([A-Z][a-z]{2}) (\d{1,2}), (\d{4})")
MONTHS = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[myjobconcierge] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url != LIST:
        die(f"{url}: only {LIST} is read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def field(card, cls):
    m = re.search(r'(?s)class="%s">(.*?)</' % re.escape(cls), card)
    return (text(m.group(1)) or None) if m else None


def deadline(card):
    m = DEADLINE_RE.search(text(card))
    if not m or m.group(1) not in MONTHS:
        return None
    try:
        return dt.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    except ValueError:
        return None


def cards(page):
    """Each card once, in the page's order: (slug, title, company, place, age, deadline)."""
    out, seen = [], set()
    for slug, body in CARD_RE.findall(page):
        if slug not in seen:
            seen.add(slug)
            out.append((slug, field(body, "job-title"), field(body, "company-name"), field(body, "location"),
                        field(body, "posted-time"), deadline(body)))
    return out


def stated(page):
    m = STATED_RE.search(text(page))
    return int(m.group(1).replace(",", "")) if m else None


def cmd_list(a, today=None):
    today = today or dt.date.today()
    code, page = request(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL)
    n, found = stated(page), cards(page)
    if n is None:
        die(f"{LIST}: HTTP 200 but no «N jobs found in Liberia» — the page changed shape; INDETERMINATE.", EXIT_PARTIAL)
    if not found:
        if n == 0:
            note("the list states «0 jobs found in Liberia» and shows no card: a stated zero")
            return
        die(f"{LIST}: the list states {n} but no card was read — INDETERMINATE, not a zero.", EXIT_PARTIAL)
    emitted, stale, bad = 0, 0, 0
    for slug, title, company, place, age, due in found:
        if not title:
            bad += 1
            continue
        if due and due < today:
            stale += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps({"source": "myjobconcierge", "country": "LR", "ledger_id": f"myjobconcierge:{slug}", "id": slug,
                          "url": f"{BASE}/jobs/{slug}/", "title": title, "company": company, "location": place,
                          "posted_ago": age, "deadline": due.isoformat() if due else None}, ensure_ascii=False))
        emitted += 1
    word = "equal" if len(found) == n else "NOT equal"
    note(f"{len(found)} card(s) read, the list states {n} — {word}. {emitted} emitted, {stale} past their deadline (not "
         f"emitted), {bad} without a title")
    if bad or len(found) != n:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="My Job Concierge, Liberia — the jobs list. Issue #2762.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every card on the list, compared with the stated number")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
