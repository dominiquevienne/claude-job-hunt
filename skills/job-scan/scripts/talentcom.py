#!/usr/bin/env python3
"""Talent.com (`fr.talent.com`, `sn.talent.com`, `ao.talent.com`, `ca.talent.com`) — the aggregator's adverts for one country, from the sitemaps that country's host declares.

  talentcom.py discover [--country fr|sn|ao|ca] [--since YYYY-MM-DD] [--files N]
  talentcom.py search   [--country fr|sn|ao|ca] [--since YYYY-MM-DD] [--files N] [--limit N] [--max-age N]

ONE HOST PER COUNTRY (#2054). `--country` is `fr` unless said otherwise. Each host's
`robots.txt` declares its own `view-<lang>` sitemap: `view-fr` for France and Senegal,
`view-pt` for Angola, `view-en` for Canada (#2904). Only these four hosts were measured; another
one is not guessed.

Canada is read like France: 79 `view-en` files of up to 10 000 adverts (2026-12-28), so no age
limit by default and `--since` is the route; the country of a record is the advert's own
`addressCountry`.

Senegal and Angola are small enough to read whole, and their `lastmod` is not freshness: the
advert 534436379715897318, posted 2025-10-06, is in the Senegalese sitemap of 2026-12. So on
these two, an advert with no `validThrough` is emitted only when posted at most `--max-age`
days ago (60 by default); the others are counted. France keeps no age limit unless `--max-age`
is given (its route is `--since`). An advert past its own `validThrough` is never emitted.

The country of a Senegalese or Angolan record is the advert's own `addressCountry`, never the
host's. The run prints the spread of `datePosted` and of the places, and counts the adverts
whose employer is named «TEST…» («TEST ANGOLA» carries a Texas title, 2026-12-09): counted,
flagged `employer_says_test`, never dropped. `aggregated_from` is the feed code the advert's
own JobPosting carries in its logo address.

THE ENUMERATOR

`robots.txt` declares four sitemaps named by USE — `serp-fr` (result pages,
facets), `salary-fr`, `tax-calculator-fr`, `view-fr`. Only `view-fr` is the
adverts: an index of 79 files of up to 10 000 `/view?id=<18 digits>`, **each
with its own `lastmod`** (65 distinct days in `view-fr-40`, 2026-12-08). The
others are never read — they would count the board several times over. `/emploi`
answers 404 (2026-10-09): the list is not a path here.

THE ADVERT

`/view?id=N` is server-rendered (CloudFront, no challenge) with a complete
JSON-LD JobPosting: title, employer, place, `datePosted`, `employmentType`,
`occupationalCategory` (O*NET). About 370 KB a page: `search` is meant with
`--since` and `--limit`. The description is never copied, its length is given.

The id lives in a QUERY parameter: the rules are asked about `/view?id=…`, not
about `/view`. Refused by the rules: `/redirect*`, `/api/`, `/search-jobs/*`,
`/ajax/*` — none is requested. No `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as html_mod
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

# #2054: {country: (host, the sitemap family its robots.txt declares, default --max-age)}
INSTANCES = {"fr": ("fr.talent.com", "view-fr", None),
             "sn": ("sn.talent.com", "view-fr", 60),
             "ao": ("ao.talent.com", "view-pt", 60),
             "ca": ("ca.talent.com", "view-en", None)}
HOST, FAMILY, _ = INSTANCES["fr"]
CHILD = re.compile(r"(?s)<sitemap>\s*<loc>\s*([^<\s]+)\s*</loc>")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
AD_ID = re.compile(r"^(\d{6,})$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1105: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "talent-com-fr", "host": "fr.talent.com", "by": "terms", "clause": "the list of prohibited uses",
           "says": "duplicar, reproduzir, distribuir ou divulgar qualquer parte dos Serviços em qualquer meio, incluindo, "
                   "sem limitação, através de qualquer \"raspagem\" automatizada ou não automatizada para qualquer fim",
           "means": "to duplicate, reproduce, distribute or disclose any part of the Services in any medium, including, "
                   "without limitation, by any automated or non-automated \"scraping\" for any purpose",
           "boards": {"fr.talent.com": "talent-com-fr", "sn.talent.com": "talent-com-sn", "ca.talent.com": "talent-com-ca"},
           "note": "read on the Angolan edition of the terms; those of this country were not read",
           "at": "https://ao.talent.com/terms-of-service", "read": "2026-12-10",
           # **Senegal read on its own edition, 2026-12-18 (#2054)**: the same clause, in French.
           "words": {"sn.talent.com": {"clause": '5. Utilisation interdite de nos Services',
                                       "says": 'dupliquer, reproduire, distribuer ou divulguer toute partie des Services sur tout support, y compris, sans s’y limiter, par tout « moissonnage » automatisé ou non automatisé à quelque fin que ce soit',
                                       "means": 'to duplicate, reproduce, distribute or disclose any part of the Services on any medium, including, without limitation, by any automated or non-automated "harvesting" for any purpose',
                                       "note": 'read on the Senegalese edition of the terms, in French, last updated 2026-11-24',
                                       "at": "https://sn.talent.com/terms-of-service", "read": "2026-12-18"},
                     # **Canada read on its own edition, 2026-12-28 (#2904)**: the same clause, in English.
                     "ca.talent.com": {"clause": '5. Prohibited use of our Services',
                                       "says": 'duplicating, reproducing, distributing, or disclosing any part of the Services in any medium, including without limitation by any automated or non-automated "scraping" for any purpose',
                                       "means": 'to duplicate, reproduce, distribute or disclose any part of the Services in any medium, including by any automated or non-automated "scraping" for any purpose',
                                       "note": 'read on the Canadian edition of the terms, in English, last updated 2026-11-24',
                                       "at": "https://ca.talent.com/terms-of-service", "read": "2026-12-28"}}}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[talentcom] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, parts.netloc)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def fetch(url):
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    _PACES.setdefault(host, Pace(host, own=2.0)).wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "pt,en;q=0.5" if host.startswith("ao.") else "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def ad_id(loc, host=HOST):
    parts = urllib.parse.urlsplit(html_mod.unescape(loc))
    if parts.netloc != host or parts.path != "/view":
        return None
    v = urllib.parse.parse_qs(parts.query).get("id", [""])[0]
    return v if AD_ID.match(v) else None


def entries(xml, host=HOST):
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        i = ad_id(loc, host)
        if i:
            out.append((i, f"https://{host}/view?id={i}", lastmod or None))
    return out


def read_sitemaps(files=None, country="fr"):
    """[(id, url, lastmod)] over the country's view children; (rows, children read, children declared, failures)."""
    host, family, _ = INSTANCES[country]
    index = f"https://{host}/sitemaps/{family}/sitemap.xml"
    code, idx = fetch(index)
    if code != 200:
        die(f"{index}: HTTP {code}.")
    kids = [html_mod.unescape(k) for k in CHILD.findall(idx)]
    if not kids:
        die(f"{index}: no <sitemap> child — the index changed; a misreading, not an empty board.", EXIT_PARTIAL)
    todo = kids[:files] if files else kids
    rows, seen, failed = [], set(), []
    for k in todo:
        c, xml = fetch(k)
        got = entries(xml, host) if c == 200 else []
        if c != 200 or not got:
            failed.append(f"{k.rsplit('/', 2)[-2]}: HTTP {c}" + ("" if c != 200 else ", no advert address"))
            continue
        for r in got:
            if r[0] not in seen:
                seen.add(r[0])
                rows.append(r)
    return rows, len(todo), len(kids), failed


def since_ok(lastmod, since):
    return not since or (lastmod or "")[:10] >= since


def feed_code(jp):
    """The feed the advert came from, as its own JobPosting writes it in the logo address, or None."""
    q = urllib.parse.urlsplit(html_mod.unescape(str(one(jp.get("hiringOrganization")).get("logo") or ""))).query
    return urllib.parse.parse_qs(q).get("feedcode", [""])[0] or None


def record(i, url, lastmod, page, country="fr"):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    said = str(addr.get("addressCountry") or "").strip().upper() or None
    employer = one(jp.get("hiringOrganization")).get("name") or None
    return {
        "source": "talentcom", "country": "FR" if country == "fr" else said,
        "ledger_id": f"talentcom:{i}", "id": i, "url": url, "lastmod": lastmod,
        "title": html_mod.unescape(jp.get("title") or "").strip() or None,
        "employer": employer, "employer_says_test": bool(re.search(r"\bTEST\b", employer or "")),
        "aggregated_from": feed_code(jp),
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType") or None,
        "occupation_code": jp.get("occupationalCategory") or None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def _scope(n_read, n_declared, failed, country="fr"):
    return (f"{n_read} of the {n_declared} {INSTANCES[country][1]} file(s) read"
            + (f"; {len(failed)} FAILED ({', '.join(failed[:3])})" if failed else ""))


def cmd_discover(a):
    country = getattr(a, "country", "fr")
    rows, n_read, n_declared, failed = read_sitemaps(a.files, country)
    kept = [r for r in rows if since_ok(r[2], a.since)]
    for i, url, lastmod in kept:
        print(json.dumps({"source": "talentcom", "country": "FR" if country == "fr" else None, "site": INSTANCES[country][0], "ledger_id": f"talentcom:{i}",
                          "id": i, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"{_scope(n_read, n_declared, failed, country)}; {len(rows)} distinct advert address(es), {len(kept)} kept"
         + (f" since {a.since}" if a.since else "") + ".")
    if not rows:
        sys.exit(EXIT_BROKEN)
    if failed:
        sys.exit(EXIT_PARTIAL)


def cmd_search(a):
    country = getattr(a, "country", "fr")
    rows, n_read, n_declared, failed = read_sitemaps(a.files, country)
    todo = [r for r in rows if since_ok(r[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    today = getattr(a, "today", None) or datetime.datetime.now(datetime.timezone.utc).date()
    max_age = getattr(a, "max_age", None)
    max_age = INSTANCES[country][2] if max_age is None else max_age
    cut = (today - datetime.timedelta(days=max_age)).isoformat() if max_age is not None else None
    emitted, gone, bad, closed, old, undated, tests = 0, 0, 0, 0, 0, 0, 0
    posted, places = [], collections.Counter()
    for i, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad - closed - old - undated
            break
        rec = record(i, url, lastmod, page, country)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        if rec["posted"]:
            posted.append(rec["posted"])
        places[f"{rec['country']} / {rec['location']}"] += 1
        tests += rec["employer_says_test"]
        if rec["closes"] and rec["closes"] < today.isoformat():
            closed += 1
            continue
        if not rec["closes"] and cut:
            if not rec["posted"]:
                undated += 1
                continue
            if rec["posted"] < cut:
                old += 1
                continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{_scope(n_read, n_declared, failed, country)}; {len(rows)} listed, {len(todo)} asked"
         + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read; "
         f"{closed} past their validThrough"
         + (f", {old} with no validThrough and posted more than {max_age} days ago (`--max-age`), "
            f"{undated} with neither date" if cut else "") + ".")
    if posted:
        note(f"datePosted of the {len(posted)} dated advert(s) read: {min(posted)} to {max(posted)}; "
             f"employer named «TEST…»: {tests} (counted, flagged, not dropped).")
        note("addressCountry / addressLocality of the adverts read: "
             + ", ".join(f"{k}: {n}" for k, n in places.most_common(25))
             + (f" and {len(places) - 25} other place(s)" if len(places) > 25 else "") + ".")
    if todo and not emitted and bad + gone == len(todo):
        sys.exit(EXIT_BROKEN)
    if bad or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Talent.com, one country host: its view sitemaps, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the view sitemaps — address and lastmod")
    d.add_argument("--country", default="fr", choices=sorted(INSTANCES))
    d.add_argument("--since")
    d.add_argument("--files", type=int, help="read only the first N of the view files")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting (~370 KB a page), filtered by --since / --limit / --max-age")
    s.add_argument("--country", default="fr", choices=sorted(INSTANCES))
    s.add_argument("--max-age", type=int, help="an advert with no validThrough is emitted only up to this age in days "
                   "(60 on sn and ao, no limit on fr unless given)")
    s.add_argument("--since")
    s.add_argument("--files", type=int, help="read only the first N of the view files")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
