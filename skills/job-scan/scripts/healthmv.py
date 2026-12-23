#!/usr/bin/env python3
"""Ministry of Health, Family and Welfare (`health.gov.mv/en/jobs`, Maldives) — the ministry's own open posts.

  healthmv.py list [--limit N] [--days D]

THE LIST (#2724): the ministry publishes its vacancies, and those of the bodies under it (HPA,
MFDA, the councils, the regional health services), on `/en/jobs`, four cards a page, newest
first. The same list also carries interview results, screening and score sheets and demand
letters. `?expiry_status=active` keeps those too: they have no deadline, so they never expire
(73 pages on 2026-12-22). The form's `category` filter does not find the vacancies either: Full
Time and Contract both answered «No results found» while an open vacancy was on the list
(2026-12-22, 11:15–11:16Z).

WHAT TELLS A VACANCY APART: its card shows the time left, a stopwatch icon then «… from now».
A result or a sheet shows none. So the walk keeps the cards whose countdown runs, and counts the
others as set aside.

WHERE IT STOPS: the list is newest first, and nothing marks its last open post. The walk stops
at the first page whose cards are all older than `--days` (90 by default): **partial by design**,
and the window is said on every run. A post published earlier and still open is not read.

THE RULES: `User-agent: *` / `Disallow:` (empty), read 2026-12-22. THE TERMS: neither root
(`/dv`, `/en`) links any, only a copyright line (`none-found`, 2026-12-22).

THE RECORD: address `/en/jobs/<slug>` (never opened), title, the IUL reference, the day posted,
and the time left as the card says it (`closes_in`), with no date computed from it.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "health.gov.mv"
BASE = f"https://{HOST}"
LIST = f"{BASE}/en/jobs?expiry_status=active"
PAGE_URL = re.compile(re.escape(LIST) + r"(?:&page=([2-9]|[1-9]\d{1,2}))?")
MAX_PAGES = 80
DAYS = 90

CARD = re.compile(r'<a\b[^>]*\bhref="?(https://health\.gov\.mv/en/jobs/[a-z0-9-]+)"?\s*>(.*?)</a>', re.S)
DAY = re.compile(r'<span class="fs-6">\s*([^<]+?)\s*</span>')
REF = re.compile(r'<span class="ps-3">\s*([^<]+?)\s*</span>')
LEFT = re.compile(r'fa-stopwatch[^>]*>\s*</i>\s*<span[^>]*>\s*([^<]+?)\s*</span>')
TITLE = re.compile(r'<p class="m-0 fs-5 fw-bold">\s*(.*?)\s*</p>', re.S)
SIDE = re.compile(r'<select[^>]*\bname="expiry_status"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-22.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "closes_in"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[healthmv] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(n):
    return LIST if n == 1 else f"{LIST}&page={n}"


def fetch(url):
    if not PAGE_URL.fullmatch(url):
        die(f"{url}: not a page of the open list — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def day(raw):
    try:
        return datetime.datetime.strptime((raw or "").strip(), "%d %B %Y").date()
    except ValueError:
        return None


def cards(body):
    """`[(url, posted date or None, ref, time left or None, title)]` of the page, in order."""
    out = []
    for m in CARD.finditer(body or ""):
        b = m.group(2)
        d, r, left, t = DAY.search(b), REF.search(b), LEFT.search(b), TITLE.search(b)
        out.append((m.group(1), day(d.group(1)) if d else None, text(r.group(1)) if r else None,
                    text(left.group(1)) if left else None, text(t.group(1)) if t else None))
    return out


def record(url, posted, ref, left, title):
    slug = url.rsplit("/", 1)[1]
    return {
        "source": "healthmv", "country": "MV", "ledger_id": f"healthmv:{slug}", "id": slug,
        "url": url, "title": title, "employer": "Ministry of Health, Family and Welfare",
        "reference": ref, "posted": posted.isoformat() if posted else None, "closes_in": left,
    }


def cmd_list(a, get=fetch, today=None):
    today = today or datetime.date.today()
    floor = today - datetime.timedelta(days=a.days)
    out, seen, other, broken, n, ended = [], set(), 0, 0, 0, False
    for n in range(1, MAX_PAGES + 1):
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        if not SIDE.search(body or ""):
            die(f"{url}: HTTP 200 and not the jobs list — the page changed (no status filter).")
        found = cards(body)
        if not found:
            if n == 1:
                die(f"{url}: the list shows no card — the cards changed shape.")
            ended = True
            break
        for url_, posted, ref, left, title in found:
            if not title or posted is None:
                broken += 1
            elif not (left and left.endswith("from now")):
                other += 1
            elif url_ not in seen:
                seen.add(url_)
                out.append(record(url_, posted, ref, left, title))
        if all(p is not None and p < floor for _, p, _, _, _ in found):
            ended = True
            break
        if f"page={n + 1}" not in (body or ""):
            ended = True
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} open post(s) read on {n} page(s), back to {floor.isoformat()} ({a.days} days)"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + ". Partial by design: a post published earlier and still open is not read.")
    if other:
        note(f"{other} card(s) without a running deadline set aside (results, sheets, letters, closed posts).")
    if broken:
        note(f"{broken} card(s) did not read (no title or no date).")
    if not ended:
        note(f"the walk stopped at the {MAX_PAGES}-page bound before the window ended.")
        sys.exit(EXIT_PARTIAL)
    if broken:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Ministry of Health (Maldives): the ministry's open posts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the open posts, newest first, within a window")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--days", type=int, default=DAYS, help=f"how far back to walk (default {DAYS})")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
