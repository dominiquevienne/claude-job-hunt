#!/usr/bin/env python3
"""Jordan Jobs Network (`jordanjobs.net`, «شبكة الوظائف الأردنية», Jordan) — the list its own
site renders, read against the count it states (#1901).

  jordanjobs.py jobs [--max-pages 400] [--limit N]

THE LIST: `/ar/jo/jobs?page=N`, twelve `article.jj-job` cards a page, each with the advert's
address (`/ar/jo/job/<slug>`), its title, the employer, the place («العقبة، الأردن»), the
type and an age label, not carried (below). The summary states the total
(`#jj-results-summary`, «2,016 وظيفة حسب بحثك» on 2026-12-09). The pager is a sliding
window that never names its last page, so the walk stops at the first page that brings
nothing new and is read against that count.

IT REPUBLISHES SAJJIL (#1790), BY SAJJIL'S OWN ID: a slug `sajjil-<id>` is the Ministry
platform's opportunity `<id>` — 17 of 17 feed items matched the `sajjil.py` run of
2026-12-08 by id and employer. Those rows are EMITTED with `same_as: "sajjil:<id>"`, the
ledger id `sajjil.py` gives the same advert, so a sweep running both boards can drop the
duplicate; they are never silently skipped. Slugs `marriott-<id>` are Marriott's careers,
named in `republished_from`; the rest are the site's own adverts.

NO CLOSING DATE ON THE SITE'S OWN ADVERTS: their JobPosting carries `datePosted` and no
`validThrough` (measured on two, 2026-12-09); the Sajjil re-posts carry Sajjil's. The list
is the site's own statement of what is open.

THE LIST'S AGE LABEL IS NOT CARRIED: a card read «منذ 6 سنوات» (six years ago) whose
advert's JobPosting says `datePosted` 2025-10-17 and `validThrough` 2027-03-01, with
«قدّم الآن» on the page (2026-12-09). A field measured false is not emitted.

The list carries no advert body, so no contact is carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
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

BOARD, HOST, COUNTRY = "jordanjobs", "jordanjobs.net", "JO"
LIST = f"https://{HOST}/ar/jo/jobs"
CARD = re.compile(r'(?s)<article class="jj-job[^"]*">(.*?)</article>')
LINK = re.compile(r'<h3 class="jj-job-title"><a href="(https?://jordanjobs\.net/ar/jo/job/([^"/?#]+))">(.*?)</a>', re.S)
COMPANY = re.compile(r'(?s)<span class="jj-job-company">(.*?)</span>')
META = re.compile(r'(?s)<ul class="jj-job-meta">(.*?)</ul>')
STATED = re.compile(r'id="jj-results-summary"[^>]*>\s*<strong>([\d,٬]+)</strong>')
SAJJIL = re.compile(r"^sajjil-(\d+)$")
MARRIOTT = re.compile(r"^marriott-(\d+)$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1901: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-09:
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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "ar-JO,ar;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def stated(page):
    m = STATED.search(page)
    return int(re.sub(r"[,٬]", "", m.group(1))) if m else None


def record(card):
    """The row one card gives, or None when the card has no advert link or no title."""
    m = LINK.search(card)
    if not m:
        return None
    url, slug, title = m.group(1), urllib.parse.unquote(m.group(2)), text(m.group(3))
    if not title:
        return None
    c = COMPANY.search(card)
    meta = [text(li) for li in re.findall(r"(?s)<li>(.*?)</li>", (META.search(card) or [None, ""])[1])]
    rec = {"source": BOARD, "country": COUNTRY, "ledger_id": f"{BOARD}:{slug}", "id": slug,
           "url": url, "title": title, "company": text(c.group(1)) if c else None,
           "place": meta[0] if len(meta) > 0 else None,
           "employment_type": meta[1] if len(meta) > 1 else None}
    s = SAJJIL.match(slug)
    if s:
        rec["same_as"] = f"sajjil:{s.group(1)}"
        rec["republished_from"] = "sajjil.gov.jo"
    elif MARRIOTT.match(slug):
        rec["republished_from"] = "Marriott careers"
    return rec


def cmd_jobs(a, get=fetch):
    seen, emitted, bad, pages, total, failed = set(), 0, 0, 0, None, None
    kinds = {"sajjil": 0, "marriott": 0, "own": 0}
    ended = recovered = 0

    def walk(n, catch_up=False):
        """Read pages from n on; returns how many new adverts the walk found."""
        nonlocal emitted, bad, pages, total, failed, ended
        found = 0
        while True:
            url = page_url(n)
            code, page = get(url)
            if code is None:
                code, page = get(url)
            if code == 404 and n > 1 and not catch_up:
                ended = n           # 2026-12-09: page 169 of 168 answers 404 — the list's end
                return found
            if code != 200:
                if not catch_up:
                    failed = f"page {n}: " + (f"HTTP {code}" if code else f"no answer twice ({page})")
                return found
            if total is None:
                total = stated(page)
            pages += 1
            cards = CARD.findall(page)
            if not cards:
                if n == 1 and not catch_up:
                    die(f"{url}: no `article.jj-job` on the first page — the page changed.", EXIT_PARTIAL)
                return found
            new = 0
            for card in cards:
                rec = record(card)
                if rec is None:
                    if not catch_up:
                        bad += 1
                    continue
                if rec["id"] in seen:
                    continue
                seen.add(rec["id"])
                new += 1
                if a.limit and emitted >= a.limit:
                    continue
                kinds["sajjil" if "same_as" in rec else "marriott" if rec.get("republished_from") else "own"] += 1
                print(json.dumps(rec, ensure_ascii=False))
                emitted += 1
            found += new
            if not new or (a.limit and emitted >= a.limit):
                return found
            if n >= a.max_pages:
                failed = failed or f"--max-pages {a.max_pages} reached"
                return found
            n += 1

    walk(1)
    # The list slides while it is walked: adverts posted meanwhile land on page 1, already
    # read, and push cards one page down to be read twice (19 of 2 016 on 2026-12-09). One
    # closing re-read from page 1, while it brings new adverts, recovers them.
    if not a.limit and total is not None and total > len(seen) and not failed:
        recovered = walk(1, catch_up=True)
    gap = None if total is None or a.limit else total - len(seen)
    note(f"{pages} page(s)" + (f", page {ended} answered 404 (the list's end)" if ended else "")
         + (f"; the closing re-read from page 1 found {recovered} posted during the walk" if recovered else "")
         + f"; {len(seen)} distinct, {emitted} emitted, {bad} unreadable — "
         f"{kinds['sajjil']} Sajjil re-posts (same_as sajjil:<id>), {kinds['marriott']} Marriott "
         f"re-posts, {kinds['own']} the site's own"
         + (f"; stopped: {failed}" if failed else "")
         + ("; the site states no total." if total is None else
            f"; the site states {total}: " + ("equal." if gap == 0 else
                                               f"**{gap:+d} against what was read.**" if gap is not None else "not compared (--limit).")))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or (gap is not None and gap > 0) or total is None and not a.limit:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jordan Jobs Network (Jordan)'s open adverts, through the list its own site renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list renders, read against the count it states")
    j.add_argument("--max-pages", type=int, default=400)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
