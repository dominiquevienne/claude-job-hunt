#!/usr/bin/env python3
"""Helse- og sosialjobb (`helseogsosialjobb.no`, Norway): a health and social-care board on the CareerEye
platform. Most of its adverts carry NAV's identifier (the public employment service); each record says so.

  helseogsosialjobb.py list [--without-nav] [--max-age DAYS] [--limit N]

THE RULES (#2152): the group `*` refuses `/preview/` alone. Every URL is guarded with
`agents=("claude-user",)`. 2 s between requests.

THE ROUTE: `sitemap.xml`, which `robots.txt` declares, names one jobs sitemap (`/sitemap-jobs-<n>.xml`), which
names every advert (`/firma/<employer>/jobb/<slug>-<12 hex>`, 148 on 2026-12-10). Each advert is opened once.
The list `/jobb` states no total; it is not asked.

AN ADVERT PAGE HAS TWO FORMS. 133 of the 148 carry a `JobPosting` with an `identifier`, a place and a
`validThrough`. The other 15 carry none, and their «Om stillingen» block has no «Arbeidssted» and no
«Søknadsfrist» either: they are read from that block, with no place and no closing date.

NAV'S ADVERTS ARE EMITTED AND NAMED. The `JobPosting`'s `identifier` says where an advert comes from:
`NAV-NO-<n>-<uuid>`, on 133 of 133 on 2026-12-10. NAV is a board of its own here (`arbeidsplassen.py`), which
keys its rows by that same uuid: 131 of the 133 stood in NAV's own sitemap the same hour. These carry
`origin: "nav"` and `nav_uuid`, so a sweep that also reads NAV can match the two rows. They are emitted by
default because NAV's terms, read the same day, forbid robots: an advert must not be dropped on the belief that
it is read elsewhere. `--without-nav` sets them aside, counted. `origin` is null on the 15: their page does not
say where they come from, so it is NOT established that NAV does not hold them too.

DATES. `validThrough` is the last day itself here («2027-01-03T00:00:00» where the page shows «Søknadsfrist
2027-01-03»). An advert past it is counted, never emitted. Without one, an advert older than `--max-age` days
(60 by default, strict) is counted and not emitted.

WHAT IS NEVER EMITTED: the advert's text, which ends with the contact persons and their telephones.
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
from _ldjson import one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "helseogsosialjobb.no"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/sitemap.xml"
JOBS_MAP = re.compile(r"^https://helseogsosialjobb\.no/sitemap-jobs-\d+\.xml$")
AD = re.compile(r"^https://helseogsosialjobb\.no/firma/[^/]+/jobb/[^/]*?-([0-9a-f]{12})$")
FACT = re.compile(r"<div><dt>(.*?)</dt><dd>(.*?)</dd></div>", re.S)
NAV = re.compile(r"^NAV-NO-\d+-([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})$")
OSLO = datetime.timezone(datetime.timedelta(hours=1))       # winter time; an hour early in summer

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "places", "employment_type", "posted",
        "closes", "origin", "nav_uuid")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[helseogsosialjobb] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "nb-NO,nb;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def locs(body):
    return [htmlmod.unescape(u) for u in re.findall(r"<loc>\s*(.*?)\s*</loc>", body or "", re.S)]


def day(stamp):
    try:
        return datetime.date.fromisoformat((stamp or "")[:10])
    except ValueError:
        return None


def advert(page, ad_id, url):
    """The record of one advert page, from its JobPosting or else from its «Om stillingen» block; None when neither reads."""
    p = next(iter(postings(page)), None) or {}
    facts = {text(k): text(v) for k, v in FACT.findall(page)}
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    title = text(p.get("title")) or (text(h1.group(1)) if h1 else "")
    if not title or not (p or facts.get("Publisert")):
        return None
    ident = one(p.get("identifier") or {}).get("value")
    nav = NAV.match(ident) if isinstance(ident, str) else None
    where = p.get("jobLocation") or []
    towns = [text(one(one(w).get("address") or {}).get("addressLocality")) for w in (where if isinstance(where, list) else [where])]
    towns = [t for t in towns if t] or re.split(r"\s*\(NO\)(?:,\s*)?", facts.get("Arbeidssted") or "")   # counties: «Oslo (NO), Troms (NO)»
    places = list(dict.fromkeys(t for t in towns if t))
    posted = day(p.get("datePosted") or facts.get("Publisert"))
    kind = p.get("employmentType") or facts.get("Ansettelsesform")
    return {"source": "helseogsosialjobb", "country": "NO", "ledger_id": f"helseogsosialjobb:{ad_id}", "id": ad_id, "url": url,
            "title": title, "employer": text(one(p.get("hiringOrganization") or {}).get("name")) or facts.get("Arbeidsgiver") or None,
            "place": places[0] if places else None, "places": places or None,
            "employment_type": kind.upper().replace("-", "_") if isinstance(kind, str) else kind or None,
            "posted": posted, "closes": day(p.get("validThrough") or facts.get("Søknadsfrist")),
            "origin": "nav" if nav else "board" if ident else None, "nav_uuid": nav.group(1) if nav else None}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(OSLO).date()
    code, index = get(SITEMAP)
    maps = [u for u in locs(index) if JOBS_MAP.match(u)] if code == 200 else []
    todo, unread = {}, []
    for m in maps:
        code, body = get(m)
        found = [(AD.match(u).group(1), u) for u in locs(body) if AD.match(u)] if code == 200 else []
        if not found:
            unread.append(m)
            note(f"{m}: HTTP {code}, no advert — not read, named here")
        for i, u in found:
            todo.setdefault(i, u)
    if not todo:
        die(f"{SITEMAP}: {len(maps)} jobs sitemap(s) and no advert — the sitemap changed; a misreading, not an empty board.", EXIT_PARTIAL)
    read, emitted, closed, old, nav, undated, unsaid, not_opened = 0, 0, 0, 0, 0, 0, 0, 0
    for ad_id, url in todo.items():
        if a.limit and emitted >= a.limit:
            not_opened += 1
            continue
        code, page = get(url)
        rec = advert(page, ad_id, url) if code == 200 else None
        if rec is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, neither JobPosting nor «Om stillingen» — not read, named here")
            continue
        read += 1
        if rec["closes"] and rec["closes"] < today:
            closed += 1
            continue
        if not rec["closes"] and rec["posted"] and (today - rec["posted"]).days > a.max_age:
            old += 1
            continue
        if rec["origin"] == "nav":
            nav += 1
            if a.without_nav:
                continue
        undated += rec["closes"] is None
        unsaid += rec["origin"] is None
        for k in ("posted", "closes"):
            rec[k] = rec[k].isoformat() if rec[k] else None
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    note(f"the jobs sitemap names {len(todo)} advert(s), {read} read, {len(unread)} unread"
         + (f", {not_opened} not opened (--limit)" if not_opened else "") + f": **{emitted} emitted** ({undated} with no closing "
         f"date, {unsaid} whose page does not say where they come from), {closed} past their closing date, {old} with none and older "
         f"than {a.max_age} days (--max-age), set aside; {nav} open advert(s) carry NAV's identifier, "
         + ("set aside (--without-nav)." if a.without_nav else "emitted with `origin: nav` and `nav_uuid`: NAV's own board holds them too."))
    if unread:
        sys.exit(EXIT_PARTIAL)
    if not emitted:
        note("nothing emitted: " + ("every open advert came from NAV, and --without-nav sets those aside." if nav else "no open advert."))
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Helse- og sosialjobb: every advert of the jobs sitemap, opened once; NAV's are named.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the sitemap's adverts, 2 s apart (148 on 2026-12-10, about five minutes)")
    s_.add_argument("--without-nav", action="store_true", help="set aside, counted, the adverts NAV supplies (default: emitted with origin nav)")
    s_.add_argument("--max-age", type=int, default=60, help="days, for an advert with no closing date (default 60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
