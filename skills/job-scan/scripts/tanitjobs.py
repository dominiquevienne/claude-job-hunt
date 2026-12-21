#!/usr/bin/env python3
"""Tanitjobs (`www.tanitjobs.com`, Tunisia) — the national board's adverts, through the list
its own site renders.

  tanitjobs.py jobs [--limit N]

THE LIST AND ITS COUNT

`/jobs/` is rendered server-side: the count it states («2933 offres disponibles» on
2026-12-08, `<p class="sj-results-count">`), the site's own pager `?page=N`, and 20 cards a
page, `<div class="sj-job-card…" id="N">`. Cards are read only after the results header
(`sj-results-count`); a sponsored block earlier in the page holds no such card.

**Three featured cards open every page** (`sj-job-card sj-featured`, measured 2026-12-08):
- they carry the same markup as the list and an EMPTY date;
- page 1's JSON-LD `ItemList` (pages 2 and after carry none) names the 20 cards after them,
  not them;
- they are real adverts of the same board, so they are emitted once each, deduplicated, with
  `posted: null`, as the board shows them.

THE WALK FALLS SHORT, AND WHY (2026-12-08)

The full walk read 148 pages, 2 895 distinct against «2934 offres» (exit 6). The board's
sitemap (`/sitemap.xml`) names 2 767 adverts: 37 of them never appeared in the walk, and the
union of walk and sitemap is 2 932. **The list shifts while it is paged**, so some adverts
are never served (as #1130 Hanploi). The sort menu that might fix it goes through `searchId`,
which the rules refuse. The run says how many are missing and exits PARTIAL; nothing is
guessed. `jobs` walks the pages until
the stated count is reached or a page brings nothing new.

THE RULES (2026-12-08)

`User-agent: *` gets `Allow: /`; the keyword search (`/*keyword`), the `searchID` lists and
the CV pages are refused, with the site's own reasons written beside them — those paths are
never asked. `/jobs/?page=N` matches none of them, and every URL goes through `allowed()`
first. No `Crawl-delay`: 2 s are ours.

EACH ADVERT

From its card (`<div class="sj-job-card" id="N">`): the advert id, its address `/job/N/<slug>/`,
the title, the employer, the place, the contract, the date («08/12/2026»). The teaser is the
recruiter's text: **counted**, never copied, so no contact can be carried.

**The country is read from the card's own place**, its last segment («…, Tunisie» → TN, «…, Libye» → LY,
«…, Mauritanie» → MR), never assumed (#2635: until 2026-12-21 every record said TN, and page 1 that day held
«Benghazi, Libye»). A place naming no country, or a name not in `COUNTRY`, gives `country: null`; the run's
note counts the countries read and names those places.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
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

HOST = "www.tanitjobs.com"
LIST = f"https://{HOST}/jobs/"
CARD = re.compile(r'(?s)<div class="sj-job-card(?: [^"]*)?" id="(\d+)">(.*?)<a href="[^"]*" class="sj-card-btn">')
TITLE = re.compile(r'(?s)<div class="sj-card-title">\s*<a href="(https://www\.tanitjobs\.com/job/\d+/[^"]*)">(.*?)</a>')
COMPANY = re.compile(r'(?s)<div class="sj-card-company">\s*<a [^>]*>(.*?)</a>')
TAG = re.compile(r'(?s)<span class="sj-card-tag sj-(loc|type)">(.*?)</span>')
DATE = re.compile(r'(?s)<span class="sj-card-date">\s*(\d{2})/(\d{2})/(\d{4})\s*</span>')
DESC = re.compile(r'(?s)<div class="sj-card-desc">(.*?)</div>')
# The country is the last segment of the card's own location («Tunis, Tunis, Tunisie», «Benghazi, Libye»): measured
# 2026-12-21 (#2635), when one card in 23 was Libyan and the search showed Nouakchott. A location naming no country
# («LAMTA , KSIBET EL MEDYOUNI», «Tripoli»: Libya or Lebanon) or a name not here gives `country: null`, and the run's note says it.
COUNTRY = {"tunisie": "TN", "libye": "LY", "mauritanie": "MR", "algérie": "DZ", "algerie": "DZ", "maroc": "MA",
           "france": "FR", "qatar": "QA", "arabie saoudite": "SA", "émirats arabes unis": "AE", "emirats arabes unis": "AE",
           "sénégal": "SN", "senegal": "SN", "côte d'ivoire": "CI", "cote d'ivoire": "CI", "egypte": "EG", "égypte": "EG",
           "cameroun": "CM", "rd congo": "CD", "république démocratique du congo": "CD"}
STATED = re.compile(r'(?s)<p class="sj-results-count">\s*<span>\s*([\d\s,. ]+?)\s*</span>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1787: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[tanitjobs] {msg}", file=sys.stderr)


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
        "Accept-Language": "fr-FR,fr;q=0.9,ar;q=0.8,en;q=0.7"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def stated(page):
    m = STATED.search(page)
    digits = re.sub(r"\D", "", m.group(1)) if m else ""
    return int(digits) if digits else None


def country_of(loc):
    """The ISO2 code of the last segment of the card's location, or None when it names no country this table knows."""
    last = re.split(r",|\s-\s", loc or "")[-1].strip().lower()      # «Tunis, Tunisie» and «Nouakchott - Mauritanie»
    return COUNTRY.get(last)


def cards(page):
    """[(id, record or None)] for the list's cards — those after the results header — in the
    page's order. The sponsored cards before the header are not the list's."""
    out = []
    at = page.find('class="sj-results-count"')
    for jid, body in CARD.findall(page[at:] if at >= 0 else ""):
        t = TITLE.search(body)
        title = text(t.group(2)) if t else ""
        if not title:
            out.append((jid, None))
            continue
        tags = {k: text(v) for k, v in TAG.findall(body)}
        co = COMPANY.search(body)
        d = DATE.search(body)
        desc = DESC.search(body)
        out.append((jid, {
            "source": "tanitjobs", "country": country_of(tags.get("loc")),
            "ledger_id": f"tanitjobs:{jid}", "id": jid, "url": t.group(1),
            "title": title,
            "employer": text(co.group(1)) if co else None,
            "location": tags.get("loc") or None,
            "contract": tags.get("type") or None,
            "posted": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else None,
            # the recruiter's teaser: counted, never copied
            "description_chars": len(text(desc.group(1))) if desc else 0,
        }))
    return out


def cmd_jobs(a, get=fetch):
    seen, emitted, bad, pages, total, failed = set(), 0, 0, 0, None, None
    places, unnamed = collections.Counter(), collections.Counter()
    n = 1
    while True:
        url = page_url(n)
        code, page = get(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if total is None:
            total = stated(page)
            if total is None:
                die(f"{url}: no «N offres disponibles» — the page changed; a misreading, not an "
                    f"empty board.", EXIT_PARTIAL)
        pages += 1
        got = cards(page)
        if not got:
            if n == 1 and total:
                die(f"{url}: «{total} offres disponibles» and no `sj-job-card` — the page changed.",
                    EXIT_PARTIAL)
            break
        new = 0
        for jid, rec in got:
            if rec is None:
                bad += 1
                continue
            if jid in seen:
                continue
            seen.add(jid)
            new += 1
            places[rec["country"]] += 1
            if rec["country"] is None:
                unnamed[rec["location"] or "(no location)"] += 1
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if not new or len(seen) >= total or (a.limit and emitted >= a.limit):
            break
        n += 1
    short = (total or 0) - len(seen) if not a.limit else 0
    note(f"{pages} page(s) read; the list states {total} offres; {len(seen)} distinct, "
         f"{emitted} emitted, {bad} card(s) unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the list states.**" if short > 0 else "."))
    note("countries read from each card's location: " + ", ".join(f"{c or 'none'} {k}" for c, k in places.most_common()))
    if unnamed:
        note(f"{sum(unnamed.values())} location(s) naming no country this script knows (country null): "
             + "; ".join(f"«{l}» {k}" for l, k in unnamed.most_common(10)))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Tanitjobs (Tunisia)'s adverts, through the list its own site renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list states, page by page, against its count")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
