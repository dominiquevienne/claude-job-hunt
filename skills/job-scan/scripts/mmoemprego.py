#!/usr/bin/env python3
"""MMO Emprego (`emprego.mmo.co.mz`, Mozambique): the jobs section of the Mozambican site MMO, a WordPress site
with a job-board plugin. The vacancy sitemap its `robots.txt` declares, and the `JobPosting` of each page it lists,
read over HTTP. Issue #2643.

  mmoemprego.py list [--limit N]

THE RULES: `robots.txt` (2026-12-21) has a `*` group refusing only `/wp-admin/`, `/app/`, `/livros/`, `*/feed*`
and `/*.pdf$`, and declares two sitemaps, one of them `job_listing-sitemap.xml`. No crawl delay is written; 2 s is
ours. The request goes out under Claude-User.

THE TERMS (`/termos/`, read 2026-12-21): «O Utilizador poderá descarregar ou copiar material estritamente para uso
pessoal», and every copy or reproduction beyond that needs authorisation. Nothing names robots, scraping or
automatic means: `personal-use`. So the record carries the fields of the `JobPosting` (title, employer, place,
country, dates) and **never the text of an ad**.

THE ROUTE: `robots.txt` is read and the vacancy sitemap is taken from what it DECLARES (never composed). Each
`<url>` block of that sitemap gives an address (its FIRST `<loc>`, so an `<image:loc>` is never counted) and a
`lastmod`; only `/vaga/<slug>/` addresses are vacancies, the others (`/vagas/`) are counted and set aside. Each
vacancy page is read for its `JobPosting`. A page that is not HTTP 200 or carries no readable `JobPosting` is a
failure: it is named in the note, and a run with any failure, or with no vacancy at all, exits 6.

On 2026-12-21 the sitemap listed 27 addresses, 26 of them vacancies, `lastmod` 2026-12-13 to 2026-12-20; one page
read carried `title`, `datePosted`, `validThrough`, `hiringOrganization`, `jobLocation.address` (`addressLocality`
Maputo, `addressCountry` MZ) and a `description` that is not kept.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import absent_reason, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, sitemaps_for, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "emprego.mmo.co.mz"
BASE = f"https://{HOST}"
ROBOTS = f"{BASE}/robots.txt"
SITEMAP_NAME = "job_listing-sitemap.xml"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
VAGA_RE = re.compile(r"^https://emprego\.mmo\.co\.mz/vaga/([a-z0-9-]+)/$")
URL_BLOCK_RE = re.compile(r"(?is)<url\b.*?</url>")
FIRST_LOC_RE = re.compile(r"(?is)<(?:[a-z0-9]+:)?loc>\s*(.*?)\s*</(?:[a-z0-9]+:)?loc>")
LASTMOD_RE = re.compile(r"(?is)<(?:[a-z0-9]+:)?lastmod>\s*(.*?)\s*</(?:[a-z0-9]+:)?lastmod>")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACE = []


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mmoemprego] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if parts.query or not (url == ROBOTS or parts.path == "/" + SITEMAP_NAME or VAGA_RE.match(url)):
        die(f"{url}: only the rules, the declared vacancy sitemap and vacancy pages are read — never sent",
            EXIT_REFUSED)
    gate(url)
    if not _PACE:
        _PACE.append(Pace(HOST, own=2.0))   # no crawl delay written; 2 s is ours
    _PACE[0].wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN),
                                                         "Accept": "text/html,application/xml;q=0.9,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def declared_sitemap(rules):
    """The vacancy sitemap the rules DECLARE, as written — or None."""
    for u in sitemaps_for(rules):
        if urllib.parse.urlsplit(u).netloc == HOST and u.rsplit("/", 1)[-1] == SITEMAP_NAME:
            return u
    return None


def entries(xml):
    """`[(address, lastmod)]`, one per `<url>` block, the address being its FIRST `<loc>`."""
    out = []
    for block in URL_BLOCK_RE.findall(xml):
        loc = FIRST_LOC_RE.search(block)
        if loc:
            lm = LASTMOD_RE.search(block)
            out.append((loc.group(1).strip(), lm.group(1).strip() if lm else None))
    return out


def _name(v):
    if isinstance(v, list):
        v = v[0] if v else None
    if isinstance(v, dict):
        v = v.get("name")
    return v.strip() if isinstance(v, str) and v.strip() else None


def record(url, lastmod, body):
    """One vacancy page → `(record, None)`, or `(None, why)` when its `JobPosting` cannot be read."""
    slug = VAGA_RE.match(url).group(1)
    found = postings(body)
    if not found:
        return None, f"no JobPosting ({absent_reason(body)})"
    d = found[0]
    title = _name(d.get("title"))
    if not title:
        return None, "a JobPosting without a title"
    loc = d.get("jobLocation")
    if isinstance(loc, list):
        loc = loc[0] if loc else None
    addr = loc.get("address") if isinstance(loc, dict) else None
    addr = addr if isinstance(addr, dict) else {}
    country = addr.get("addressCountry")
    country = _name(country)
    et = d.get("employmentType")
    return {
        "source": "mmoemprego", "ledger_id": f"mmoemprego:{slug}", "id": slug,
        "title": title, "employer": _name(d.get("hiringOrganization")),
        "place": _name(addr.get("addressLocality")), "region": _name(addr.get("addressRegion")),
        "country": country.upper() if country and re.fullmatch(r"[A-Za-z]{2}", country) else None,
        "posted": d.get("datePosted"), "valid_through": d.get("validThrough"),
        "employment_type": ", ".join(et) if isinstance(et, list) else et,
        "lastmod": lastmod, "url": url,
    }, None


def cmd_list(a):
    code, rules = request(ROBOTS)
    if code != 200:
        die(f"{ROBOTS}: HTTP {code} — the vacancy sitemap is taken from what the rules declare", EXIT_PARTIAL)
    sm = declared_sitemap(rules)
    if not sm:
        die(f"{ROBOTS}: no `Sitemap: {BASE}/{SITEMAP_NAME}` declared — nothing composed in its place", EXIT_PARTIAL)
    code, xml = request(sm)
    if code != 200:
        die(f"{sm}: HTTP {code}", EXIT_PARTIAL)
    got = entries(xml)
    vagas = [(u, lm) for u, lm in got if VAGA_RE.match(u)]
    others = [u for u, _ in got if not VAGA_RE.match(u)]
    if not vagas:
        die(f"{sm}: {len(got)} address(es) and no `/vaga/<slug>/` among them — the shape moved, or the list is "
            f"empty; this run cannot tell which", EXIT_PARTIAL)
    todo = vagas[:a.limit] if a.limit else vagas
    emitted, bad, countries = 0, [], collections.Counter()
    for u, lm in todo:
        code, body = request(u)
        if code != 200:
            bad.append(f"{u} (HTTP {code})")
            continue
        rec, why = record(u, lm, body)
        if rec is None:
            bad.append(f"{u} ({why})")
            continue
        countries[rec["country"]] += 1
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{len(got)} address(es) in the declared sitemap: {len(vagas)} vacancy page(s), {len(others)} other "
         f"set aside ({', '.join(others) or 'none'}); {len(todo)} read"
         + (f" under --limit {a.limit}" if a.limit else "") + f", {emitted} emitted, {len(bad)} unreadable.")
    note("countries the pages state: " + ", ".join(f"{k or 'null'} {n}" for k, n in countries.most_common()))
    if bad:
        note("unreadable: " + "; ".join(bad))
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="MMO Emprego (Mozambique): the declared vacancy sitemap and the "
                                            "JobPosting of each page; no ad text is kept.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy the declared sitemap lists, one record each")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
