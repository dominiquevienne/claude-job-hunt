#!/usr/bin/env python3
"""Job Bank / Guichet-Emplois (`www.jobbank.gc.ca`) — Canada's federal job service, through
the search its own page renders.

  jobbankca.py jobs [--keywords K] [--province XX] [--age 2|30] [--max-pages N] [--limit N]

THE ROUTE IS THE PAGE'S OWN SEARCH

`/jobsearch/jobsearch` is rendered server-side: the count it states for the search («62,130
results» on 2026-12-08 for the whole board), 25 `<article id="article-N">` a page, newest first
with `sort=D`. The parameters are the ones the page writes in its own filter links:
`searchstring` (keywords), `fprov` (province or territory), `fage` (posted in the last 2 or 30
days), `sort`, `page`. «Show more results» goes through a session-bound loader
(`job_search_loader.xhtml`); it is not used — `page=N` serves the same pages to a plain GET.

A RUN IS SCOPED

The rules declare `Crawl-delay: 5` (2026-12-08), honoured by `Pace`. At that pace the whole
board is ≈ 2 485 pages, three and a half hours, so a run reads ONE scope — the filters given —
and reports what it read against the count the page states for that scope. `--max-pages`
bounds the walk (default 40, 1 000 adverts); a walk that stops at that bound before the
stated count is PARTIAL and says so. The host is slow at times (a page timed out at 60 s on
2026-12-08): a page that does not answer is asked once more, then the walk stops PARTIAL with
what it read.

The list is live: a posting that arrives during the walk shifts the offset by one (2 493 then
2 494 on 2026-12-08, one advert seen on pages 1 and 2). Adverts are deduplicated by their
posting id, and the count compared is the one page 1 stated.

EACH ADVERT

The posting id (`article-N`, also the address `/jobsearch/jobposting/N`, the session id
removed), the title, the date («December 08, 2026»), the business, the location, the salary
as written, the job number, and the SOURCE the card names: «Job Bank» when the employer
posted on Job Bank, otherwise the external board (e.g. «CareerBeacon»). The list carries no
description and no contact; the advert page is not read.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.jobbank.gc.ca"
SEARCH = f"https://{HOST}/jobsearch/jobsearch"
POSTING = f"https://{HOST}/jobsearch/jobposting/{{}}"
PAGE_SIZE = 25
PROVINCES = ("AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT")
ARTICLE = re.compile(r'(?s)<article id="article-(\d+)"[^>]*>(.*?)</article>')
TITLE = re.compile(r'(?s)<span class="noctitle">(.*?)</span>')
LI = re.compile(r'(?s)<li class="(date|business|location|salary|source)">(.*?)</li>')
SOURCE = re.compile(r'(?s)<span class="job-source[^"]*"><span class="wb-inv">(.*?)</span>')
STATED = re.compile(r"\b(\d[\d,]*) results?\b")
MONTHS = {m: i for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july",
                                      "august", "september", "october", "november", "december"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1781: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "jobbank-ca", "host": "www.jobbank.gc.ca", "by": "terms", "clause": "the terms for job seekers",
           "says": "Job Bank prohibits the use of any script, robot, spider, Web crawler, screen scraper, automated query "
                   "program, artificial intelligence or other automated device, software, or process to access its services "
                   "or otherwise interfere in any way with its operations and infrastructure.",
           "at": "https://www.jobbank.gc.ca/termsofuseseeker", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobbankca] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-CA,en;q=0.9,fr-CA;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        # A slow page is not a broken board: the walk retries it once, then stops PARTIAL
        # with what it read (measured 2026-12-08: page 7 of a scope timed out at 60 s).
        return None, f"{type(e).__name__}"


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def search_url(a, page):
    q = []
    if a.keywords:
        q.append(("searchstring", a.keywords))
    if a.province:
        q.append(("fprov", a.province))
    if a.age:
        q.append(("fage", str(a.age)))
    q += [("sort", "D"), ("page", str(page))]
    return f"{SEARCH}?{urllib.parse.urlencode(q)}"


def stated(page):
    m = STATED.search(text(page))
    return int(m.group(1).replace(",", "")) if m else None


def iso(s):
    m = re.match(r"([a-z]+)\s+(\d{1,2}),\s+(\d{4})$", (s or "").strip().lower())
    if not m or m.group(1) not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2))).isoformat()
    except ValueError:
        return None


def adverts(page):
    """[(posting id, record or None)] in the page's order."""
    out = []
    for pid, body in ARTICLE.findall(page):
        t = TITLE.search(body)
        title = text(t.group(1)) if t else ""
        if not title:
            out.append((pid, None))
            continue
        li = {k: v for k, v in LI.findall(body)}
        src = SOURCE.search(li.get("source", "")) or SOURCE.search(body)
        number = re.search(r"(\d+)\s*$", text(li.get("source")))
        location = re.sub(r"^Location\s+", "", text(li.get("location")))
        salary = re.sub(r"^Salary\s+", "", text(li.get("salary")))
        out.append((pid, {
            "source": "jobbankca", "country": "CA",
            "ledger_id": f"jobbankca:{pid}", "id": pid, "url": POSTING.format(pid),
            "title": title,
            "posted": iso(text(li.get("date"))),
            "employer": text(li.get("business")) or None,
            "location": location or None,
            "salary": salary or None,
            "job_number": number.group(1) if number else None,
            "posted_via": text(src.group(1)) if src else None,
        }))
    return out


def cmd_jobs(a, get=fetch):
    seen, emitted, bad, pages, total, failed = set(), 0, 0, 0, None, None
    n = 1
    while True:
        url = search_url(a, n)
        code, page = get(url)
        if code is None:
            code, page = get(url)
        if code != 200:
            failed = f"page {n}: " + (f"HTTP {code}" if code else f"no answer twice ({page})")
            break
        if total is None:
            total = stated(page)
            if total is None:
                die(f"{url}: no «N results» on the page — the page changed; a misreading, not an "
                    f"empty board.", EXIT_PARTIAL)
            if total == 0:
                break
        pages += 1
        got = adverts(page)
        if not got:
            if n == 1:
                die(f"{url}: «{total} results» and no `<article id=\"article-N\">` — the page "
                    f"changed.", EXIT_PARTIAL)
            break
        new = 0
        for pid, rec in got:
            if rec is None:
                bad += 1
                continue
            if pid in seen:
                continue
            seen.add(pid)
            new += 1
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if not new or len(seen) >= total or (a.limit and emitted >= a.limit):
            break
        if n >= a.max_pages:
            failed = f"--max-pages {a.max_pages} reached"
            break
        n += 1
    scope = ", ".join(f"{k}={v}" for k, v in (("keywords", a.keywords), ("province", a.province),
                                                ("age", a.age)) if v) or "the whole board"
    short = (total or 0) - len(seen) if not a.limit else 0
    note(f"scope: {scope}; the page states {total} result(s); {pages} page(s) of {PAGE_SIZE} read; "
         f"{len(seen)} distinct, {emitted} emitted, {bad} card(s) unreadable"
         + (f"; stopped: {failed}" if failed else "")
         + (f". **{short} fewer than the page states.**" if short > 0 else "."))
    if total == 0:
        return
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or short > 0 or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Job Bank (Canada)'s adverts, through the search its own page renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts of one search scope, against the count it states")
    j.add_argument("--keywords")
    j.add_argument("--province", choices=PROVINCES)
    j.add_argument("--age", type=int, choices=(2, 30))
    j.add_argument("--max-pages", type=int, default=40)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
