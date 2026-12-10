#!/usr/bin/env python3
"""Jobnet (`jobnet.dk`, Denmark): the public employment service (STAR), read from the list address
its own search page calls, cut by the page's own facets because one list stops at 10 000 adverts.

  jobnet_dk.py list [--query TEXT] [--region NAME] [--limit N] [--max-age 60]

THE RULES (#1789): `jobnet.dk/robots.txt` answers 404, so no rule is written. Every URL is still
guarded with `agents=("claude-user",)`, and only `/bff/FindJob/Search` is ever asked.

THE HEADER

`/bff/FindJob/Search` answers 401 to a request without `X-CSRF: 1`. It is the fixed, public header
the site's page sends for every anonymous visitor; it identifies nobody and is not a token. The
project's owner ruled on 2026-12-10 that the adapter may send it, to this host only. A 401, 403 or
429 stops the run: no other identity, no other header, no sign-in.

THE ROUTE — AND THE SILENT CEILING

The address pages with `resultsPerPage` and `pageNumber`. **Past 10 000 adverts it answers 200 with
an empty list and the same total** (page 100 of 100 holds 100 adverts, page 101 none, 2026-12-10).
So a total above 10 000 is read in slices, taken from the facets of the first answer of each run:

1. one slice per occupation area (`occupationAreas`, 22 on 2026-12-10, the largest 2 998). The areas
   do not cover everything: they summed to 20 396 of 21 003;
2. then the occupations (`occupations`) whose stated count is not reached yet, several in one
   request. Every advert has one occupation, and those counts sum to the total.

A total of 10 000 or less (a `--query`, a `--region`) is read directly.

THE RECORD

Title, occupation, employer and its CVR (company register) number, municipality, postal code and
district, country, dates, part time, address. `url` is the employer's or source board's own page
when Jobnet says the advert is external (`external: true`), else Jobnet's `/find-job/<id>`, the
address its page builds. `country` is the ISO code the answer's own country facet gives for the
advert's country. An advert past its deadline is counted, never emitted; one without a deadline is
kept for `--max-age` days from its publication.

Never emitted: `description` (it can name people) and `workPlaceAddress` (a street), which is
declared in `withheld_fields`. 2 s between requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body, decompress_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobnet.dk"
BASE = f"https://{HOST}"
SEARCH = "/bff/FindJob/Search"
PER_PAGE = 100
CEILING = 10000   # adverts one list serves; past it, 200 and an empty list
BATCH = 20        # occupations asked together in the second pass
REGIONS = ("HovedstadenOgBornholm", "Midtjylland", "Syddanmark", "OevrigeSjaelland", "Nordjylland")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "external", "title", "occupation", "employer", "cvr", "place",
        "municipality", "postal_code", "posted", "closes", "part_time", "kind", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobnet_dk] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if (parts.scheme, parts.netloc, parts.path) != ("https", HOST, SEARCH):
        die(f"{url}: not the one address this tool asks for — never sent", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """`(code, text)`; code 0 when the transport itself failed, so a long walk names the page and goes on."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json",
                                                         "Accept-Encoding": "gzip", "X-CSRF": "1"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, EOFError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def address(page, query="", extra=()):
    """The query the site's page sends, with the facets as the repeated parameters it uses."""
    return f"{BASE}{SEARCH}?" + urllib.parse.urlencode(
        [("resultsPerPage", PER_PAGE), ("pageNumber", page), ("orderType", "BestMatch"), ("kmRadius", 50),
         ("searchString", query), ("source", "FindJob")] + list(extra))


def answer(body):
    """The answer as a dict with its two load-bearing keys, or None."""
    try:
        d = json.loads(body)
    except ValueError:
        return None
    ok = isinstance(d, dict) and isinstance(d.get("jobAds"), list) and isinstance(d.get("totalJobAdCount"), int)
    return d if ok else None


def facet(d, name):
    rows = (d.get("searchFacets") or {}).get(name) or []
    return [(str(x["identifier"]), x.get("jobAdCount") or 0) for x in rows if x.get("identifier")]


def countries(d):
    """{label as adverts write it: ISO code}, from the answer's own country facet."""
    rows = (d.get("searchFacets") or {}).get("countries") or []
    return {x["label"]: x["identifier"] for x in rows
            if x.get("label") and re.fullmatch(r"[A-Z]{2}", str(x.get("identifier") or ""))}


def text(v):
    return (re.sub(r"\s+", " ", v).strip() or None) if isinstance(v, str) else None


def day(v):
    """The local day of `2026-12-21T22:59:00+01:00`, or None."""
    m = re.match(r"\d{4}-\d{2}-\d{2}", v) if isinstance(v, str) else None
    try:
        return datetime.date.fromisoformat(m.group(0)) if m else None
    except ValueError:
        return None


def occupation_id(ad):
    return (ad.get("conceptUriDa") or "").rsplit("/", 1)[-1]


def record(ad, iso):
    ident, external = ad["jobAdId"], bool(ad.get("isExternal"))
    link = text(ad.get("jobAdUrl")) if external else None
    link = link if link and re.match(r"https?://", link) else None
    posted, closes = day(ad.get("publicationDate")), day(ad.get("applicationDeadline"))
    rec = {"source": "jobnet_dk", "country": iso.get(text(ad.get("country"))), "ledger_id": f"jobnet_dk:{ident}", "id": ident,
           "url": link or f"{BASE}/find-job/{ident}", "external": external, "title": text(ad.get("title")),
           "occupation": text(ad.get("occupation")), "employer": text(ad.get("hiringOrgName")), "cvr": text(ad.get("cvr")),
           "place": text(ad.get("postalDistrictName")) or text(ad.get("municipality")),
           "municipality": text(ad.get("municipality")),
           "postal_code": str(ad["postalCode"]) if ad.get("postalCode") else None,
           "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
           "part_time": ad.get("workHourPartTime"), "kind": text(ad.get("jobAnnouncementTypeName"))}
    if text(ad.get("workPlaceAddress")):
        rec["withheld_fields"], rec["contacts_withheld"] = ["street"], True
    return rec


class Walk:
    """Reads slices and hands each advert, once, to `take`."""

    def __init__(self, get, query, base, take):
        self.get, self.query, self.base, self.take = get, query, list(base), take
        self.seen, self.by_occupation, self.unread = set(), {}, []
        self.pages = self.repeats = self.unnamed = self.retried = 0
        self.stop = None

    def ask(self, page, extra):
        url = address(page, self.query, self.base + list(extra))
        code, body = self.get(url)
        if code == 0 or 500 <= code < 600:   # a passing failure is asked once more, never a refusal
            self.retried += 1
            code, body = self.get(url)
        d = answer(body) if code == 200 else None
        if d is None:
            self.unread.append(url)
            note(f"{url}: HTTP {code}{', not the list answer' if code == 200 else ''} — not read, named here")
            if code in (401, 403, 429):
                self.stop = f"stopped: the host answered HTTP {code}, the rest was not asked"
        else:
            self.pages += 1
        return d

    def absorb(self, d):
        for ad in d["jobAds"]:
            if self.stop:
                return
            ident = ad.get("jobAdId")
            if not ident or not text(ad.get("title")):
                self.unnamed += 1
            elif ident in self.seen:
                self.repeats += 1
            else:
                self.seen.add(ident)
                occ = occupation_id(ad)
                self.by_occupation[occ] = self.by_occupation.get(occ, 0) + 1
                self.stop = self.take(ad)

    def slice(self, extra, first=None):
        """Every page of one slice. An empty page before the stated end ends it: past the end the host says nothing else."""
        page, d = 1, first
        while not self.stop:
            d = d or self.ask(page, extra)
            if d is not None:
                self.absorb(d)
                last = -(-min(d["totalJobAdCount"], CEILING) // PER_PAGE)
                if page >= last or not d["jobAds"]:
                    return
            elif page == 1 or page >= last:
                return
            page, d = page + 1, None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    cut = today - datetime.timedelta(days=a.max_age)
    n = {"emitted": 0, "closed": 0, "old": 0, "undated": 0, "external": 0, "nocountry": 0, "street": 0}
    iso = {}

    def take(ad):
        rec = record(ad, iso)
        if rec["closes"] and rec["closes"] < today.isoformat():
            n["closed"] += 1
            return None
        if not rec["closes"] and rec["posted"] and rec["posted"] < cut.isoformat():
            n["old"] += 1
            return None
        print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
        n["emitted"] += 1
        n["undated"] += not rec["posted"] and not rec["closes"]
        n["external"] += rec["external"]
        n["nocountry"] += rec["country"] is None
        n["street"] += "withheld_fields" in rec
        return f"stopped by --limit {a.limit}" if a.limit and n["emitted"] >= a.limit else None

    walk = Walk(get, a.query or "", [("regions", a.region)] if a.region else [], take)
    first = walk.ask(1, ())
    if first is None:
        die("the list was not read — " + (walk.stop or "a misreading or an outage, not an empty board") + ".", EXIT_PARTIAL)
    stated = first["totalJobAdCount"]
    if stated and not first["jobAds"]:
        die(f"{stated} adverts stated and none served — a misreading, not an empty board.", EXIT_PARTIAL)
    iso.update(countries(first))
    areas = late = 0
    if stated <= CEILING:
        walk.slice((), first=first)
    else:
        todo = [(i, c) for i, c in facet(first, "occupationAreas") if c]
        if not todo:
            die("no occupation area in the answer's facets — the shape changed, and one list stops at 10 000.", EXIT_PARTIAL)
        for ident, count in todo:
            if walk.stop:
                break
            if count > CEILING:
                note(f"area {ident} states {count}, above the {CEILING} one list serves — its end is read by occupation")
            walk.slice([("occupationAreas", ident)])
            areas += 1
        short = [i for i, c in facet(first, "occupations") if c > walk.by_occupation.get(i, 0)]
        for k in range(0, len(short), BATCH):
            if walk.stop:
                break
            walk.slice([("occupations", i) for i in short[k:k + BATCH]])
            late += len(short[k:k + BATCH])
    missing = stated - len(walk.seen)
    route = f"{areas} occupation area(s), then {late} occupation(s) still short" if areas else "one list"
    note(f"**{n['emitted']} emitted** from {len(walk.seen)} distinct advert(s) on {walk.pages} page(s) ({route}); the site states {stated} "
         f"(`totalJobAdCount`)" + (f", {missing} more than read" if missing > 0 else f", {-missing} fewer than read" if missing else "")
         + f". Set aside: {n['closed']} closed by their own deadline, {n['old']} without a deadline and published before {cut.isoformat()} "
         f"({a.max_age} days), {walk.unnamed} without id or title. {walk.repeats} repeat(s) met again; of the emitted, {n['external']} "
         f"external, {n['undated']} undated, {n['nocountry']} without an established country, {n['street']} with a street withheld. "
         f"{len(walk.unread)} page(s) unread, {walk.retried} asked twice after a server failure." + (f" {walk.stop}." if walk.stop else ""))
    if walk.unread or walk.unnamed or (missing > 0 and not walk.stop):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobnet (Denmark): the public employment service's whole list, or one search.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the list, cut by occupation when it exceeds 10 000")
    s_.add_argument("--query", help="the site's own free-text search")
    s_.add_argument("--region", choices=REGIONS, help="one of the site's five regions")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    s_.add_argument("--max-age", type=int, default=60, help="days since publication, for an advert without a deadline (default 60)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
