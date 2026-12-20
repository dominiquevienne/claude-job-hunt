#!/usr/bin/env python3
"""PageUp «careersite» (the newer PageUp product, a Rails application): the openings of one employer. Issue #835.

  pageup_careersite.py list --host careers.duratec.com.au [--query engineer] [--max-ads 60 | --full] [--max-age 60] [--limit N]
  pageup_careersite.py ad https://careers.duratec.com.au/jobs/<slug>

THE PRODUCT is not the classic PageUp site of `pageup.py` (`/cw/<lang>/listing/`). It serves `/jobs/search` and
`/jobs/<slug>`, on the employer's own domain (`careers.duratec.com.au`, `jobs.yooralla.com.au`,
`careers.sapowernetworks.com.au`) or on a `<hash>.careersite.pageuppeople.com` host. Its `robots.txt` tells it apart:
it refuses `/pages/*/blocks/` and `/jobs/search?query=`, writes `Crawl-delay: 5`, and declares the employer's sitemap.
The classic site's rules refuse `/admin`, `/awake`, `/uat`… instead (#2383).

THE ROUTE, read 2026-12-12: the sitemap the rules declare lists every advert (`/jobs/<slug>`, with `lastmod`); each advert
page carries a full `JobPosting` (`datePosted`, `validThrough`, place, `employmentType`). The search page is never asked
here: on SA Power Networks' site (2026-12-08) its rows were not in the served HTML, and its `?query=` is refused. That is
not true of every instance: the «career pages» of two governments, `search.jobs.wa.gov.au` and
`careers.jobs.tas.gov.au` (2026-12-20), serve their cards and their count in `/jobs/search`, and `_careerpages.py`
reads them (`wa_jobs.py`, `tas_jobs.py`). 5 s between requests is the host's.

`validThrough` IS NOT A CLOSING DATE: the 16 adverts read on 2026-12-12 all said 2027-03-11T19:30:39Z, posted between
2026-09-23 and 2026-12-10 alike -- the time the page was made, plus 90 days. It is not emitted; the posting date and
`--max-age` decide, and the sitemap lists the adverts the site still serves.

THE TERMS: PageUp publishes only the terms of its APIs, which bind a registered developer, not a careers site's visitor.
Each employer's own apply: Duratec limits copying to personal use; Yooralla links none. The card says which text binds what.

NEVER: the application form, an account, a CV, a contact; the advert's text leaves as its length only.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re
import urllib.parse

import _adverts
import _robots

SOURCE = "pageup-careersite"
HOST = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+")
SLUG = re.compile(r"/jobs/([A-Za-z0-9][A-Za-z0-9-]*)/?")
SIGNATURE = ("/pages/*/blocks/", "/jobs/search?query=")
MAX_ADS = 60

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def host_of(arg):
    """The employer's careers host, from a host or from any address on it."""
    s = (arg or "").strip()
    host = urllib.parse.urlsplit(s if "://" in s else "https://" + s).netloc.lower()
    if not HOST.fullmatch(host) or host.endswith(".pageuppeople.com") and not host.endswith(".careersite.pageuppeople.com"):
        _adverts.Reader(SOURCE, "x", own=5.0).die(f"{arg}: give the careers host, as careers.duratec.com.au.")
    return host


def reader(host):
    return _adverts.Reader(SOURCE, host, own=5.0, lang="en")


def adverts(body, host):
    """`[(slug, url)]` of the sitemap's adverts on this host, the latest `lastmod` first, each once."""
    found = {}
    for block in re.findall(r"(?s)<url>(.*?)</url>", body or ""):
        loc = re.search(r"<loc>\s*([^<\s]+)\s*</loc>", block)
        mod = re.search(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", block)
        parts = urllib.parse.urlsplit(loc.group(1)) if loc else None
        m = SLUG.fullmatch(parts.path) if parts and parts.netloc.lower() == host else None
        if m and m.group(1) != "search":
            found.setdefault(m.group(1), (mod.group(1) if mod else "", f"https://{host}/jobs/{m.group(1)}"))
    return [(slug, url) for slug, (_mod, url) in sorted(found.items(), key=lambda kv: kv[1][0], reverse=True)]


def row(host):
    def of(p, slug, url):
        o = {"source": SOURCE, "ledger_id": f"{SOURCE}:{host}:{slug}", "id": slug, "url": url,
             "title": _adverts.title_of(p), **_adverts.facts(p, None)}
        o["closes"] = None      # `validThrough` is the page's own time plus 90 days, not a closing date
        return o
    return of


def cmd_list(a, get=None, today=None):
    host = host_of(a.host)
    r = reader(host)
    get = get or r.get
    code, rules = get(f"https://{host}/robots.txt")
    if code != 200 or not all(s in rules for s in SIGNATURE):
        r.die(f"https://{host}/robots.txt: HTTP {code}, not the rules of a PageUp careersite -- for the classic site "
              f"(`/cw/<lang>/listing/`) use pageup.py.")
    maps = [u for u in _robots.sitemaps_for(rules) if urllib.parse.urlsplit(u).netloc.lower() == host]
    if not maps:
        r.die(f"https://{host}/robots.txt declares no sitemap on {host}: no list to read.", _adverts.EXIT_PARTIAL)
    code, body = get(maps[0])
    found = adverts(body, host) if code == 200 else []
    if not found:
        r.die(f"{maps[0]}: HTTP {code}, no advert address read -- a misreading, not an empty board.", _adverts.EXIT_PARTIAL)
    _adverts.walk(r, found, row(host), queries=a.query, max_ads=None if a.full else a.max_ads, max_age=a.max_age,
                  limit=a.limit, get=get, today=today, ordered=True)


def cmd_ad(a, get=None, today=None):
    parts = urllib.parse.urlsplit(a.url)
    host, m = parts.netloc.lower(), SLUG.fullmatch(parts.path)
    if parts.scheme != "https" or not m or not HOST.fullmatch(host):
        reader("x").die(f"{a.url}: not an advert, expected https://<careers host>/jobs/<slug>.")
    r = reader(host)
    code, page = (get or r.get)(f"https://{host}/jobs/{m.group(1)}")
    p = _adverts.posting(page) if code == 200 else None
    if not p or not _adverts.title_of(p):
        r.die(f"{a.url}: HTTP {code}, no JobPosting in the page.", _adverts.EXIT_BROKEN if code in (404, 410) else _adverts.EXIT_PARTIAL)
    _adverts.emit(row(host)(p, m.group(1), f"https://{host}/jobs/{m.group(1)}"))


def main(argv=None):
    p = argparse.ArgumentParser(description="PageUp careersite: the openings of one employer, by its careers host.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the sitemap the rules declare, then the newest adverts one by one")
    s.add_argument("--host", required=True, help="the employer's careers host, as careers.duratec.com.au")
    _adverts.options(s, MAX_ADS, "5 s each, as the host asks")
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("ad", help="one advert")
    s.add_argument("url")
    s.set_defaults(fn=cmd_ad)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
