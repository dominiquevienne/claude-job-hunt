#!/usr/bin/env python3
"""Vacancy Mail (`vacancymail.co.zw`, Zimbabwe) — the list its own site renders, every page its
pager names, each advert's closing date read off its card (#1913).

  vacancymail.py jobs [--max-pages 200] [--limit N]

THE LIST: `/jobs/?page=N`, ten `a.job-listing` cards a page (2026-12-09). Each card carries
the advert's address (`/jobs/<slug>-<id>/`), its title, a summary, the place, «Expires
18 Dec 2026», the type, the salary and «Posted …». The pager names its last page (51 on
2026-12-09); the list states no total, so the walk is read against the pager.

THE CLOSING DATE IS ON THE CARD: a card past it is never emitted, and counted as expired.
A card without one is emitted with `closes: None` and counted.

THE RULES (2026-12-09) are seven `Disallow` with no `User-agent` line. `_robots` opens `/`
and `/jobs/`, and returns indeterminate on the written paths (`/candidate/`,
`/vacancy/apply/`, …), which this adapter never requests.

The summary is scrubbed of e-mail addresses and telephone numbers, declared in
`withheld_fields`.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

BOARD, HOST, COUNTRY = "vacancymail", "vacancymail.co.zw", "ZW"
LIST = f"https://{HOST}/jobs/"
CARD = re.compile(r'(?s)<a href="(/jobs/([^"/?#]+)/)" class="job-listing">(.*?)</a>')
TITLE = re.compile(r'(?s)<h3 class="job-listing-title">(.*?)</h3>')
SUMMARY = re.compile(r'(?s)<p class="job-listing-text">(.*?)</p>')
FOOTER = re.compile(r'(?s)<div class="job-listing-footer">(.*?)</div>')
EXPIRES = re.compile(r"^Expires\s+(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?\s+(\d{4})$")
POSTED = re.compile(r"^Posted\s+(.+)$")
# A footer item is named by its icon, never by its position (a card without a place would
# otherwise shift every field): location-on, business-center, account-balance-wallet;
# access-time carries both «Expires …» and «Posted …».
ITEM = re.compile(r'(?s)<li>\s*<i class="icon-material-outline-([a-z-]+)"></i>(.*?)</li>')
PAGER = re.compile(r'href="\?page=(\d+)"')
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug",
                                        "sep", "oct", "nov", "dec"), 1)}
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\+?\d[\d\s().\-]{7,}\d", not_after="$€", seven=True)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1913: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-09:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    if not s:
        return None
    s = MAIL_RE.sub("[e-mail withheld]", s)
    return PHONE_RE.sub("[telephone withheld]", s).strip() or None


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def last_page(page):
    nums = [int(n) for n in PAGER.findall(page)]
    return max(nums) if nums else None


def closes(item):
    """`Expires 18 Dec 2026` -> '2026-12-18', None when the item is not that shape."""
    m = EXPIRES.match(item)
    if not m or m.group(2).lower() not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    except ValueError:
        return None


def record(path, slug, body):
    """The row one card gives, or None when it has no title."""
    t = TITLE.search(body)
    title = text(t.group(1)) if t else None
    if not title:
        return None
    s = SUMMARY.search(body)
    items = [(icon, text(v)) for icon, v in ITEM.findall((FOOTER.search(body) or [None, ""])[1])]
    by = lambda name: next((v for icon, v in items if icon == name and v), None)
    expiry = next((closes(v) for _, v in items if v.startswith("Expires")), None)
    posted = next((POSTED.match(v).group(1) for _, v in items if POSTED.match(v)), None)
    rec = {"source": BOARD, "country": COUNTRY, "ledger_id": f"{BOARD}:{slug}", "id": slug,
           "url": f"https://{HOST}{path}", "title": title,
           "place": by("location-on"), "employment_type": by("business-center"),
           "salary_as_written": by("account-balance-wallet"),
           "closes": expiry, "posted_as_stated": posted,
           "summary": scrub(text(s.group(1))) if s else None}
    rec["withheld_fields"] = taken(rec) or None
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    return rec


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    seen, emitted, bad, expired, undated, pages, last, failed = set(), 0, 0, 0, 0, 0, None, None
    n = 1
    while True:
        url = page_url(n)
        code, page = get(url)
        if code is None:
            code, page = get(url)
        if code != 200:
            failed = f"page {n}: " + (f"HTTP {code}" if code else f"no answer twice ({page})")
            break
        last = max(last or 0, last_page(page) or 1)
        pages += 1
        cards = CARD.findall(page)
        if not cards:
            if n == 1:
                die(f"{url}: no `a.job-listing` on the first page — the page changed.", EXIT_PARTIAL)
            break
        for path, slug, body in cards:
            rec = record(path, slug, body)
            if rec is None:
                bad += 1
                continue
            if slug in seen:
                continue
            seen.add(slug)
            if rec["closes"] is None:
                undated += 1
            elif rec["closes"] < today:
                expired += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if n >= last or (a.limit and emitted >= a.limit):
            break
        if n >= a.max_pages:
            failed = f"--max-pages {a.max_pages} reached"
            break
        n += 1
    short = (last or 0) - pages if not a.limit else 0
    note(f"{pages} page(s) of the {last} the pager names; {len(seen)} distinct, {emitted} emitted, "
         f"{expired} past their closing date (not emitted), {undated} without one (emitted), "
         f"{bad} unreadable" + (f"; stopped: {failed}" if failed else "")
         + (f". **{short} page(s) of the pager not read.**" if short > 0 else ".")
         + " The list states no total.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Vacancy Mail (Zimbabwe)'s open adverts, through the list its own site renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert on every page the pager names; none past its closing date")
    j.add_argument("--max-pages", type=int, default=200)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
