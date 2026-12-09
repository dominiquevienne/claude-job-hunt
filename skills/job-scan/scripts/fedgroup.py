#!/usr/bin/env python3
"""Fed Group (`www.fed-group.fr`, France) — the offers of the group's recruitment brands
(Fed Finance, Fed Construction, Fed Engineering, Fed Medical, Fed Legal…). Issue #1113.

  fedgroup.py jobs [--limit N]
  fedgroup.py ad <url>

THE HOST THE COUNTRY PAGE NAMED DOES NOT EXIST

`www.fedgroup.fr` is NXDOMAIN and `fedgroup.fr` is a registrar's parking page (2026-10-09,
2026-12-08). The group's site is **`www.fed-group.fr`**, named by a web search on 2026-12-09
(«Toutes les offres Fed», `/offres`) and confirmed by reading the host itself: its rules
(`User-agent: *`) refuse `/admin` and **every filter and sort parameter** (`brand=`, `query=`,
`location=`, `order=`, `sort=`…, and `page=1` at the end of a URL), no `Crawl-delay`; 2 s are ours.

THE LIST IS SERVED, AND STATES ITS TOTAL

`/offres` is server-rendered: «1220 résultats» (2026-12-09), twelve cards a page, paged by the
site's own links `/offres?page=N` (N ≥ 2; page 1 is `/offres` itself, which is why the rules
refuse `page=1`). No filter is ever sent — the rules' intent is the unfiltered list. `jobs`
walks the pages to the stated total and prints what it read against it.

EACH CARD

`/<brand>/offres/<slug>`; the ledger key is the `-jo-<id>` number when the slug ends with one,
and the slug itself otherwise (425 of the 1 220 paths carry no number, 2026-12-09), the title, the brand (the path's
first segment), the contract, the place, the date the card shows and the salary band when
there is one. **The card's excerpt is never emitted: it names the recruiter in prose** («Je
m'appelle …», measured on the first card read).

`ad <url>`: the advert page's `JobPosting` — `datePosted`, `validThrough`, `employmentType`,
the place and the salary. Its `description` is never emitted, for the same reason.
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
import _ldjson

HOST = "www.fed-group.fr"
BASE = f"https://{HOST}"
LIST = f"{BASE}/offres"
STATED = re.compile(r"offers-results-count'>\s*<strong>\s*([\d\s \xa0.]+)\s*résultats")
LAST = re.compile(r"href=\"/offres\?page=(\d+)\"")
CARD = re.compile(r"(?s)<a class='d-flex justify-content-between offer-list-item' href='(/([a-z0-9-]+)/offres/([a-z0-9-]+))'[^>]*>(.*?)</a>")
JO = re.compile(r"-jo-(\d+)$")
TITLE = re.compile(r"(?s)<h2>(.*?)</h2>")
BADGE = re.compile(r"(?s)<div class='badge( bg-green)?'[^>]*>(.*?)</div>")
MONTHS = {m: i for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                      "septembre", "octobre", "novembre", "décembre"), 1)}
FR_DATE = re.compile(r"^(\d{1,2})\s+([a-zéû]+)\s+(\d{4})$")
CONTRACTS = ("CDI", "CDD", "Intérim", "Interim", "Freelance", "Stage", "Alternance")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working — measured LIVE on 2026-12-09 (see the card).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[fedgroup] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "fr-FR,fr;q=0.9"})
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


def fr_date(s):
    m = FR_DATE.match(s.lower())
    if not m or m.group(2) not in MONTHS:
        return None
    return f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"


def cards_of(page):
    out = []
    for path, brand, slug, body in CARD.findall(page):
        jo = JO.search(slug)
        oid = jo.group(1) if jo else slug      # 425 of 1 220 paths carry no `-jo-<id>` (2026-12-09)
        t = TITLE.search(body)
        if not t or not text(t.group(1)):
            out.append(None)
            continue
        rec = {"source": "fedgroup", "country": "FR", "ledger_id": f"fedgroup:{oid}", "id": oid,
               "url": BASE + path, "title": text(t.group(1)), "brand": brand,
               "contract": None, "location": None, "posted": None, "salary_text": None}
        for green, raw in BADGE.findall(body):
            v = text(raw)
            if green:
                rec["salary_text"] = v or None
            elif fr_date(v):
                rec["posted"] = fr_date(v)
            elif v in CONTRACTS:
                rec["contract"] = v
            elif v and rec["location"] is None:
                rec["location"] = v
        out.append(rec)
    return out


def cmd_jobs(a, get=None):
    get = get or fetch
    seen, twice, bad, pages, n, stated, last, failed = {}, 0, 0, 0, 1, None, None, None
    while True:
        code, page = get(page_url(n))
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if stated is None:
            s = STATED.search(page)
            if not s:
                die(f"{LIST}: no «N résultats» — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
            stated = int(re.sub(r"\D", "", s.group(1)))
            last = max([int(x) for x in LAST.findall(page)] or [1])
        pages += 1
        got = cards_of(page)
        if not got:
            failed = f"page {n}: no card"
            break
        for rec in got:
            if rec is None:
                bad += 1
            elif rec["id"] in seen:
                twice += 1          # the list moved under the walk
            else:
                seen[rec["id"]] = rec
                if not a.limit or len(seen) <= a.limit:
                    print(json.dumps(rec, ensure_ascii=False))
        n += 1
        if n > last or (a.limit and len(seen) >= a.limit):
            break
    emitted = min(len(seen), a.limit) if a.limit else len(seen)
    short = stated - len(seen) if not a.limit else 0
    note(f"{pages} page(s) read of the {last} the list links; it states {stated}; {len(seen)} distinct, {twice} read twice, "
         f"{bad} unreadable card(s), {emitted} emitted" + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the list states.**" if short > 0 else ".")
         + " The card's excerpt is never emitted (it names the recruiter).")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", v or "")
    return m.group(1) if m else None


def cmd_ad(a, get=None):
    get = get or fetch
    parts = urllib.parse.urlsplit(a.url)
    m = re.match(r"^/([a-z0-9-]+)/offres/([a-z0-9-]+)$", parts.path)
    if parts.netloc != HOST or not m:
        die(f"{a.url}: not an advert of {HOST} (`/<brand>/offres/<slug>`).")
    jo = JO.search(m.group(2))
    oid = jo.group(1) if jo else m.group(2)
    code, page = get(a.url)
    if code != 200:
        die(f"{a.url}: HTTP {code}", EXIT_PARTIAL)
    posts = _ldjson.postings(page)
    if not posts:
        die(f"{a.url}: no JobPosting — the page changed; a misreading.", EXIT_PARTIAL)
    p = posts[0]
    loc = p.get("jobLocation")
    loc = loc[0] if isinstance(loc, list) and loc else loc
    addr = (loc or {}).get("address") if isinstance(loc, dict) else None
    print(json.dumps({
        "source": "fedgroup", "country": "FR", "ledger_id": f"fedgroup:{oid}", "id": oid,
        "url": a.url, "brand": m.group(1), "title": text(_ldjson.label(p.get("title"))),
        "posted": day(_ldjson.label(p.get("datePosted"))), "closes": day(_ldjson.label(p.get("validThrough"))),
        "employment_type": _ldjson.label(p.get("employmentType")),
        "location": (_ldjson.label(addr.get("addressLocality")) if isinstance(addr, dict) else _ldjson.label(addr)) or None,
        "salary": p.get("baseSalary") if isinstance(p.get("baseSalary"), (dict, str)) else None,
    }, ensure_ascii=False))
    note("the advert's description is never emitted (the brand's adverts name the recruiter in prose).")


def main(argv=None):
    p = argparse.ArgumentParser(description="Fed Group's offers (www.fed-group.fr), from its own served list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the list states, page by page")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one advert's JobPosting: dates, contract, place, salary; never its description")
    d.add_argument("url")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
