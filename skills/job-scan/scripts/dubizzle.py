#!/usr/bin/env python3
"""dubizzle jobs (`uae.dubizzle.com`, United Arab Emirates) — the classifieds site's jobs section, read page by page.

  dubizzle.py jobs [--category SLUG] [--max-pages N] [--limit N]

THE LIST IS SERVER-RENDERED, AND IT STATES ITS TOTAL

`/jobs/search/` prints «Jobs in UAE • **1,359** Ads» and carries, in its
`__NEXT_DATA__`, the 25 hits of the page with their pagination:
`{"page": 0, "totalPages": 40, "hitsPerPage": 25, "totalHits": 1359}`
(2026-12-08). Each page names the next one itself (`<link rel="next"
href="…/?page=2">`); the walk follows that link, never a composed one.

**THE HOST PAGES AT MOST 1 000.** `totalPages` is 40 for 1 359 hits: the search
index stops at 40 × 25. The run prints both figures and exits 6 when the pages
end before the total. `--category <slug>` walks one category instead
(`/jobs/accounting-finance/` states «115 Ads»), whose count fits.

EACH HIT

The title (`name.en`, or the employer's «Job Title» when the title is not
Latin), the employer («Company Name», **withheld when the advert sets «Hide
Company Name»**), the emirate (`site.en`), the place (`location_list.en`),
`added` (epoch → date), «Employment Type», «Industry», «Minimum Education
Level», «Minimum Work Experience», «Remote Job», and «Monthly Salary» as
written («2,000 - 3,999», carried with its bounds, `salary_period` MONTH and
`salary_currency` AED — the field holds no currency, but the page renders it
«AED 2,000 - 3,999 per month» on the same card, 2026-12-08). **Gender and
nationality preferences are not carried.** No contact is in the hit (only
`has_phone_number`), and the record carries none. The `url` is the advert's
`absolute_url.en`, on an emirate host (`dubai.dubizzle.com`, …) — carried,
not fetched.

THE RULES (`uae.dubizzle.com/robots.txt`, 2 584 B): `*` refuses `/api/`,
`/profile/`, the login and posting paths and `/sitemap-*`; `/jobs/` is open,
and `Claude-User` is not named. The declared sitemaps list category pages,
not adverts. No `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "uae.dubizzle.com"
SEARCH = f"https://{HOST}/jobs/search/"
CATEGORY = re.compile(r"^[a-z0-9-]+$")
NEXT_DATA = re.compile(r'(?s)<script id="__NEXT_DATA__"[^>]*>(.*?)</script>')
NEXT = re.compile(r'<link rel="next" href="([^"]+)"')
STATED = re.compile(r"•\s*([\d,]+)\s*Ads")
SALARY = re.compile(r"^\s*([\d,]+)\s*-\s*([\d,]+)\s*$")
LATIN = re.compile(r"[A-Za-z]")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #789: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "dubizzle", "host": "uae.dubizzle.com", "by": "terms", "clause": "«Restrictions»",
           "says": "use manual methods or any software, devices, scripts, robots or any other means or processes (including "
                   "so-called ‘spiders’, ‘bots’ and ‘crawlers’) to scrape the Platform and/or its Content",
           "note": "the publisher adds that it «will report any breach of the restrictions listed above to the relevant law enforcement authorities»",
           "at": "https://www.dubizzle.com/legalhub/terms/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dubizzle] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en-GB,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def listing(page):
    """(hits, pagination) of the page's own listing state, or (None, None)."""
    m = NEXT_DATA.search(page)
    if not m:
        return None, None
    try:
        data = json.loads(m.group(1))
    except ValueError:
        return None, None
    actions = ((data.get("props") or {}).get("pageProps") or {}).get("reduxWrapperActionsGIPP") or []
    for a in actions:
        if isinstance(a, dict) and a.get("type") == "listings/fetchListingDataForQuery/fulfilled":
            p = a.get("payload") or {}
            return p.get("hits") or [], p.get("pagination") or {}
    return None, None


def en(v):
    return v.get("en") if isinstance(v, dict) else v


def detail(h, key):
    v = (h.get("details") or {}).get(key)
    return (en(v) or {}).get("value") if isinstance(v, dict) else None


def number(s):
    return int(s.replace(",", ""))


def record(h):
    hid, url = h.get("id"), en(h.get("absolute_url"))
    name = (en(h.get("name")) or "").strip()
    job_title = (detail(h, "Job Title") or "").strip()
    title = name if LATIN.search(name) else (job_title or name)
    if not hid or not url or not title:
        return None
    hidden = detail(h, "Hide Company Name") is True
    company = (detail(h, "Company Name") or "").strip() or None
    sal = detail(h, "Monthly Salary")
    rng = SALARY.match(sal) if isinstance(sal, str) else None
    added = h.get("added")
    places = en(h.get("location_list")) or []
    remote = detail(h, "Remote Job")
    return {
        "source": "dubizzle", "country": "AE",
        "ledger_id": f"dubizzle:{hid}", "id": str(hid), "url": url,
        "title": title, "job_title": job_title or None,
        "employer": None if hidden else company, "employer_disclosed": bool(company) and not hidden,
        "emirate": en(h.get("site")) or None,
        "location": ", ".join(x for x in places[1:] if x) or None,
        "posted": dt.datetime.fromtimestamp(added, dt.timezone.utc).date().isoformat() if isinstance(added, (int, float)) else None,
        "contract": detail(h, "Employment Type"), "industry": detail(h, "Industry"),
        "education": detail(h, "Minimum Education Level"), "experience": detail(h, "Minimum Work Experience"),
        "remote": remote if isinstance(remote, str) else None,
        "salary_text": sal if isinstance(sal, str) and sal.strip() else None,
        "salary_min": number(rng.group(1)) if rng else None, "salary_max": number(rng.group(2)) if rng else None,
        "salary_period": "MONTH" if rng else None,
        # the card renders «AED 2,000 - 3,999 per month» (2026-12-08): the unit is the page's, not ours
        "salary_currency": "AED" if rng else None,
    }


def cmd_jobs(a):
    if a.category and not CATEGORY.match(a.category):
        die(f"--category {a.category!r}: a slug such as accounting-finance.")
    url = f"https://{HOST}/jobs/{a.category}/" if a.category else SEARCH
    seen, emitted, bad, pages, stated, last_page, failed = set(), 0, 0, 0, None, None, None
    while url:
        code, page = fetch(url)
        if code != 200:
            failed = f"{url}: HTTP {code}"
            break
        hits, pag = listing(page)
        if hits is None:
            if not pages:
                die(f"{url}: no listing state in `__NEXT_DATA__` — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
            failed = f"{url}: no listing state"
            break
        if stated is None:
            st = STATED.search(html_mod.unescape(page))
            stated = number(st.group(1)) if st else pag.get("totalHits")
            last_page = pag.get("totalPages")
        pages += 1
        new = 0
        for h in hits:
            rec = record(h) if isinstance(h, dict) else None
            if rec is None:
                bad += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            new += 1
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if pages > 1 and not new:
            failed = f"{url}: nothing new — the pager is being ignored"
            break
        if (a.limit and emitted >= a.limit) or (a.max_pages and pages >= a.max_pages):
            break
        nxt = NEXT.search(page)
        url = urllib.parse.urljoin(url, html_mod.unescape(nxt.group(1))) if nxt else None
        if url and urllib.parse.urlsplit(url).netloc != HOST:
            failed = f"the next page is on another host ({url}) and is not followed"
            break
    capped = stated is not None and last_page is not None and last_page * 25 < stated
    short = (stated or 0) - len(seen) if not (a.limit or a.max_pages) else 0
    note(f"{pages} page(s) read{' of ' + str(last_page) if last_page else ''}; the board states {stated}; "
         f"{len(seen)} distinct, {emitted} emitted, {bad} unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **The host pages at most {last_page * 25} of the {stated} it states**; --category reads one category whole"
            if capped and not a.category else "")
         + (f". **{short} fewer than the board states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="UAE job adverts from dubizzle's jobs section, through its own paged list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts the list states, page by page through its own next link")
    j.add_argument("--category", help="one category's slug (accounting-finance, driver-delivery, …)")
    j.add_argument("--max-pages", type=int)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
