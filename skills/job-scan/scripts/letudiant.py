#!/usr/bin/env python3
"""L'Étudiant — Jobs & Stages (`jobs-stages.letudiant.fr`, France): internships, work-study and student jobs.

  letudiant.py discover [--since YYYY-MM-DD]
  letudiant.py search   [--since YYYY-MM-DD] [--limit N]

THE ADVERTS LIVE ON THEIR OWN HOST, AND IT DECLARES THEM

`www.letudiant.fr` links `jobs-stages.letudiant.fr/offres?contracts=<id>` — a
QUERY form that host's rules REFUSE (`Disallow: /offres?`); the list pages
(`/offres/contrat-stage` …) are server-rendered but carry no JobPosting and
state no total (2026-10-11). **The enumerator is the host's own sitemap**:
`/sitemap.xml` names `sitemaps/jobs-1.xml` and `jobs-2.xml` — **84 093 distinct
adverts on 2026-12-08**, `/entreprises/<company>/offres/<slug>`, each with its
own `lastmod` (15 739 distinct values).

THE ADVERT

Server-rendered with a JSON-LD JobPosting: title, employer, place, region,
`datePosted`, `validThrough`, `employmentType`, education and experience
requirements. ~340 KB a page: `search` is meant with `--since` and `--limit`.
The description is never copied; its length is given.

`Crawl-delay: 2` is WRITTEN on this host (the parent writes none) and binds us;
`Pace` reads it from the rules.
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobs-stages.letudiant.fr"
INDEX = f"https://{HOST}/sitemap.xml"
CHILD = re.compile(r"<loc>\s*(https://jobs-stages\.letudiant\.fr/sitemaps/jobs-\d+\.xml)\s*</loc>")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
AD_PATH = re.compile(r"^/entreprises/([^/]+)/offres/([^/?#]+)$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1120: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "letudiant-fr", "host": "jobs-stages.letudiant.fr", "by": "terms", "clause": "§ 6",
           "says": "Toute utilisation de logiciels ou de système automatisé permettant d’extraire et de copier les contenus "
                   "et données du Site (code informatique, base de données etc.) est interdite. Sont à ce titre interdits "
                   "tout « harvesting », « web scraping » ou « screen scraping » du Site et de ses données.",
           "means": "any use of software or of an automated system to extract and copy the content and data of the site is "
                   "forbidden, harvesting, web scraping and screen scraping included",
           "note": "the publisher also opposes text and data mining",
           "at": "https://www.letudiant.fr/corporate/article/conditions-generales-dutilisation-du-site-jobs-stages-letudiant-fr.html", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[letudiant] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)   # the host writes `Crawl-delay: 2`; Pace takes the larger


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=180) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def key_of(loc):
    parts = urllib.parse.urlsplit(html_mod.unescape(loc))
    m = AD_PATH.match(parts.path)
    return f"{m.group(1)}/{m.group(2)}" if parts.netloc == HOST and m else None


def entries(xml):
    out = []
    for loc, lastmod in URL_RE.findall(xml or ""):
        k = key_of(loc)
        if k:
            out.append((k, f"https://{HOST}/entreprises/{k.split('/')[0]}/offres/{k.split('/')[1]}", lastmod or None))
    return out


def read_sitemaps():
    code, idx = fetch(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}.")
    kids = CHILD.findall(idx)
    if not kids:
        die(f"{INDEX}: no `sitemaps/jobs-N.xml` child — the index changed; a misreading, not an empty board.", EXIT_PARTIAL)
    rows, seen, failed = [], set(), []
    for k in kids:
        c, xml = fetch(k)
        got = entries(xml) if c == 200 else []
        if c != 200 or not got:
            failed.append(f"{k.rsplit('/', 1)[-1]}: HTTP {c}" + ("" if c != 200 else ", no advert address"))
            continue
        for r in got:
            if r[0] not in seen:
                seen.add(r[0])
                rows.append(r)
    return rows, len(kids), failed


def since_ok(lastmod, since):
    return not since or (lastmod or "")[:10] >= since


def record(k, url, lastmod, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    edu = one(jp.get("educationRequirements"))
    exp = one(jp.get("experienceRequirements"))
    return {
        "source": "letudiant", "country": "FR",
        "ledger_id": f"letudiant:{k}", "id": k, "url": url, "lastmod": lastmod,
        "title": html_mod.unescape(jp.get("title") or "").strip() or None,
        "employer": one(jp.get("hiringOrganization")).get("name") or None,
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType") or None,
        "education": edu.get("credentialCategory") or None,
        "experience_months": exp.get("monthsOfExperience") if isinstance(exp.get("monthsOfExperience"), (int, float)) else None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def cmd_discover(a):
    rows, n, failed = read_sitemaps()
    kept = [r for r in rows if since_ok(r[2], a.since)]
    for k, url, lastmod in kept:
        print(json.dumps({"source": "letudiant", "country": "FR", "ledger_id": f"letudiant:{k}",
                          "id": k, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"{n - len(failed)} of the {n} jobs sitemap(s) read" + (f"; FAILED {failed}" if failed else "")
         + f"; {len(rows)} distinct advert address(es), {len(kept)} kept" + (f" since {a.since}" if a.since else "") + ".")
    if not rows:
        sys.exit(EXIT_BROKEN)
    if failed:
        sys.exit(EXIT_PARTIAL)


def cmd_search(a):
    rows, n, failed = read_sitemaps()
    todo = [r for r in rows if since_ok(r[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad = 0, 0, 0
    for k, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(k, url, lastmod, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{n - len(failed)} of the {n} jobs sitemap(s) read; {len(rows)} listed, {len(todo)} asked"
         + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="L'Étudiant Jobs & Stages: the jobs sitemaps, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the jobs sitemaps — address and lastmod")
    d.add_argument("--since")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting (~340 KB a page), by --since / --limit")
    s.add_argument("--since")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
