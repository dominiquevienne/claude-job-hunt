#!/usr/bin/env python3
"""SmartJobs (`smartjobs.qld.gov.au`): the job site of the Queensland Government. Issue #2547.

  smartjobs_qld.py list [--query "nurse"] [--pages 100] [--limit N]

THE ROUTE is the site's own search form, a public POST, no account (the owner's Q60). The
first page posts `jncustomsearch.searchResults` (`in_organid=14904`, the words in `in_skills`);
each next page posts `jncustomsearch.searchAction` with `in_pg` (the offset, 20 a page) and
`in_nav=next_set`, as the page's own pager does. The page states the count («Displaying search
results 1–20 of 1821 matching jobs»); a pass reads to it. `robots.txt` answers 404: no rules.

THE RECORD is the result: title and agency, type («Fixed Term Temporary Part-time»), the
regions, the classification, the yearly pay when the page carries it, and the closing day
(`<time class="date-closes" datetime=…>`; «closes Ongoing» is no closing day). **A result carries
no posted day**, so a job is set aside only when its closing day has passed. The summary is
never emitted. Two forms of address: `jncustomsearch.viewFullSingle?…&in_jnCounter=<n>` (its id
is `n`) and `/jobs/QLD-<reference>` (its id is the reference); no job page is opened.

Measured for #2547, 2026-12-20 09:47–10:1xZ.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re
import urllib.error
import urllib.parse
import urllib.request

import _adverts
import _gated  # #1607: redirects follow only where the rules allow the target
from _adverts import text
from _decode import decode_body, decompress_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "smartjobs.qld.gov.au"
SOURCE = "smartjobs_qld"
TOOLS = f"https://{HOST}/jobtools/"
FIRST = TOOLS + "jncustomsearch.searchResults"
NEXT = TOOLS + "jncustomsearch.searchAction"
ORGAN = "14904"
PAGES = 100
PER = 20
TOTAL = re.compile(r"Displaying search results\s*<strong>[^<]*</strong>\s*of\s*<strong>([\d,]+)</strong>\s*matching jobs")
LIST = re.compile(r'<ol class="search-results jobs">(.*?)</ol>', re.S)
ITEM = re.compile(r"<!--Summary Body org \d+-->")
HREF = re.compile(r'<A HREF="([^"]+)"', re.I)
COUNTER = re.compile(r"^jncustomsearch\.viewFullSingle\?in_organid=\d+&in_jnCounter=(\d+)(?:&|$)")
REF = re.compile(r"^/jobs/(QLD-[A-Za-z0-9-]+)$")
TITLE = re.compile(r'<span class="result-title"><strong>(.*?)</strong>(?:,\s*(.*?))?</span>', re.S)
TYPE = re.compile(r'<span class="type">(.*?)</span>', re.S)
PLACE = re.compile(r'<strong class="locality">(.*?)</strong>', re.S)
GRADE = re.compile(r'<strong class="grade">(.*?)</strong>', re.S)
SAL = re.compile(r"sal1\s*=\s*'([^']*)';\s*sal2\s*=\s*'([^']*)';")
CLOSES = re.compile(r'<time class="date-closes" datetime="(\d{4}-\d{2}-\d{2})T[^"]*">\s*closes ([^<]*)</time>')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-AU")


def gate(url):
    """The guard before every request: the rules, then this host only."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_UNKNOWN)
    if not a["allowed"]:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        READER.die(f"{url}: not {HOST} -- never sent", _adverts.EXIT_REFUSED)
    return a


READER.gate = gate


def post(url, fields):
    """(HTTP code, text), through the guard and the reader's pace; a transport failure is code 0."""
    gate(url)
    READER.pace.wait()
    req = urllib.request.Request(wire_url(url), data=urllib.parse.urlencode(fields).encode(), method="POST", headers={
        "User-Agent": UA, "Accept-Language": READER.lang, "Accept-Encoding": "gzip",
        "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, EOFError) as e:
        READER.note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def request(p, words=None, total=None):
    """`(url, fields)` of page `p` (from 0), as the site's own form and pager send them."""
    base = {"in_organid": ORGAN, "in_orderby": "DATEINPUT", "in_skills": words or ""}
    if p == 0:
        return FIRST, base
    return NEXT, dict(base, in_summary="S", in_jobDate="All", in_totalrows=str(total or ""),
                      in_pg=str(p * PER), in_nav="next_set")


def total_of(body):
    m = TOTAL.search(body or "")
    return int(m.group(1).replace(",", "")) if m else None


def items_of(body):
    """The results of a page, or `None` when the page holds no result list."""
    m = LIST.search(body or "")
    return None if not m else ITEM.split(m.group(1))[1:]


def money(v):
    try:
        n = int(float(v))
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def row_of(item):
    """One job, or `None` when the result lacks a usable address or title."""
    h = HREF.search(item)
    href = html.unescape(h.group(1)) if h else ""
    c, r = COUNTER.match(href), REF.match(href)
    if c:
        ident, url = c.group(1), f"{TOOLS}jncustomsearch.viewFullSingle?in_organid={ORGAN}&in_jnCounter={c.group(1)}"
    elif r:
        ident, url = r.group(1), f"https://{HOST}{href}"
    else:
        return None
    t = TITLE.search(item)
    title = text(html.unescape(re.sub(r"<[^>]+>", " ", t.group(1)))) if t else None
    if not title:
        return None
    employer = text(html.unescape(t.group(2) or "")) or None

    def one(rx):
        m = rx.search(item)
        return text(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))) or None if m else None

    s = SAL.search(item)
    low, high = (money(s.group(1)), money(s.group(2))) if s else (None, None)
    if not (low and high and low <= high):
        low = high = None
    cl = CLOSES.search(item)
    ongoing = bool(cl) and cl.group(2).strip().lower() == "ongoing"
    closes = cl.group(1) if cl and not ongoing else None
    tags = [x for x in (one(GRADE), "ongoing" if ongoing else None) if x]
    place = one(PLACE)
    return {"source": SOURCE, "country": "AU", "ledger_id": f"{SOURCE}:{ident}", "id": ident, "url": url,
            "title": title, "employer": employer, "place": place.replace(",", ", ") if place else None,
            "region": "Queensland", "posted": None, "closes": closes, "employment_type": one(TYPE),
            "salary_min": low, "salary_max": high, "salary_currency": "AUD" if low else None,
            "salary_unit": "YEAR" if low else None, "tags": tags or None}


def cmd_list(a, send=None, today=None):
    send, today = send or post, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("passes", "pages", "items", "broken", "unread", "closed", "repeated", "emitted"), 0)
    stated = []
    for words in (a.query or [None]):
        n["passes"] += 1
        stop, total, short = "the page cap", None, []
        for p in range(a.pages):
            code, body = send(*request(p, words, total))
            items = items_of(body) if code == 200 else None
            if p == 0:
                total = total_of(body) if code == 200 else None
                stated.append(total)
            if not items:
                if code != 200 or total is None or items is None and total:
                    n["unread"] += 1
                    stop = f"page {p + 1}, HTTP {code}" + (", no result list" if code == 200 else "")
                else:
                    stop = "a page without a job: the end of the list"
                break
            n["pages"] += 1
            last = total is not None and (p + 1) * PER >= total
            if len(items) < PER and not last:
                short.append(f"{p + 1}:{len(items)}")
            for it in items:
                n["items"] += 1
                r = row_of(it)
                if r is None:
                    n["broken"] += 1
                    if n["broken"] <= 5:
                        h = HREF.search(it)
                        READER.note(f"page {p + 1}: a result that does not read -- "
                                    + (html.unescape(h.group(1))[:120] if h else "no address in it"))
                    continue
                if r["id"] in seen:
                    n["repeated"] += 1
                    continue
                seen.add(r["id"])
                if _adverts.verdict(r, today) == "closed":
                    n["closed"] += 1
                    continue
                if a.limit and n["emitted"] >= a.limit:
                    continue
                n["emitted"] += 1
                _adverts.emit(r)
            if total is not None and (p + 1) * PER >= total:
                stop = "the stated count"
                break
        READER.note(f"pass {n['passes']}" + (f" ({words!r})" if words else "") + f": stopped at {stop}"
                    + (f"; pages holding fewer than {PER} results before the last (page:results): {' '.join(short)}"
                       if short else ""))
    if not n["pages"] and not any(t == 0 for t in stated):
        READER.die(f"{FIRST}: no page of the search read -- a misreading, not an empty board.")
    READER.note(f"{n['pages']} page(s) of {PER} read over {n['passes']} pass(es), {n['items']} result(s); the site "
                f"states {', '.join(str(t) for t in stated)}; set aside: {n['closed']} closed, {n['repeated']} met "
                f"twice; {n['broken']} result(s) that do not read, {n['unread']} page(s) unread; "
                f"**{n['emitted']} job(s) emitted**.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="SmartJobs (smartjobs.qld.gov.au), Australia: the jobs of the "
                                            "Queensland Government, read through the site's own search.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of the search")
    s.add_argument("--query", action="append", default=[],
                   help="search words, sent to the site as its own search does; one pass per --query")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} a pass ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
