#!/usr/bin/env python3
"""Studentski-poslovi.hr (`studentski-poslovi.hr`, Croatia): student jobs, from the sitemap the site declares,
then each advert for its `JobPosting`.

  studentski_poslovi.py list [--town zagreb] [--word WORD] [--max-adverts N]

THE RULES (#2252): `*` applies to Claude-User. It asks for 10 s between two requests and refuses the search
`/pretraga`, `/api/`, `/svida-mi-se/` and the accounts. The sitemap and the adverts are outside the refusal.
The search is never asked, by any route. Every URL is guarded with `agents=("claude-user",)`.

THE ROUTE. `/sitemap.xml` names every advert as `/posao/<title>-<town>-<number>`, and every town as
`/poslovi/<town>`. So `--town` and `--word` are answered from the addresses, before anything is opened: at
10 s an advert the whole board would take an hour and a half. The towns known are the sitemap's own. An
advert whose address ends with no known town is opened all the same, and its own town decides.

THE RECORD. Title, employer, town, posting day, last day (`closes`) and hourly pay, from the advert's
`JobPosting`. An advert past its last day is counted, never emitted; with no last day, 60 days after its
posting. `contract` is always «student»: in Croatia these jobs need a student's contract. The description, the
street and the contact (the page prints e-mails) are never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "studentski-poslovi.hr"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/sitemap.xml"
STALE_DAYS = 60

ADVERT = re.compile(r"<loc>\s*(https://studentski-poslovi\.hr/posao/([^<\s/]+)-(\d+))\s*</loc>")
TOWN = re.compile(r"<loc>\s*https://studentski-poslovi\.hr/poslovi/([^<\s/]+)\s*</loc>")
JSONLD = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "city", "contract", "posted", "closes",
        "pay_min", "pay_max", "pay_currency", "pay_per", "description_chars")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[studentski_poslovi] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=10.0)      # the site's own `Crawl-delay: 10`


def fetch(url):
    """(code, body). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "hr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    s = s if isinstance(s, str) else ""
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", htmlmod.unescape(s)))).strip()


def slug(s):
    """«Đakovo» → `dakovo`, as the site writes it in its addresses."""
    s = unicodedata.normalize("NFKD", (s or "").lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")


def town_of(name, towns):
    """The town an advert's address ends with, the longest the sitemap knows, or None."""
    bits = name.split("-")
    return next((t for t in ("-".join(bits[k:]) for k in range(1, len(bits))) if t in towns), None)


def iso(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10])
    except (TypeError, ValueError):
        return None


def posting(page):
    for block in JSONLD.findall(page):
        try:
            d = json.loads(block, strict=False)
        except ValueError:
            continue
        for x in d if isinstance(d, list) else [d]:
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def part(d, *keys):
    for k in keys:
        d = d.get(k) if isinstance(d, dict) else None
    return d


def record(url, ident, d):
    v = part(d, "baseSalary", "value")
    low = part(v, "minValue") if part(v, "value") is None else part(v, "value")
    high = part(v, "maxValue") if part(v, "value") is None else part(v, "value")
    paid = low is not None or high is not None
    posted, closes = iso(d.get("datePosted")), iso(d.get("validThrough"))
    return {"source": "studentski_poslovi", "country": text(part(d, "jobLocation", "address", "addressCountry")) or None,
            "ledger_id": f"studentski_poslovi:{ident}", "id": ident, "url": url, "title": text(d.get("title")),
            "employer": text(part(d, "hiringOrganization", "name")) or None,
            "city": text(part(d, "jobLocation", "address", "addressLocality")) or None, "contract": "student",
            "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
            "pay_min": low, "pay_max": high, "pay_currency": part(d, "baseSalary", "currency") if paid else None,
            "pay_per": part(v, "unitText") if paid else None, "description_chars": len(text(d.get("description")))}


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or datetime.date.today()
    code, body = get(SITEMAP)
    found, towns = {m.group(3): m for m in ADVERT.finditer(body)}, set(TOWN.findall(body))
    if code != 200 or not found or not towns:
        die(f"{SITEMAP}: HTTP {code}, {len(found)} advert(s) and {len(towns)} town(s) read in it — "
            f"{'the markup changed; a misreading, not an empty board' if code == 200 else 'it was not read'}.", EXIT_PARTIAL)
    town, word = slug(a.town), slug(a.word)
    if a.town and town not in towns:
        die(f"--town {a.town!r}: the site names no such town among its {len(towns)}. A county or a region is not a town.")
    kept, unnamed = [], 0
    for ident in sorted(found, key=int, reverse=True):          # the newest number first
        name = found[ident].group(2)
        if word and word not in name:
            continue
        t = town_of(name, towns)
        if town and t and t != town:
            continue
        unnamed += t is None
        kept.append(ident)
    emitted = closed = stale = gone = unread = elsewhere = undated = 0
    for ident in kept[:a.max_adverts]:
        url = found[ident].group(1)
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        d = posting(page) if code == 200 else None
        rec = record(url, ident, d) if d else None
        if not rec or not rec["title"]:
            unread += 1
            note(f"{url}: HTTP {code}, no JobPosting with a title — not emitted.")
            continue
        if town and slug(rec["city"]) != town and town_of(found[ident].group(2), towns) is None:
            elsewhere += 1
            continue
        if rec["closes"] and rec["closes"] < today.isoformat():
            closed += 1
            continue
        if not rec["closes"] and (not rec["posted"] or (today - iso(rec["posted"])).days > STALE_DAYS):
            stale += 1
            continue
        undated += not rec["closes"]
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False), flush=True)
        emitted += 1
    left = max(0, len(kept) - a.max_adverts)
    note(f"**{emitted} emitted**; the sitemap names {len(found)} adverts, {len(kept)} of them kept by "
         f"{' and '.join(x for x in (town and '--town ' + town, word and '--word ' + word) if x) or 'no filter'} "
         f"({unnamed} whose address names no town), {min(len(kept), a.max_adverts)} opened. Set aside: {closed} past their last day, "
         f"{stale} undated and older than {STALE_DAYS} days, {gone} no longer there, {elsewhere} in another town. "
         f"{undated} emitted without a last day. {unread} advert(s) unread. "
         f"{f'Stopped by --max-adverts {a.max_adverts}: {left} not opened. ' if left else ''}"
         f"Student contracts only. The number the home page states is not read here.")
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Studentski-poslovi.hr (Croatia): student jobs, from the declared sitemap.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="filter the sitemap's adverts, then open each, 10 s apart")
    s_.add_argument("--town", help="one town, e.g. zagreb or «Slavonski Brod»")
    s_.add_argument("--word", help="a word of the title, as the address writes it")
    s_.add_argument("--max-adverts", dest="max_adverts", type=int, default=60,
                    help="open at most N adverts, newest first (default 60, about ten minutes)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
