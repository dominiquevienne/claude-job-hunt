#!/usr/bin/env python3
"""Techcareer.net (`www.techcareer.net`, Turkey): an IT board of the Kariyer.net group. Issue #2126.

  techcareer.py list [--pages N] [--limit N] [--max-age 60]

THE RULES (read 2026-12-10): `*` forbids `*/clkn/*`, `*/clkg/*` and `*?lpt=*` only, none of which is
asked. No `Crawl-delay`: 2 s is ours. The terms («Hizmet Sözleşmesi», read 13:14 UTC) write
nothing on automated access.

THE ROUTE, ALL OF IT SERVED PAGES

`/jobs` is server-rendered (Next.js) and carries its own data in the page's `__NEXT_DATA__`: 20 adverts
and `pagination` (page, pageCount, total). The next pages are those the page's own pager links,
`/jobs?jobs[isCompleted]=false&jobs[page]=N&searchIdIsFiltered=false`; `isCompleted=false` is the open
list, closed adverts have another. **A plain `?page=N` is ignored by the site and serves page 1 again**
(2026-12-10), so the page number the data states is checked against the one asked.
Each advert's page, `/jobs/detail/<slug>`, carries `startDate` and `endDate` the same way. The data
addresses (`/_next/data/…`, the API) are never asked for.

THE RECORD: `closes` and `posted` are the two dates, read as days in Turkey (UTC+3). An employer the site
hides stays None with `employer_hidden: true`; its own words are kept in `employer_note`. `internship` is
true when the site files the advert so («Stajyer»). An advert marked disabled or completed is closed.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import Open, add_max_age, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.techcareer.net"
BASE = f"https://{HOST}"
NEXT = BASE + "/jobs?jobs[isCompleted]=false&jobs[page]={}&searchIdIsFiltered=false"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
REFUSALS = (401, 403, 429)    # the host refused: nothing more is asked of it in this run

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "employer_hidden", "employer_note", "place", "other_places",
        "workplace", "contract", "experience", "internship", "position", "posted", "closes", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
YEARS = re.compile(r"(?:19|20)\d\d(?:\s*[-/]\s*\d{1,4}|\s+(?:19|20)\d\d){1,2}")    # «Bando 2026 2027», «2026-2027»: no telephone
DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
SLUG = re.compile(r"[a-z0-9-]+")
TURKEY = datetime.timedelta(hours=3)    # no summer time since 2016
COUNTRIES = {"Türkiye": "TR"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[techcareer] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(code, body); code None when the connection itself failed: one lost page is counted, not the end of the run."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "tr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def tidy(s):
    return re.sub(r"\s+", " ", s or "").strip() or None


def scrub(title):
    """(title, what was actually taken out of it)"""
    took = []
    out = MAIL_RE.sub("[e-mail withheld]", title)
    if out != title:
        took.append("title:e-mail")
    done = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) or YEARS.fullmatch(m.group(0)) else "[telephone withheld]", out)
    if done != out:
        took.append("title:telephone")
    return done, took


def props(page):
    """The page's own `pageProps`; None when the page carries none that can be read."""
    m = DATA.search(page)
    try:
        got = json.loads(m.group(1))["props"]["pageProps"]
    except (AttributeError, ValueError, KeyError, TypeError):
        return None
    return got if isinstance(got, dict) else None


def listing(page):
    """(items, pagination) of a list page; (None, None) when the shape is not the one known."""
    box = (props(page) or {}).get("initialJobList")
    try:
        items, pager = box["jobListItems"], box["pagination"]
        return list(items), {k: int(pager[k]) for k in ("page", "pageCount", "total")}
    except (KeyError, TypeError, ValueError):
        return None, None


def head_of(page):
    head = ((props(page) or {}).get("jobDetail") or {}).get("head")
    return head if isinstance(head, dict) and "endDate" in head else None


def local_day(stamp):
    try:
        return (datetime.datetime.strptime((stamp or "")[:19], "%Y-%m-%dT%H:%M:%S") + TURKEY).date().isoformat()
    except ValueError:
        return None


def joined(values):
    return "; ".join(x for x in (tidy(v) for v in values or ()) if x) or None


def record(item, head):
    h = head or {}
    title, took = scrub(tidy(item["title"]) or "")
    hidden = bool(item.get("isCompanyHidden"))
    words, more_took = scrub((tidy(item.get("hiddenCompanyInfo")) or "") if hidden else "")
    took += [x.replace("title:", "employer_note:") for x in more_took]
    place = tidy(item.get("location"))
    more = h.get("otherLocations")
    contract = joined(h.get("typeOfWorks"))
    rec = {"source": "techcareer", "country": COUNTRIES.get(place.split(" / ")[-1]) if place else None,
           "ledger_id": f"techcareer:{item['id']}", "id": str(item["id"]), "url": f"{BASE}/jobs/detail/{item['slug']}", "title": title,
           "employer": None if hidden else tidy((item.get("owner") or {}).get("name")), "employer_hidden": hidden,
           "employer_note": words or None, "place": place,
           "other_places": joined(x if isinstance(x, str) else None for x in more) if isinstance(more, list) else None,
           "workplace": joined(item.get("workPlaces")), "contract": contract, "experience": joined(h.get("yearsOfExperiences")),
           "internship": bool(re.search(r"\bstaj", contract or "", re.I)), "position": tidy(item.get("jobTitle")),
           "posted": local_day(h.get("startDate")), "closes": local_day(h.get("endDate")), "withheld_fields": took or None}
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    o = Open(today or today_utc(), max_age=a.max_age)
    unread, stop, seen, repeats, items, shapeless = [], None, set(), 0, [], 0
    total = count = refused = None
    n = 1
    while True:
        url = BASE + "/jobs" if n == 1 else NEXT.format(n)
        code, page = get(url)
        got, pager = listing(page) if code == 200 else (None, None)
        if n == 1 and not got:
            die(f"{url}: HTTP {code}, no advert in the page's data — the markup changed, or the page did not answer; "
                "a misreading, not an empty board.", EXIT_REFUSED if code in REFUSALS else EXIT_PARTIAL)
        if n == 1:
            total, count = pager["total"], pager["pageCount"]
        if got is None or not got or pager["page"] != n:
            unread.append(f"page {n}")
            note(f"{url}: HTTP {code}, " + (f"the page says it is {pager['page']}" if pager else "no advert list read") + " — not read, named here")
        else:
            for it in got:
                if not it.get("id") or not tidy(it.get("title")) or not SLUG.fullmatch(it.get("slug") or ""):
                    shapeless += 1
                elif it["id"] in seen:
                    repeats += 1
                else:
                    seen.add(it["id"])
                    items.append(it)
        if code in REFUSALS:
            refused = code
            break
        if n >= count:
            break
        if a.pages and n >= a.pages:
            stop = f"--pages {a.pages} of the {count} the site states"
            break
        n += 1

    emitted, empty, limited, interns, hidden, undetailed = 0, collections.Counter(), 0, 0, 0, 0
    for it in items:
        if a.limit and emitted >= a.limit:
            limited += 1
            continue
        url = f"{BASE}/jobs/detail/{it['slug']}"
        if not refused:
            code, page = get(url)
            refused = code if code in REFUSALS else None
        if refused:
            undetailed += 1
            continue
        head = head_of(page) if code == 200 else None
        if head is None:
            undetailed += 1
            note(f"{url}: HTTP {code}, no advert data read on it — emitted from the list, without its dates.")
        rec = record(it, head)
        shut = bool(it.get("isDisabledJob") or (head or {}).get("isCompleted") or (head or {}).get("isDisabledJob"))
        if not o.keep(rec["closes"], rec["posted"], closed=shut):
            continue
        for k in ("employer", "place", "contract", "posted", "closes"):
            empty[k] += rec[k] is None
        interns += rec["internship"]
        hidden += rec["employer_hidden"]
        empty["country"] += rec["country"] is None
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1

    note(f"{n} page(s) of the {count} stated, {len(items)} advert(s), {repeats} repeat(s) counted once; **{emitted} emitted** against {total} "
         f"the site states{' — equal' if emitted == total else ''}. {interns} internship(s), {hidden} with an employer the site hides.")
    note(o.said())
    note(f"Without employer {empty['employer']} (hidden ones included), place {empty['place']}, contract {empty['contract']}, "
         f"posting day {empty['posted']}, closing day {empty['closes']}; country not established {empty['country']}.")
    if emitted != total:
        note(f"The gap to the stated total: {o.closed} closed, {o.old} old, {repeats} repeat(s), {shapeless} unreadable, {limited} not opened, "
             f"{undetailed} advert page(s) and {len(unread)} list page(s) unread{', the run stopped early' if stop or refused else ''}.")
    if refused:
        note(f"STOPPED: the host refused (HTTP {refused}). {undetailed} advert(s) not read, none of them asked again nor emitted.")
    if stop or limited:
        note("STOPPED: " + "; ".join(x for x in (stop, f"--limit {a.limit}, {limited} advert(s) not opened" if limited else None) if x) + ".")
    if unread or undetailed or shapeless:
        note(f"{len(unread)} list page(s) and {undetailed} advert page(s) not read, {shapeless} item(s) without id, title or address: a floor.")
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Techcareer.net (Turkey): the open IT adverts, page by page, each with its closing date.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the open list and open each advert")
    s_.add_argument("--pages", type=int, help="list pages at most")
    s_.add_argument("--limit", type=int, help="emit at most N rows")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
