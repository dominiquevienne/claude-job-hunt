#!/usr/bin/env python3
"""Built In (United States) — the public list of tech and startup jobs on `builtin.com/jobs` (#2910).

  builtin.py jobs [--pages N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated access in writing (terms § 3 (f), quoted in
`REFUSED`). The adapter sends nothing — not even for `robots.txt` — until the user writes
`boards.builtin.terms_acknowledged: true` in their own `config.yml` (owner's rule of 2026-12-10,
#2273; written for this board under Q56, 2026-12-14: one reading of a few pages to build an
adapter that ships off).

THE LIST

`/jobs` is server-rendered: 21 cards a page, each `<div id="job-card-<id>">` with the company
(`data-id="company-title"`), the title link `/job/<slug>/<id>` (`data-id="job-card-title"`), an
age («37 Minutes Ago», «Reposted Yesterday») and facts after Font Awesome icons: `fa-house-building`
(In-Office, Hybrid, Remote or Hybrid), `fa-location-dot` (a place, or «N Locations» with the
places in the tooltip `data-bs-title`), `fa-sack-dollar` (salary as shown) and `fa-trophy`
(seniority). The page carries an `ItemList` whose `numberOfItems` is the cards of THIS page, not
a board total; no total is stated anywhere. The pager links `/jobs?page=N`, up to page 1000.

Measured 2026-12-26 on the one page fetched while building this adapter: 21 cards, 21 items in
the `ItemList`, links to pages 2–5 and 1000; every place in the USA. **No adapter run was made
against the host.**

A DECLARED SAMPLE: with no stated total and a thousand pages, a run reads `--pages` pages (default
3), following `?page=N+1` only when the page links it, and says so. The description is never
carried (the `ItemList` holds a summary written by the site). An e-mail address or a telephone
number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a card with no title link, a page whose cards fall short of its own
`numberOfItems`, or a linked page that fails. A first page with no card is a misreading.

The rules (2026-12-25): `robots.txt` opens `/` to both our tokens; `/jobs` permitted with
`certain: True`, no `Crawl-delay`; the adapter paces itself at 2 s.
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "builtin.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
SOURCE_NAME = "Built In"
DEFAULT_PAGES = 3

CARD_SPLIT = re.compile(r'(?=<div id="job-card-\d+")')
CARD_ID = re.compile(r'<div id="job-card-(\d+)"')
TITLE = re.compile(r'<a href="(/job/[^"?#]+/(\d+))"[^>]*data-id="job-card-title"[^>]*>(.*?)</a>', re.S)
COMPANY = re.compile(r'data-id="company-title"[^>]*>\s*<span>(.*?)</span>', re.S)
FACT = re.compile(r'<i class="fa-regular (fa-[a-z-]+) fs-xs text-pretty-blue"></i></div>\s*(?:<div>)?\s*'
                  r'<span([^>]*)>(.*?)</span>', re.S)
AGE = re.compile(r"((?:Reposted )?(?:\d+ (?:Minutes?|Hours?|Days?|Weeks?|Months?) Ago|Yesterday|Today))")
ITEMS = re.compile(r'"@type":"ItemList"[^{}]*?"numberOfItems":(\d+)')
TOOLTIP = re.compile(r'data-bs-title="([^"]*)"')
ICONS = {"fa-house-building": "workplace", "fa-location-dot": "location",
         "fa-sack-dollar": "salary_as_shown", "fa-trophy": "seniority"}

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: a declared sample of `--pages` list pages — never the board.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

REFUSED = {"board": "builtin", "host": "builtin.com", "by": "terms", "clause": "§ 3 (f)",
           "says": "access, use or copy any portion of the Site or Services through the use of bots, spiders, "
                   "scrapers, web crawlers, indexing agents, or other automated devices or mechanisms",
           "note": "the sentence is in the list of what a user of the Site agrees not to do",
           "boards": {"builtin.com": "builtin", "www.builtin.com": "builtin"},
           "at": "https://builtin.com/legal/community-terms-of-use", "read": "2026-12-25"}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[builtin] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, parts.netloc)       # the FIRST line: before the rules file is asked for
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _pace.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "en-US,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def cards(html):
    """The card blocks of a page, each cut before the card's collapsed detail."""
    out = []
    for c in CARD_SPLIT.split(html or "")[1:]:
        k = c.find('id="drop-data-')
        out.append(c[:k] if k > 0 else c)
    return out


def next_page(html, n):
    return f"{LIST}?page={n + 1}" if f'href="/jobs?page={n + 1}"' in (html or "") else None


def places(attrs, shown):
    """The places of a card: the tooltip's list when the card says «N Locations», else the one shown."""
    m = TOOLTIP.search(attrs or "")
    if m:
        inner = htmlmod.unescape(m.group(1))
        got = [text(p) for p in re.findall(r"<div[^>]*>(.*?)</div>", inner, re.S)]
        got = [p for p in got if p]
        if got:
            return got
    return [shown] if shown else []


def record(card):
    """One card → a record, or None when it has no title link."""
    m = TITLE.search(card)
    if not m:
        return None
    path, jid, title = m.group(1), m.group(2), scrub(text(m.group(3)))
    if not title:
        return None
    facts = {}
    for icon, attrs, value in FACT.findall(card):
        if icon in ICONS and ICONS[icon] not in facts:
            facts[ICONS[icon]] = (attrs, text(value))
    loc = places(*facts["location"]) if "location" in facts else []
    cm, age = COMPANY.search(card), AGE.search(card)
    return declare({
        "source": "builtin",
        "country": "US" if loc and all(re.search(r"\b(USA|United States)\b", p) for p in loc) else None,
        "ledger_id": f"builtin:{jid}", "id": jid,
        "url": BASE + path,
        "title": title,
        "employer": scrub(text(cm.group(1))) if cm else None,
        "location": "; ".join(loc) or None,
        "locations": loc,
        "workplace": facts.get("workplace", (None, None))[1],
        "salary_as_shown": facts.get("salary_as_shown", (None, None))[1],
        "seniority": facts.get("seniority", (None, None))[1],
        "age_as_shown": age.group(1) if age else None,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    pages = a.pages if a.pages and a.pages > 0 else DEFAULT_PAGES
    url, n, partial, seen, unread, emitted = LIST, 1, [], set(), 0, 0
    while url and n <= pages:
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"page {n} ({url}) answered HTTP {code}")
            break
        cs = cards(body)
        if n == 1 and not cs:
            die(f"{url}: no job card in {len(body or '')} characters — a misreading, not an empty board.",
                EXIT_PARTIAL)
        items = ITEMS.search(body or "")
        if items and len(cs) < int(items.group(1)):
            partial.append(f"page {n}: {len(cs)} card(s) against its own {items.group(1)} items")
        for c in cs:
            r = record(c)
            if r is None:
                unread += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        url = next_page(body, n)
        n += 1
    if unread:
        partial.append(f"{unread} card(s) with no title link")
    more = " — more pages are linked; the board was not read whole" if url else ""
    note(f"{emitted} offer(s) emitted. {len(seen)} read on {n - 1} page(s), a declared sample of at most "
         f"{pages}{more}. The board states no total.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Built In (US): a declared sample of the public jobs list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help=f"the first --pages pages of the list (default {DEFAULT_PAGES})")
    j.add_argument("--pages", type=int, default=DEFAULT_PAGES)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
