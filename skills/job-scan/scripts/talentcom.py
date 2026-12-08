#!/usr/bin/env python3
"""Talent.com France (`fr.talent.com`) — the aggregator's French adverts, from the sitemaps it declares.

  talentcom.py discover [--since YYYY-MM-DD] [--files N]
  talentcom.py search   [--since YYYY-MM-DD] [--files N] [--limit N]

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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "fr.talent.com"
INDEX = f"https://{HOST}/sitemaps/view-fr/sitemap.xml"
CHILD = re.compile(r"(?s)<sitemap>\s*<loc>\s*([^<\s]+)\s*</loc>")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
AD_ID = re.compile(r"^(\d{6,})$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1105: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[talentcom] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def ad_id(loc):
    parts = urllib.parse.urlsplit(html_mod.unescape(loc))
    if parts.netloc != HOST or parts.path != "/view":
        return None
    v = urllib.parse.parse_qs(parts.query).get("id", [""])[0]
    return v if AD_ID.match(v) else None


def entries(xml):
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        i = ad_id(loc)
        if i:
            out.append((i, f"https://{HOST}/view?id={i}", lastmod or None))
    return out


def read_sitemaps(files=None):
    """[(id, url, lastmod)] over the view-fr children; (rows, children read, children declared, failures)."""
    code, idx = fetch(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}.")
    kids = [html_mod.unescape(k) for k in CHILD.findall(idx)]
    if not kids:
        die(f"{INDEX}: no <sitemap> child — the index changed; a misreading, not an empty board.", EXIT_PARTIAL)
    todo = kids[:files] if files else kids
    rows, seen, failed = [], set(), []
    for k in todo:
        c, xml = fetch(k)
        got = entries(xml) if c == 200 else []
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


def record(i, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    return {
        "source": "talentcom", "country": "FR",
        "ledger_id": f"talentcom:{i}", "id": i, "url": url, "lastmod": lastmod,
        "title": html_mod.unescape(jp.get("title") or "").strip() or None,
        "employer": one(jp.get("hiringOrganization")).get("name") or None,
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType") or None,
        "occupation_code": jp.get("occupationalCategory") or None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def _scope(n_read, n_declared, failed):
    return (f"{n_read} of the {n_declared} view-fr file(s) read"
            + (f"; {len(failed)} FAILED ({', '.join(failed[:3])})" if failed else ""))


def cmd_discover(a):
    rows, n_read, n_declared, failed = read_sitemaps(a.files)
    kept = [r for r in rows if since_ok(r[2], a.since)]
    for i, url, lastmod in kept:
        print(json.dumps({"source": "talentcom", "country": "FR", "ledger_id": f"talentcom:{i}",
                          "id": i, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"{_scope(n_read, n_declared, failed)}; {len(rows)} distinct advert address(es), {len(kept)} kept"
         + (f" since {a.since}" if a.since else "") + ".")
    if not rows:
        sys.exit(EXIT_BROKEN)
    if failed:
        sys.exit(EXIT_PARTIAL)


def cmd_search(a):
    rows, n_read, n_declared, failed = read_sitemaps(a.files)
    todo = [r for r in rows if since_ok(r[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad = 0, 0, 0
    for i, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(i, url, lastmod, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{_scope(n_read, n_declared, failed)}; {len(rows)} listed, {len(todo)} asked"
         + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Talent.com France: the view-fr sitemaps, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the view-fr sitemaps — address and lastmod")
    d.add_argument("--since")
    d.add_argument("--files", type=int, help="read only the first N of the view-fr files")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting (~370 KB a page), filtered by --since / --limit")
    s.add_argument("--since")
    s.add_argument("--files", type=int, help="read only the first N of the view-fr files")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
