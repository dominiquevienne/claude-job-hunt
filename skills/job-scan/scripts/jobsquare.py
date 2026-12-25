#!/usr/bin/env python3
"""Jobsquare (`www.jobsquare.ma`, Morocco), read on its own list or on a city page its home page links, against the
count each states. Issue #2809.

  jobsquare.py list [--city laayoune|dakhla] [--limit N]

THE RULES (`robots.txt`, 200, 5 005 B, 2026-12-23): a group names Claude-User and allows `/`; CV pages, search
parameters (`searchID`, `backPage`, `user_group_id`), admin and listing-editing paths are refused. `?page=N` is
not. No crawl delay; 2 s is ours.

THE TERMS (`/terms-of-use/`, «mise à jour : 12/12/2026», read 2026-12-23 before any list): §2 allows consulting the
content and «une copie unique à des fins strictement personnelles et non commerciales»; §3 forbids disrupting or
overloading the site, and nothing names robots, scraping or automated access. `/mentions-legales/` forbids
«reproduction ou réutilisation du contenu du site sans autorisation écrite préalable». `personal-use`: the user reads
for their own job search, one copy, nothing republished.

THE LIST: `/jobs/` (the whole board) or `/cities/emploi-<city>/` (linked from `/`) states «N offres disponibles» and
shows 20 cards a page; the pager links `?page=K` in a window, so the walk follows `?page=K+1` while the page it is on
links it. A card is `<div class="sj-job-card" id="<id>">` with the title, the company, the place
(«City, Region, Maroc») and the date it shows (dd/mm/yyyy). There is no closing date: a card dated more than 60 days
ago is emitted and counted as likely stale.

WESTERN SAHARA: `--city laayoune` and `--city dakhla` read the two city pages the home page links for the territory.
The board files them under Morocco's regions; the record keeps the place as written and sets `country` to `EH` only
for a card whose place names Laâyoune-Sakia El Hamra or Dakhla-Oued Ed-Dahab, `MA` otherwise.

THE RECORD: the offer id (the ledger key), the offer page, title, company, place, contract type, date shown, country.
The card's description excerpt is not kept.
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

HOST = "www.jobsquare.ma"
BASE = f"https://{HOST}"
LISTS = {None: f"{BASE}/jobs/", "laayoune": f"{BASE}/cities/emploi-laayoune/", "dakhla": f"{BASE}/cities/emploi-dakhla/"}
EH_RE = re.compile(r"(?i)La[aâ]youne-Sakia El Hamra|Dakhla-Oued Ed-Dahab")
CARD_RE = re.compile(r'(?s)<div class="sj-job-card" id="(\d+)">.*?(?=<div class="sj-job-card" id=|\Z)')
JOB_RE = re.compile(r"^https://www\.jobsquare\.ma/job/(\d+)/[^\"\s/?#]+/$")
STATED_RE = re.compile(r"(\d[\d\s\u00a0\u202f]*)\s+offres?\s+disponibles?")
PAGE_RE = re.compile(r"^\?page=(\d{1,3})$")
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
PER_PAGE = 20
MAX_PAGES = 120
STALE_DAYS = 60
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobsquare] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def allowed_url(url):
    base, _, query = url.partition("?")
    return base in LISTS.values() and (not query or PAGE_RE.match("?" + query) is not None)


def request(url):
    if not allowed_url(url):
        die(f"{url}: only a list this adapter names, and its own `?page=K`, is read — never sent", EXIT_REFUSED)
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


def stated(page):
    m = STATED_RE.search(text(re.sub(r"(?s)<script.*?</script>", " ", page or "")))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cards_of(page):
    return [(m.group(1), m.group(0)) for m in CARD_RE.finditer(page or "")]


def links_page(page, k):
    return f'href="?page={k}"' in (page or "")


def shown_date(s):
    m = re.search(r"(\d{2})/(\d{2})/(\d{4})", s or "")
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def card(jid, block):
    m = re.search(r'(?s)<div class="sj-card-title">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', block)
    if not m or not JOB_RE.match(m.group(1)) or JOB_RE.match(m.group(1)).group(1) != jid:
        return None
    company = re.search(r'(?s)<div class="sj-card-company">\s*<a[^>]*>(.*?)</a>', block)
    place = re.search(r'<span class="sj-card-tag sj-loc">([^<]*)</span>', block)
    kind = re.search(r'<span class="sj-card-tag sj-type">([^<]*)</span>', block)
    shown = re.search(r'<span class="sj-card-date">([^<]*)</span>', block)
    where = text(place.group(1)) if place else None
    return {"source": "jobsquare", "country": "EH" if where and EH_RE.search(where) else "MA",
            "ledger_id": f"jobsquare:{jid}", "id": jid, "url": m.group(1), "title": text(m.group(2)) or None,
            "company": (text(company.group(1)) or None) if company else None, "location": where,
            "employment_type": (text(kind.group(1)) or None) if kind else None,
            "posted": shown_date(shown.group(1)) if shown else None}


def cmd_list(a):
    on = today()
    first_url = LISTS[a.city]
    code, page = request(first_url)
    if code != 200:
        die(f"{first_url}: HTTP {code}", EXIT_PARTIAL)
    n = stated(page)
    if n is None:
        die(f"{first_url}: HTTP 200 but no «N offres disponibles» — the page changed shape; INDETERMINATE.", EXIT_PARTIAL)
    if n > MAX_PAGES * PER_PAGE:
        die(f"{first_url}: the list states {n}, over the {MAX_PAGES * PER_PAGE} this adapter walks — not walked.", EXIT_PARTIAL)
    blocks, gaps, k = cards_of(page), [], 1
    if not blocks and n:
        die(f"{first_url}: the list states {n} but no card was read — INDETERMINATE, not a zero.", EXIT_PARTIAL)
    while links_page(page, k + 1) and k < MAX_PAGES:
        k += 1
        code, page = request(f"{first_url}?page={k}")
        got = cards_of(page) if code == 200 else []
        if code != 200 or not got:
            gaps.append(f"page {k} ({code}, {len(got)} card(s))")
            break
        blocks += got
    seen, emitted, stale, bad, undated, eh = set(), 0, 0, 0, 0, 0
    for jid, block in blocks:
        r = card(jid, block)
        if r is None or not r["title"]:
            bad += 1
            continue
        if jid in seen:
            continue
        seen.add(jid)
        if r["posted"] is None:
            undated += 1
        elif (on - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
            stale += 1                       # emitted all the same, and said: no closing date is shown
        eh += r["country"] == "EH"
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    word = "equal" if len(seen) == n else "NOT equal"
    note(f"{first_url}: {k} page(s), {len(seen)} distinct offer(s) read, the list states {n} — {word}. {emitted} emitted "
         f"({stale} shown more than {STALE_DAYS} days ago, likely stale; {undated} undated), {bad} card(s) that do not "
         f"read; {eh} placed in Western Sahara (EH)")
    if gaps:
        note("gaps: " + "; ".join(gaps))
    if gaps or bad or len(seen) != n:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobsquare — the list or a city page, against its stated count. Issue #2809.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every offer on the list, or on one city page the home page links")
    s.add_argument("--city", choices=sorted(k for k in LISTS if k), help="a city page linked from the home page")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
