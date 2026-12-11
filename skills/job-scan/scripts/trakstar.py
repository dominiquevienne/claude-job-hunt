#!/usr/bin/env python3
"""Trakstar Hire (formerly Recruiterbox): the openings of one employer that recruits with it. Issue #2348.

  trakstar.py list --tenant cheesecakelabs [--place Oregon] [--max-age 60] [--limit N]
  trakstar.py ad https://cheesecakelabs.hire.trakstar.com/jobs/fk0za1r/
  trakstar.py check https://cheesecakelabs.hire.trakstar.com/jobs/fk0za1r/

THE RULES, read 2026-12-11 on an employer's host: `Allow: /` for everyone, except `/prepare*` and `/published_jobs_list_v2*`, never
asked. `hire.trakstar.com` itself is another host and refuses everyone: never asked. 2 s between requests is ours.

THE TERMS, read the same day: the one clause on screen scraping binds the CLIENT who buys the tool (subscription agreement, 1.7 b).
The acceptable use policy, which binds whoever uses the service, names no robot. The card says who each clause binds.

THE ROUTE takes two requests: the employer's page states its total (`total_jobs`) and links its own RSS feed, which carries every
opening: 167 of 167 where the page shows 25. The run sets one number against the other and says so when they differ.

An unknown employer answers 404 and one without openings states 0, so neither looks like the other. There is no directory.

`pubDate` is the day of posting; the sitemap's date is the last change. No closing date was filled on the 172 openings read. Some
openings stay for months: the run counts them, `--max-age` sets them aside.

The place is what the employer typed («Washington, Vancouver», «Remote»). State and country were empty on all 172, so `country` is
empty rather than guessed. An advert's `JobPosting` writes the word «None» there, and it is read as empty.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import email.utils
import json
import re
import urllib.parse
import xml.etree.ElementTree as ET

import _adverts

SOURCE = "trakstar"
DOMAIN = "hire.trakstar.com"
NS = "{https://recruiterbox.com/rss/job/}"
TENANT = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?")
AD = re.compile(r"/jobs/([A-Za-z0-9]+)/?")
FEED = re.compile(r'href="(/jobfeeds/[A-Za-z0-9_-]+)"')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def reader(tenant):
    return _adverts.Reader(SOURCE, f"{tenant}.{DOMAIN}", own=2.0, lang="en")


def said(s):
    """What was typed, or None: an empty field is served as the word «None»."""
    s = _adverts.text(s)
    return s if s and s != "None" else None


def day(s):
    """The day written in an RSS date, as written: its midnight is in India's time, and moving it would change the day."""
    d = email.utils.parsedate(s or "")
    try:
        return datetime.date(*d[:3]) if d else None
    except ValueError:
        return None


def front(page):
    """(employer, total stated, feed path) of an employer's page; what is missing is None."""
    name = re.search(r'<h1 class="company-header-title">\s*Jobs at\s+([^<]+?)\s*</h1>', page)
    total = re.search(r"\btotal_jobs:\s*(\d+)\b", page)
    feed = FEED.search(page)
    return (_adverts.text(name.group(1)) if name else None), (int(total.group(1)) if total else None), (feed.group(1) if feed else None)


def openings(xml, host):
    """([(id, item)], entries without an id of this host or without a title), or None when this is not the feed."""
    try:
        root = ET.fromstring(xml.encode("utf-8"))
    except ET.ParseError:
        return None
    if root.tag != "rss" or root.find("channel") is None:
        return None
    found, broken = {}, 0
    for it in root.iter("item"):
        parts = urllib.parse.urlsplit((it.findtext("link") or "").strip())
        m = AD.fullmatch(parts.path)
        if not m or parts.netloc.lower() != host or not said(it.findtext("title")):
            broken += 1
            continue
        found.setdefault(m.group(1), it)
    return list(found.items()), broken


def row(tenant, i, it, employer):
    def job(k):
        return said(it.findtext(NS + k))
    posted, closing, kind = day(it.findtext("pubDate")), job("closeDte"), job("positionType")
    closes = _adverts.day(closing) or day(closing)
    body = re.search(r'(?s)<div id="job_description">(.*?)(?:<div id="how_to_apply">|\Z)', it.findtext("description") or "")
    return {"source": SOURCE, "ledger_id": f"{SOURCE}:{tenant}:{i}", "id": i, "url": f"https://{tenant}.{DOMAIN}/jobs/{i}/",
            "title": said(it.findtext("title")), "employer": employer, "place": job("locationCity"), "region": job("locationState"),
            "country": _adverts.country_code(job("locationCountry")), "field": job("team"), "employment_type": [kind] if kind else None,
            "training": "intern" in (kind or "").lower(), "posted": posted.isoformat() if posted else None,
            "closes": closes.isoformat() if closes else None,
            "description_chars": len(_adverts.text(body.group(1))) or None if body else None}, bool(closing and not closes)


def cmd_list(a, get=None, today=None):
    tenant, today = a.tenant.strip().lower(), today or datetime.date.today()
    if not TENANT.fullmatch(tenant):
        reader("x").die(f"--tenant {a.tenant}: give the first word of the address, `cheesecakelabs` in https://cheesecakelabs.{DOMAIN}/.")
    r = reader(tenant)
    get, base = get or r.get, f"https://{tenant}.{DOMAIN}"
    code, page = get(base + "/")
    if code == 404:
        r.die(f"{base}/: HTTP 404, no such employer. This is not an employer without openings.")
    employer, total, feed = front(page) if code == 200 else (None, None, None)
    if total is None or feed is None:
        r.die(f"{base}/: HTTP {code}, no total or no feed in the page -- a misreading, not an empty board.", _adverts.EXIT_PARTIAL)
    if not total:
        r.note(f"**0 emitted**: the page of {employer or tenant} states 0 openings. The feed was not asked.")
        return
    code, xml = get(base + feed)
    read = openings(xml, f"{tenant}.{DOMAIN}") if code == 200 else None
    if read is None:
        r.die(f"{base}{feed}: HTTP {code}, not the feed, while the page states {total} opening(s).", _adverts.EXIT_PARTIAL)
    found, broken = read
    n = dict.fromkeys(("emitted", "closed", "training", "elsewhere", "aged", "set_aside", "undated", "unclear"), 0)
    for i, it in found:
        if a.limit and n["emitted"] >= a.limit:
            break
        o, unclear = row(tenant, i, it, employer)
        closes, posted = _adverts.day(o["closes"]), _adverts.day(o["posted"])
        if closes and closes < today:
            n["closed"] += 1
            continue
        if a.place and _adverts.fold(a.place) not in _adverts.fold(" ".join(o[k] or "" for k in ("place", "region", "country"))):
            n["elsewhere"] += 1
            continue
        age = (today - posted).days if posted else None
        if a.max_age is not None and age is not None and age > a.max_age:
            n["set_aside"] += 1
            continue
        _adverts.emit(o)
        n["emitted"] += 1
        n["unclear"] += unclear
        n["undated"] += age is None
        n["aged"] += age is not None and age > _adverts.MAX_AGE
        n["training"] += _adverts.finish(dict(o))["training"]
    r.note(f"**{n['emitted']} emitted** from {len(found)} opening(s) in the feed of {employer or tenant}, {total} stated by its page"
           + ("" if len(found) + broken == total else " -- THE TWO DIFFER") + ". "
           + f"{n['closed']} past their closing date, set aside. "
           + (f"{n['elsewhere']} not in {a.place}. " if a.place else "")
           + (f"{n['set_aside']} posted more than {a.max_age} days ago, set aside. " if a.max_age is not None else
              f"{n['aged']} posted more than {_adverts.MAX_AGE} days ago, still in the list (`--max-age` sets them aside). ")
           + f"{n['training']} internship(s) or training place(s) (`training`); {n['undated']} without a date; {n['unclear']} whose closing "
             f"date could not be read; {broken} entr(ies) not read."
           + (f" Stopped by --limit {a.limit}." if a.limit and n["emitted"] >= a.limit else ""))
    if broken or len(found) < total:
        sys.exit(_adverts.EXIT_PARTIAL)


def advert(url):
    """(tenant, id, the address asked) of an advert, or a stop."""
    parts = urllib.parse.urlsplit(url)
    host, m = parts.netloc.lower(), AD.fullmatch(parts.path)
    tenant = host[:-len(DOMAIN) - 1] if host.endswith("." + DOMAIN) else ""
    if parts.scheme != "https" or not m or not TENANT.fullmatch(tenant):
        reader("x").die(f"{url}: not an advert, expected https://<tenant>.{DOMAIN}/jobs/<id>/.")
    return tenant, m.group(1), f"https://{tenant}.{DOMAIN}/jobs/{m.group(1)}/"


def state(code, page):
    """(`open`, `closed` or `unverified`, why, the JobPosting)."""
    if code in (404, 410):
        return "closed", f"HTTP {code}: no advert has this address", None
    p = _adverts.posting(page) if code == 200 else None
    if p and _adverts.title_of(p):
        return "open", "the page carries its JobPosting", p
    return "unverified", f"HTTP {code}, no advert in the page", None


def cmd_ad(a, get=None):
    tenant, i, url = advert(a.url)
    r = reader(tenant)
    what, why, p = state(*(get or r.get)(url))
    if not p:
        r.die(f"{url}: {what} -- {why}.", _adverts.EXIT_BROKEN if what == "closed" else _adverts.EXIT_PARTIAL)
    f = _adverts.facts(p, None)
    f.update({k: said(f[k]) for k in ("place", "region")})
    f["description_chars"] = len(_adverts.text(_adverts.text(str(p.get("description") or "")))) or None      # the page escapes its HTML twice
    _adverts.emit({**f, "source": SOURCE, "ledger_id": f"{SOURCE}:{tenant}:{i}", "id": i, "url": url, "title": _adverts.title_of(p)})


def cmd_check(a, get=None):
    tenant, _i, url = advert(a.url)
    what, why, _p = state(*(get or reader(tenant).get)(url))
    print(json.dumps({"url": url, "state": what, "evidence": why}, ensure_ascii=False))
    if what == "unverified":
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Trakstar Hire: the openings of one employer.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every opening of one employer")
    s.add_argument("--tenant", required=True, help="the first word of its careers address, before .hire.trakstar.com")
    s.add_argument("--place", help="keep the openings whose place contains this, as the employer typed it")
    s.add_argument("--max-age", type=int, help="set aside the openings posted more than N days ago")
    s.add_argument("--limit", type=int, help="emit at most N openings (printed as a stop)")
    s.set_defaults(fn=cmd_list)
    for name, fn, what in (("ad", cmd_ad, "one advert"), ("check", cmd_check, "is an advert still open")):
        s = sub.add_parser(name, help=what)
        s.add_argument("url")
        s.set_defaults(fn=fn)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
