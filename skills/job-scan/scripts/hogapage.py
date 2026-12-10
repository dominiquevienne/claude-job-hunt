#!/usr/bin/env python3
"""HOGAPAGE (`www.hogapage.de`, Germany): a hotel and restaurant board, read from its declared jobs sitemap,
each advert opened once for its `JobPosting`. One advert = one row.

  hogapage.py list [--max-adverts N] [--full] [--max-age DAYS] [--limit N]

THE RULES (#2146): `robots.txt` has one group, `*`. It refuses `/jobs/suche*`, `/jobs/profil/*`,
`/jobs/firmenprofil/*`, `/jobs/*/print` and `/jobs/*.pdf`, among others, and leaves the jobs sitemap and the
adverts open. Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: `/jobs/` holds no advert in its HTML, and the search is refused in writing. `sitemap-jobs.xml`, which
`robots.txt` declares, is the walk: 4 978 adverts on 2026-12-10, each with a `lastmod` day. It states no title, no
place and no closing date, so each advert is opened. That is close to three hours for the whole board: the
default is a DECLARED SAMPLE, the newest 150 by `lastmod`, and `--full` opens them all. `lastmod` is the day the
advert was last touched, not the day it was posted: one staffing agency that refreshes its adverts in bulk held 132 of
the 150 on 2026-12-10, so the sample says nothing of the board's make-up.

THE COUNTRY IS THE ADVERT'S OWN. The board is German and carries adverts in Austria and Switzerland:
`country` is the posting's `addressCountry`, never «DE» by default, and the run line counts the countries.

APPRENTICESHIPS are counted apart: the advert writes «Auszubildender/Lehrling» among its `qualifications`, and the
row says `apprenticeship: true`. Where `qualifications` is empty the field is null: the title is not asked.

THE DATE DECIDES: an advert past `validThrough` is counted, never emitted. One that writes none is kept when its
`datePosted` is at most `--max-age` days old (60, strict); the others are counted.

WHAT IS NEVER EMITTED: the description (it can name a person, a number or an address), the employer's own site,
the street, and the other adverts the page lists beside the one it shows.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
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
from _site import declare
from _ua import UA
from _withheld import phone
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.hogapage.de"
SITEMAP = f"https://{HOST}/jobs/sitemap-jobs.xml"
ADVERT = re.compile(r"https://www\.hogapage\.de/jobs/[^/]+/([0-9A-Z]+-[0-9A-Z]+)/")
APPRENTICE = "Auszubildender/Lehrling"
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:\+|00|0)[1-9]\d{1,4}[\s/().-]*\d(?:[\s/().-]*\d){5,9}")
CET = datetime.timezone(datetime.timedelta(hours=1))       # the board's day, an hour behind in summer

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "city", "region", "postal_code", "industry",
        "qualifications", "apprenticeship", "employment_type", "posted", "closes", "listed_on")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hogapage] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "de-DE,de;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(v):
    """A field as a reader sees it: entities undone, spaces folded, an address or a number withheld, «None» is nothing."""
    s = re.sub(r"\s+", " ", htmlmod.unescape(label(v) or "").replace("​", "")).strip()
    s = PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s))
    return s if s and s != "None" else None


def day(v):
    try:
        return datetime.date.fromisoformat(str(v or "")[:10])
    except ValueError:
        return None


def listed(xml):
    """[(url, id, lastmod)] newest first; and how many entries of the sitemap are not an advert's address."""
    out, other = {}, 0
    for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block, re.S)
        m = ADVERT.fullmatch(htmlmod.unescape(loc.group(1))) if loc else None
        if not m:
            other += 1
            continue
        mod = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", block, re.S)
        out.setdefault(m.group(1), (m.group(0), m.group(1), day(mod.group(1)) if mod else None))
    return sorted(out.values(), key=lambda e: e[2] or datetime.date.min, reverse=True), other


def record(page, url, i, mod):
    """The advert's own posting, or None when the page has none with this id."""
    for p in postings(page):
        if text(one(p.get("identifier")).get("value")) != i:
            continue
        a = one(one(p.get("jobLocation")).get("address"))
        kinds = p.get("employmentType") or []
        level = text(p.get("qualifications"))
        return {"source": "hogapage", "country": text(a.get("addressCountry")), "ledger_id": f"hogapage:{i}", "id": i, "url": url,
                "title": text(p.get("title")), "employer": text(p.get("hiringOrganization")), "city": text(a.get("addressLocality")),
                "region": text(a.get("addressRegion")), "postal_code": text(a.get("postalCode")), "industry": text(p.get("industry")),
                "qualifications": level, "apprenticeship": APPRENTICE in level if level else None,
                "employment_type": [kinds] if isinstance(kinds, str) else kinds or None,
                "posted": day(p.get("datePosted")), "closes": day(p.get("validThrough")), "listed_on": mod}
    return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(CET).date()
    code, xml = get(SITEMAP)
    adverts, other = listed(xml) if code == 200 else ([], 0)
    if not adverts:
        die(f"{SITEMAP}: HTTP {code}, no advert — a misreading, not an empty board.", EXIT_PARTIAL)
    todo = adverts if a.full else adverts[:a.max_adverts]
    opened = emitted = expired = old = undated = trainees = gone = 0
    unread, countries = [], collections.Counter()
    for url, i, mod in todo:
        if a.limit and emitted >= a.limit:
            break
        code, page = get(url)
        opened += 1
        if code in (404, 410):
            gone += 1
            continue
        rec = record(page, url, i, mod) if code == 200 else None
        if not rec or not rec["title"]:
            unread.append(url)
            note(f"{url}: HTTP {code}, no posting with the id {i} — not read, named here")
            continue
        if rec["closes"]:
            if rec["closes"] < today:
                expired += 1
                continue
        elif not rec["posted"]:
            undated += 1
            continue
        elif (today - rec["posted"]).days > a.max_age:
            old += 1
            continue
        trainees += rec["apprenticeship"] is True
        countries[rec["country"] or "none written"] += 1
        for k in ("posted", "closes", "listed_on"):
            rec[k] = rec[k].isoformat() if rec[k] else None
        print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False))
        emitted += 1
    left = len(adverts) - opened
    note(f"the jobs sitemap names {len(adverts)} advert(s)" + (f" and {other} other address(es)" if other else "") + f": {opened} opened, newest first, "
         + (f"**a sample: {left} not opened (--full opens them all)**" if left else "all of them") +
         f". **{emitted} emitted** ({trainees} apprenticeship(s), counted apart; by country {dict(countries.most_common())}) · "
         f"set aside: {expired} past their closing date, {old} without one and older than {a.max_age} days, {undated} without any date, "
         f"{gone} gone (404/410), {len(unread)} unread.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="HOGAPAGE: the declared jobs sitemap, newest first, each advert opened once.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest adverts of the sitemap, 2 s apart (a sample of 150; --full for all, about three hours)")
    s_.add_argument("--max-adverts", type=int, default=150, help="open at most this many, newest first (default 150)")
    s_.add_argument("--full", action="store_true", help="open every advert of the sitemap")
    s_.add_argument("--max-age", type=int, default=60, help="days an advert without a closing date stays (default 60)")
    s_.add_argument("--limit", type=int, help="stop after this many rows")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
