#!/usr/bin/env python3
"""iJob.am (`ijob.am`, Armenia): a general job board, about 500 live jobs. Issue #2511.

  ijob_am.py list [--query "accountant"] [--max-age 60] [--per-page 600] [--limit N]

THE ROUTE is the board's own listing call (WP Job Manager), the one its search page makes:
`GET /jm-ajax/get_listings/?per_page=N&orderby=date&order=DESC`, newest first. It answers JSON whose
`html` holds one `<li id="job_listing-<n>">` per job: the title, `/jobs/<slug>/`, the employer, the
place, the contract type and the AGE («Posted 3 days ago»). Measured on 2026-12-19: 200 jobs spanned
about two weeks, the employer was on 200 of 200, and the place was in Armenia on all but 13
(«Anywhere») and a few abroad.

**ONE CALL.** `page=` answers 404 in a GET (WordPress takes the word for itself), so the walk is
not paged: `per_page` asks for the whole window at once. The answer states `max_num_pages`; when it
is above 1 and the oldest job read is still inside the window, the run says that jobs were left
unread and ends as partial.

**THE AGE, NOT THE DAY.** The list writes «Posted N hours/days/weeks/months ago». It reads against
the run's day, a week as 7 days and a month as 30, so a posting day is approximate beyond a week. An
age in another form leaves the job undated, and it is counted. No job page is opened.

`robots.txt` refuses only WordPress's administration and the shop's cart to `*`. The terms
(`/terms-and-conditions/`, read 2026-12-19 before any list) grant «personal, non-commercial
transitory viewing» and name no automated access: `personal-use`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re

import _adverts
from _adverts import text

HOST = "ijob.am"
LIST = f"https://{HOST}/jm-ajax/get_listings/"
SOURCE = "ijob-am"
PER_PAGE = 600
CARD = re.compile(r'<li id="job_listing-(\d+)" class="([^"]*)"\s*>(.*?)</ul>\s*</div>\s*</li>', re.S)
AGE = re.compile(r"Posted (\d+|an?) (minute|hour|day|week|month|year)s? ago")
DAYS = {"minute": 0, "hour": 0, "day": 1, "week": 7, "month": 30, "year": 365}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AM")


def list_url(per_page):
    return f"{LIST}?per_page={per_page}&orderby=date&order=DESC"


def posted(said, today):
    """«Posted 3 days ago» as the day that many days before `today`; `None` for any other form."""
    m = AGE.fullmatch(re.sub(r"\s+", " ", said or "").strip())
    if not m:
        return None
    n = 1 if m.group(1) in ("a", "an") else int(m.group(1))
    return (today - datetime.timedelta(days=n * DAYS[m.group(2)])).isoformat()


def inner(block, cls):
    """The text of the first `<... class="<cls>...">`, tags removed; `None` when absent or empty."""
    m = re.search(rf'<(\w+) class="{re.escape(cls)}[^"]*"[^>]*>(.*?)</\1>', block, re.S)
    return (text(m.group(2)) or None) if m else None


def row_of(n, cls, block, today):
    """One job, or `None` when the card names no `/jobs/` address or no title."""
    link = re.search(r'<a href="https://ijob\.am/jobs/([^/"?#]+)/" class="job_listing-clickbox"', block)
    title = inner(block, "job_listing-title")
    if not link or not title:
        return None
    company = re.search(r'<div class="job_listing-company">\s*<strong>(.*?)</strong>', block, re.S)
    return {"source": SOURCE, "country": "AM", "ledger_id": f"{SOURCE}:{n}", "id": n,
            "url": f"https://{HOST}/jobs/{link.group(1)}/", "title": title,
            "employer": (text(company.group(1)) or None) if company else None,
            "place": inner(block, "job_listing-location"),
            "employment_type": inner(block, "job_listing-type"),
            "posted": posted(inner(block, "job_listing-date"), today), "closes": None,
            "tags": re.findall(r"\bjob_listing_category-([\w-]+)", cls) or None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    url = list_url(a.per_page)
    code, body = get(url)
    try:
        got = json.loads(body) if code == 200 else None
    except ValueError:
        got = None
    if not isinstance(got, dict) or not isinstance(got.get("html"), str):
        READER.die(f"{url}: HTTP {code}, no listing read -- a misreading, not an empty board.")
    found = CARD.findall(got["html"])
    if not found and got.get("found_jobs") is not False:
        READER.die(f"{url}: the answer names jobs but no card reads -- the markup has changed.")
    seen = set()
    n = dict.fromkeys(("cards", "broken", "repeated", "old", "asked", "undated", "emitted"), 0)
    oldest = None
    for ident, cls, block in found:
        n["cards"] += 1
        r = row_of(ident, cls, block, today)
        if r is None:
            n["broken"] += 1
            READER.note(f"job_listing-{ident}: a card that does not read as a job")
            continue
        if r["posted"]:
            oldest = min(oldest or r["posted"], r["posted"])
        if r["id"] in seen:
            n["repeated"] += 1
            continue
        seen.add(r["id"])
        why = _adverts.verdict(r, today, a.max_age)
        if why:
            n[why] += 1
            continue
        if not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['place'] or ''}", a.query):
            n["asked"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            continue
        n["undated"] += not r["posted"]
        n["emitted"] += 1
        _adverts.emit(r)
    pages = got.get("max_num_pages")
    short = (isinstance(pages, int) and pages > 1 and oldest is not None
             and (today - datetime.date.fromisoformat(oldest)).days <= a.max_age)
    READER.note(f"{url}: {n['cards']} card(s), {len(seen)} distinct, the oldest posted about {oldest or 'never'}; "
                f"set aside: {n['old']} posted more than {a.max_age} days ago"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) that do not read; **{n['emitted']} emitted**, {n['undated']} without a date. "
                  f"Posting days are read from the age the list writes. No job page was opened.")
    if short:
        READER.note(f"the answer states {pages} pages of {a.per_page}, and the oldest job read is still inside the "
                    f"{a.max_age}-day window: jobs were left unread. Ask more with --per-page.")
    if n["broken"] or short:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="iJob.am (Armenia): the board's listing call, newest first, in one request.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the listing, newest first")
    s.add_argument("--query", action="append", default=[],
                   help="emit only jobs whose title, employer or place carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="a job posted more than N days ago is set aside (60)")
    s.add_argument("--per-page", type=int, default=PER_PAGE, help=f"ask for N jobs in the one call ({PER_PAGE})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
