#!/usr/bin/env python3
"""Emploi Dakar (`www.emploidakar.com`, Senegal) — the advert sitemap its rules declare, then each
advert's own `JobPosting`.

  emploidakar.py list [--max-age DAYS] [--limit N]

THE ROUTE (#2053): `robots.txt` declares `job_listing-sitemap.xml`, 267 `/offre-demploi/<slug>/`
on 2026-12-10. Each advert page carries a `JobPosting`: title, employer, place, `datePosted`,
`validThrough`, `employmentType`. The list page `/offres-demploi-au-senegal/` is empty in the HTML:
WP Job Manager fills it by an AJAX call, which is never made. The board states no total of its own,
so the sitemap is the only count.

WHAT IS EMITTED: an advert whose `validThrough` is today or later. With no `validThrough`, only one
posted at most `--max-age` days ago (60 by default). Calls for tenders, scholarships and courses for
sale («Formations et Certifications …»), told by their title, are counted apart and never emitted. «Appel à candidatures» is how a job is advertised
here: it is kept.

THE COUNTRY is read from the place the advert writes («Dakar, Sénégal»). When the place names
another country, or neither Senegal nor Dakar («Sacré-Cœur 3»), `country` is null and the run says how
many: SN is never stamped.

«02 Prestataires …»: the number is in the title as written; it never multiplies a row. The text of
the advert is counted (`description_chars`), never copied, and the employer's links are not carried.

THE RULES (2026-12-10): `*` refuses `/wp-admin/`, `/wp-includes/`, `/resume/`, `/CV/` and the
applications' uploads; none is asked. The alert form, its nonce, and the pages to post an offer or a
CV are never used. No `Crawl-delay`: 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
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
from _ldjson import one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.emploidakar.com"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/job_listing-sitemap.xml"
AD = re.compile(r"^https://www\.emploidakar\.com/offre-demploi/([^/?#]+)/?$")
MAX_AGE = 60
# told by the TITLE, accents folded; «appel a candidatures» is a job here and is not in either
TENDER = re.compile(r"\b(?:appels? d.offres?|avis d.appel|manifestations? d.interet|demande de (?:prix|cotation)s?|"
                    r"consultation de fournisseurs?|acquisition d)", re.I)
GRANT = re.compile(r"^(?:\W*)(?:bourses?\b|scholarships?\b|concours de bourses?\b|programme de bourses?\b)", re.I)

COURSE = re.compile(r"^\W*formations?\b", re.I)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "contract", "contract_label",
        "posted", "closes", "description_chars")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[emploidakar] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "fr,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", htmlmod.unescape(s or "")))).strip()


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if not unicodedata.combining(c))


def set_aside(title):
    """«tender», «scholarship», «course» or None, by the title alone."""
    t = fold(title).replace("’", "'")
    return "tender" if TENDER.search(t) else "scholarship" if GRANT.search(t) else "course" if COURSE.search(t) else None


def day(s):
    try:
        return datetime.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def record(url, page):
    """The advert's record from its JobPosting, or None when the page carries none with a title."""
    jp = next((p for p in postings(page) if isinstance(p, dict) and p.get("title")), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address")
    if isinstance(addr, dict):
        addr = ", ".join(str(addr[k]) for k in ("addressLocality", "addressRegion", "addressCountry") if addr.get(k))
    place = text(addr) or None
    pid = re.search(r"\bpostid-(\d+)\b", page)
    ident = pid.group(1) if pid else AD.match(url).group(1)
    label = re.search(r'(?s)<li class="job-type [^"]*">(.*?)</li>', page)
    kind = jp.get("employmentType")
    return {"source": "emploidakar",
            "country": "SN" if re.search(r"\b(?:senegal|dakar)\W*$", fold(place or ""), re.I) else None,
            "ledger_id": f"emploidakar:{ident}", "id": ident, "url": url, "title": text(jp["title"]),
            "employer": text(one(jp.get("hiringOrganization")).get("name")) or None, "location": place,
            "contract": kind if isinstance(kind, list) else [kind] if kind else None,
            "contract_label": text(label.group(1)) if label else None,
            "posted": str(day(jp.get("datePosted")) or "") or None, "closes": str(day(jp.get("validThrough")) or "") or None,
            "description_chars": len(text(jp.get("description")))}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(datetime.timezone.utc).date()     # Dakar keeps UTC
    cut = today - datetime.timedelta(days=a.max_age)
    code, xml = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}.")
    urls = list(dict.fromkeys(u for u in (htmlmod.unescape(x) for x in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)) if AD.match(u)))
    if not urls:
        die(f"{SITEMAP}: no advert address — the sitemap changed; a misreading, not an empty board.", EXIT_PARTIAL)
    n = collections.Counter()
    unread, abroad = [], collections.Counter()
    for url in urls:
        code, page = get(url)
        if code in (404, 410):
            n["gone"] += 1
            continue
        r = record(url, page) if code == 200 else None
        if r is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, no JobPosting read — not read, named here")
            continue
        kind = set_aside(r["title"])
        if kind:
            n[kind] += 1
            continue
        closes, posted = day(r["closes"]), day(r["posted"])
        if closes and closes < today:
            n["closed"] += 1
            continue
        if not closes and (posted is None or posted < cut):
            n["old"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            n["over"] += 1
            continue
        n["undated"] += not closes
        if r["country"] is None:
            abroad[r["location"] or "no place"] += 1
        print(json.dumps({k: r.get(k) for k in KEEP}, ensure_ascii=False))
        n["emitted"] += 1
    note(f"{len(urls)} in the sitemap (the board states no total of its own); **{n['emitted']} emitted**, {n['undated']} of them "
         f"without a closing date; {n['closed']} closed (`validThrough` past), {n['old']} without a closing date and older than "
         f"{a.max_age} days (`--max-age`), {n['tender']} tender(s), {n['scholarship']} scholarship(s) and {n['course']} course(s) set aside by their title, "
         f"{n['gone']} gone (404/410), {len(unread)} not read" + (f", {n['over']} open beyond --limit" if n["over"] else "") + ".")
    if abroad:
        note(f"{sum(abroad.values())} emitted whose place ends on neither Senegal nor Dakar (`country` null): "
             + "; ".join(f"{k} ({v})" for k, v in abroad.most_common(10)) + ".")
    if len(unread) == len(urls):
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Emploi Dakar: the declared advert sitemap, then each advert's JobPosting; open adverts only.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every open advert of the sitemap — one request each, about ten minutes")
    s.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"an advert with no closing date is emitted only at most this many days old (default {MAX_AGE})")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
