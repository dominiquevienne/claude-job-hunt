#!/usr/bin/env python3
"""YoungCapital (`www.youngcapital.nl`, Netherlands): a staffing agency's board for student, side and
starter jobs, read from the result pages `/vacatures?page=N`, dated by the declared sitemap.

  youngcapital.py list [--max-age 60] [--pages N] [--limit N] [--details]

THE RULES (#2068, robots.txt read whole on 2026-12-10): Claude-User and ClaudeBot both fall under `*`,
which allows `/vacatures`, `/vacatures?page=N`, `/vacatures/<id>-<slug>` and the sitemaps. It refuses
`/api`, `/zoeken?`, `/*&search*`, `/kandidaat*`, the CV database and about twenty category prefixes.
Every URL is guarded with `agents=("claude-user",)`. No `Crawl-delay`; 2 s between requests. A 403 or
a 429 ends the run at once: nothing is retried.

THE ROUTE

1. `/sitemap/job_openings.xml`: the open adverts, each with a `lastmod`.
2. `/sitemap/inactive_job_openings.xml`: COUNTED, never emitted.
3. `/vacatures`, then `?page=2` to the number of pages it states (30 cards a page). The page states
   its number of results. About 120 requests against the 3 600 of a walk of the adverts.

**AGE.** The card shows no date, and **the date on the advert slides**: past 30 days, `datePosted` and
«Gepubliceerd op» read «now minus 30 days» (an advert last changed on 2024-09-27, opened 2026-12-10
07:59:09Z, said 2026-11-10T08:59:09+01:00). So the age is read from the sitemap's `lastmod`: an advert
not changed for `--max-age` days is at least that old. It is counted and not emitted; `--max-age 0`
emits it. `lastmod` leaves as `updated`, never as the posting day. No deadline is written anywhere.

**WHO EMPLOYS.** `employer` is the client the card names (`data-job-opening-item-brand`). The agency
often names none: `employer` is then null, and counted. `agency` is always «YoungCapital».

`--details` opens each emitted advert once and adds what only its JobPosting says: `posted` (null when
it is the sliding date), a client the card did not name, and `country`, read from the region code of
every place («NL-OV»). **`addressCountry` is not used: it says «NL» on adverts for jobs in Sofia.**
Without `--details` `country` is null: the card does not establish it. The advert's page data names a recruiter: never emitted, declared in
`withheld_fields` (a name alone reaches nobody: `contacts_withheld` stays null).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import present, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.youngcapital.nl"
BASE = f"https://{HOST}"
LIST = BASE + "/vacatures"
OPEN = BASE + "/sitemap/job_openings.xml"
INACTIVE = BASE + "/sitemap/inactive_job_openings.xml"
AGENCY = "YoungCapital"
MAX_AGE = 60
SLIDE = 30  # past this many days the advert's own date reads «now minus 30 days»

LOC = re.compile(r"<loc>\s*https://www\.youngcapital\.nl/vacatures/(\d+)-[^<]*</loc>\s*(?:<lastmod>\s*(\d{4}-\d\d-\d\d))?")
CARD = re.compile(r'<a\b(?=[^<]*?\bdata-job-opening-id="\d+").*?</a>', re.S)
SHOWN = re.compile(r'class="[^"]*\bjob-opening__item\b')
ATTR = lambda name: re.compile(r"\b" + name + r'="([^"]*)"')
ID, TITLE, BRAND = ATTR("data-job-opening-id"), ATTR("data-job-opening-title"), ATTR("data-job-opening-item-brand")
CATEGORY = re.compile(r'\bdata-job-opening-item-category\d*="([^"]*)"')
EMPLOYMENT = ATTR("data-job-opening-employment")
HREF = re.compile(r'\shref="(/vacatures/(\d+)-[^"?#]*)"')
ROW = lambda icon: re.compile(r'nyc-icon-' + icon + r'\b[^>]*>\s*</span>\s*<span>(.*?)</span>', re.S)
PLACE, SALARY, HOURS = ROW("location"), ROW("euro-circle"), ROW("time")
STATED = re.compile(r'"numberOfResults":(\d+),"pages":\{"numberOfPages":(\d+),"currentPage":(\d+)\}')
# «NL-OV»: the region carries its country. `addressCountry` does not establish it: it says «NL» on jobs in Sofia.
REGION = re.compile(r"\b([A-Z]{2})-[A-Z0-9]{1,3}\b")
PAGE_DATA = re.compile(r"var jobOpeningData = (\{.*?\})\s*\n")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "agency", "place", "employment",
        "hours", "salary", "category", "updated", "posted", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


class Refused(Exception):
    """The host answered 403 or 429: the run stops there."""


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[youngcapital] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "nl,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def sitemap(xml):
    """{id: lastmod or None} for each advert the sitemap lists."""
    return {i: day or None for i, day in LOC.findall(xml or "")}


def cards(page):
    """One record per card that states an id and links the advert of that id."""
    out = []
    for block in CARD.findall(page or ""):
        g = lambda rx: (text(rx.search(block).group(1)) if rx.search(block) else "") or None
        ident, href = ID.search(block).group(1), HREF.search(block)
        if not href or href.group(2) != ident:
            continue
        cats = [c for c in (text(c) for c in CATEGORY.findall(block)) if c]
        brand = g(BRAND)
        out.append({"source": "youngcapital", "country": None, "ledger_id": f"youngcapital:{ident}", "id": ident,
                    "url": BASE + href.group(1), "title": g(TITLE),
                    "employer": None if brand == AGENCY else brand, "agency": AGENCY, "place": g(PLACE),
                    "employment": g(EMPLOYMENT), "hours": g(HOURS), "salary": g(SALARY),
                    "category": ", ".join(cats) or None, "posted": None, "withheld_fields": None})
    return out


def detail(page, today):
    """What the advert adds: country, posting day, client, what was withheld. None when unreadable.

    `posted` is None, and `slides` True, when the advert shows the day «30 days ago» or earlier."""
    jp = next(iter(postings(page)), None)
    if not jp:
        return None
    places = jp.get("jobLocation") or []
    countries = set()
    for p in places if isinstance(places, list) else [places]:
        codes = REGION.findall(label(one(one(p).get("address")).get("addressRegion")) or "")
        countries |= set(codes) or {None}
    try:
        day = datetime.date.fromisoformat(str(jp.get("datePosted") or "")[:10])
    except ValueError:
        day = None
    slides = bool(day) and (today - day).days >= SLIDE
    who = label(jp.get("hiringOrganization"))
    data = PAGE_DATA.search(page)
    try:
        data = json.loads(data.group(1)) if data else {}
    except ValueError:
        data = {}
    names = present(data, {"recruiter:name": [("recruiterName",)]})
    _emis = {"country": countries.pop() if len(countries) == 1 else None, "slides": slides,
            "posted": day.isoformat() if day and not slides else None,
            "employer": None if who == AGENCY else who, "withheld_fields": names or None}
    if withheld_a_contact(_emis["withheld_fields"] or ()):
        _emis["contacts_withheld"] = True
    return _emis


def cmd_list(a, get=None, today=None):
    get_, today = get or fetch, today or datetime.date.today()

    def ask(url):
        code, body = get_(url)
        if code in (403, 429):
            raise Refused(f"{url}: HTTP {code}")
        return code, body

    try:
        code, xml = ask(OPEN)
        dates = sitemap(xml) if code == 200 else {}
        if not dates:
            die(f"{OPEN}: HTTP {code}, no advert listed: a misreading, not an empty board.", EXIT_PARTIAL)
        code, xml = ask(INACTIVE)
        inactive = set(sitemap(xml)) if code == 200 else set()
    except Refused as e:
        die(f"{e}: refused, nothing more is asked.", EXIT_REFUSED)
    unread = [] if inactive else [INACTIVE]
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat() if a.max_age else ""
    n_ = dict.fromkeys(("emitted", "old", "closed", "undated", "repeats", "unnamed", "misread", "slides", "stateless", "adverts"), 0)
    seen, stated, last, n, stop, refused = set(), [], 1, 1, "", ""

    def emit(rec):
        if a.details:
            code, page = ask(rec["url"])
            d = detail(page, today) if code == 200 else None
            if d is None:
                unread.append(rec["url"])
                note(f"{rec['url']}: HTTP {code}, no JobPosting read; emitted from the card alone")
            else:
                n_["adverts"] += 1
                n_["slides"] += d["slides"]
                rec.update(d, employer=rec["employer"] or d["employer"])
        n_["undated"] += not rec["updated"]
        n_["unnamed"] += not rec["employer"]
        n_["stateless"] += not rec["country"]
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        n_["emitted"] += 1

    try:
        while n <= last and not stop:
            if a.pages and n > a.pages:
                stop = f"stopped by --pages {a.pages}"
                break
            url = LIST + ("" if n == 1 else f"?page={n}")
            code, page = ask(url)
            got = cards(page) if code == 200 else []
            s = STATED.search(page) if code == 200 else None
            if n == 1 and not (got and s):
                die(f"{url}: HTTP {code}, {len(got)} card(s), {'a' if s else 'no'} number of results: the markup changed; "
                    f"a misreading, not an empty board.", EXIT_PARTIAL)
            if not got or (s and int(s.group(3)) != n):
                unread.append(url)
                note(f"{url}: HTTP {code}, {len(got)} card(s){f', says it is page {s.group(3)}' if s else ''}: not read")
                n += 1
                continue
            n_["misread"] += max(0, len(SHOWN.findall(page)) - len(got))
            if s:
                stated.append(int(s.group(1)))
                last = int(s.group(2))
            for rec in got:
                if rec["id"] in seen:
                    n_["repeats"] += 1
                    continue
                if a.limit and n_["emitted"] >= a.limit:
                    stop = f"stopped by --limit {a.limit}"
                    break
                seen.add(rec["id"])
                rec["updated"] = dates.get(rec["id"])
                if rec["id"] in inactive:
                    n_["closed"] += 1
                elif rec["updated"] and rec["updated"] < cut:
                    n_["old"] += 1
                else:
                    emit(rec)
            n += 1
    except Refused as e:
        refused = str(e)
        note(f"{refused}: refused, nothing more is asked.")
    missing = set(dates) - seen
    fresh = sum(1 for i in missing if not (dates[i] and dates[i] < cut))
    whole = not (stop or refused)
    note(f"in sitemap {len(dates)}, **emitted {n_['emitted']}**; the list states {stated[0] if stated else 'no total'}"
         f"{f' then {stated[-1]}' if stated and stated[-1] != stated[0] else ''} on {last} page(s), {len(seen)} distinct card(s) read, "
         f"{n_['repeats']} met again. Set aside: {n_['old']} not changed since {cut or 'ever'} (--max-age {a.max_age}), "
         f"{n_['closed']} in the inactive sitemap ({len(inactive)} there, counted apart). "
         + (f"{len(missing)} of the sitemap on no page read, {fresh} of them inside the window. " if whole else f"{stop or 'REFUSED: ' + refused}. ")
         + f"Emitted without: client named {n_['unnamed']}, `updated` {n_['undated']}, country {n_['stateless']}"
         f"{'' if a.details else ' (the card states none; --details reads it)'}. "
         + (f"{n_['adverts']} advert(s) opened, {n_['slides']} showing the sliding 30-day date (`posted` null). " if a.details else "")
         + f"{n_['misread']} card(s) misread, {len(unread)} page(s) unread. No deadline is stated.")
    if refused and not n_["emitted"]:
        sys.exit(EXIT_REFUSED)
    if unread or refused or n_["misread"]:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="YoungCapital (Netherlands): the result pages, dated by the declared sitemap.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /vacatures?page=N")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"set aside adverts the sitemap says unchanged for more than N days (default {MAX_AGE}; 0 keeps all)")
    s_.add_argument("--pages", type=int, help="read at most N list pages")
    s_.add_argument("--limit", type=int, help="emit at most N records")
    s_.add_argument("--details", action="store_true", help="open each emitted advert for its country and posting day (2 s each)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
