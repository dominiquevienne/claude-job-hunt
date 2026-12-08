#!/usr/bin/env python3
"""MyJob.mu (`myjob.mu`, Mauritius) — the Saongroup generalist: its sitemap, then each advert's JobPosting.

  myjobmu.py discover [--since YYYY-MM-DD]
  myjobmu.py search   [--since YYYY-MM-DD] [--limit N]

NOT THE PLATFORM OF `jobs_lu.py`

The Luxembourg sibling is a server-rendered `Jobs.aspx?Page=N`. Here `/Jobs.aspx`
answers the new front (title «Jobs in Mauritius», canonical
`https://myjob.mu/jobs`): «**1,136** jobs found» and eight offers in the served
HTML, no page link — the rest is loaded by the browser (2026-12-08).

THE ENUMERATOR

`https://myjob.mu/sitemap.xml` (350 876 B, not declared — the rules are only
Cloudflare's content-signal preamble, no directive): 1 885 `<loc>`, of which
**1 000 `/job/<id>`** — each with its own `<lastmod>` (24 days, November and
December). **1 000 against the 1 136 the list states**: a round figure that
looks like a cap, not a measurement; `discover` reads the list's count and
prints both, every run.

THE ADVERT

`/job/<id>` with a JSON-LD JobPosting: title, employer, place, `datePosted`,
`validThrough`, `employmentType`, salary where stated; «Not Disclosed» as employer
becomes `employer: null, employer_disclosed: false`. The description is
counted, never copied. No `Crawl-delay`; 2 s are ours.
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

HOST = "myjob.mu"
SITEMAP = f"https://{HOST}/sitemap.xml"
LIST = f"https://{HOST}/jobs"
STATED = re.compile(r"([\d,]+)\s*jobs found")
AD_PATH = re.compile(r"^/job/(\d+)(?:/[a-z0-9-]+)?$")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #697: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[myjobmu] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "en-GB,en;q=0.9,fr;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def entries(xml):
    """[(slug, url, lastmod)] of the offers sitemap, advert addresses only."""
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        loc = html_mod.unescape(loc)
        parts = urllib.parse.urlsplit(loc)
        m = AD_PATH.match(parts.path)
        if parts.netloc == HOST and m:
            out.append((m.group(1), loc, lastmod or None))
    return out


def read_sitemap():
    code, xml = fetch(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}.")
    got = entries(xml)
    locs = xml.count("<loc>")
    if not got:
        die(f"{SITEMAP}: {locs} <loc>, no advert address — the sitemap changed; a misreading, not an empty board.", EXIT_PARTIAL)
    return got, locs


def since_ok(lastmod, since):
    return not since or (lastmod or "")[:10] >= since


def record(slug, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    # `jobLocation` is a LIST here, and its first Place names only the region (2026-12-08):
    # the first Place that names a town is the one read.
    places = jp.get("jobLocation") if isinstance(jp.get("jobLocation"), list) else [jp.get("jobLocation")]
    addrs = [p.get("address") for p in places if isinstance(p, dict) and isinstance(p.get("address"), dict)]
    addr = next((x for x in addrs if (x.get("addressLocality") or "").strip()), addrs[0] if addrs else {})
    employer = (one(jp.get("hiringOrganization")).get("name") or "").strip() or None
    sal = one(jp.get("baseSalary"))
    val = one(sal.get("value"))
    lo, hi = val.get("minValue"), val.get("maxValue")
    has_salary = isinstance(lo, (int, float)) or isinstance(hi, (int, float))
    return {
        "source": "myjobmu", "country": "MU",
        "ledger_id": f"myjobmu:{slug}", "id": slug, "url": url, "lastmod": lastmod,
        "title": (jp.get("title") or "").strip() or None,
        # «Not Disclosed» is the board's word for a hidden employer (as on its Luxembourg sibling)
        "employer": None if employer == "Not Disclosed" else employer,
        "employer_disclosed": employer not in (None, "Not Disclosed"),
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType"),
        "salary_min": lo if isinstance(lo, (int, float)) else None,
        "salary_max": hi if isinstance(hi, (int, float)) else None,
        "salary_currency": sal.get("currency") if has_salary else None,
        "salary_period": val.get("unitText") if has_salary else None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def stated():
    """The count the list prints («1,136 jobs found»), or None."""
    code, page = fetch(LIST)
    m = STATED.search(page) if code == 200 else None
    return int(m.group(1).replace(",", "")) if m else None


def cmd_discover(a):
    got, locs = read_sitemap()
    total = stated()
    kept = [g for g in got if since_ok(g[2], a.since)]
    for slug, url, lastmod in kept:
        print(json.dumps({"source": "myjobmu", "country": "MU", "ledger_id": f"myjobmu:{slug}",
                          "id": slug, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"the sitemap lists {len(got)} advert address(es) of {locs} <loc>; {len(kept)} kept"
         + (f" since {a.since}" if a.since else "")
         + (f"; **the list states {total}**" + (f" — {total - len(got)} not in the sitemap" if total > len(got) else "")
            if total is not None else "; the list's count was not read") + ".")
    if total is not None and total > len(got):
        sys.exit(EXIT_PARTIAL)


def cmd_search(a):
    got, locs = read_sitemap()
    todo = [g for g in got if since_ok(g[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad = 0, 0, 0
    for slug, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(slug, url, lastmod, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"the sitemap lists {len(got)}; {len(todo)} asked" + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Mauritian jobs from MyJob.mu: the sitemap, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the offers sitemap — address and lastmod, one request")
    d.add_argument("--since")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting, filtered by --since on the lastmod or --limit (an advert is ~135 KB)")
    s.add_argument("--since")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
