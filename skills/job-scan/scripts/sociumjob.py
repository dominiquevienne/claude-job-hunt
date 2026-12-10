#!/usr/bin/env python3
"""SociumJob (`sociumjob.com`, Senegal and West Africa) — its sitemap, then each advert's JobPosting.

  sociumjob.py discover [--since YYYY-MM-DD]
  sociumjob.py search   [--since YYYY-MM-DD] [--limit N] [--with-expired] [--max-age 60]

THE ENUMERATOR

The front is a Nuxt application over Firebase: the home page shows five
adverts and the list is loaded by the browser. **`https://sociumjob.com/sitemap.xml`**
(187 134 B, 2026-12-08) lists 890 `<loc>`, of which **124 `/jobs/<slug>-<id>`**
— a 13-digit id — each with its own `<lastmod>`, from 2022 to December 2026.
The five adverts of the home page are all among them. **No total is stated
anywhere**, so the run counts what the sitemap names, not what the board holds.

THE SITEMAP KEEPS EXPIRED ADVERTS

Its oldest entries date from 2022. `search` reads each advert's JSON-LD
JobPosting and **skips those whose `validThrough` is past**, counting them;
`--with-expired` emits them too, flagged. **An advert with NO `validThrough`
cannot be told apart**: the 2023 «Administrateurs Systèmes» still shows
«Postuler» and no closing date (2026-12-08). So such an advert is emitted, with
`closes: null` and counted, only while its `datePosted` is at most `--max-age`
days old (60; #2167); an older one is counted and set aside. An advert whose
`validThrough` is still ahead is kept whatever its age. `--since` filters on
`lastmod` before any advert is fetched — each page weighs up to about 1.8 MB.

THE RECORD

Title, employer, town (`addressLocality`), `datePosted`, `validThrough`,
contract as written («CDD / Temporaire»). **`addressRegion` and
`addressCountry` are database ids** (`65df328d…`), not names: neither is
carried, and `country` is `None` — the board publishes Senegal, Côte d'Ivoire,
Congo… and the advert does not say which in a readable field. The
description is counted, never copied.

THE RULES are Cloudflare's managed file: `*` gets `Allow: /` with
`Content-Signal: search=yes,ai-train=no,use=reference`; `ClaudeBot`,
`Claude-Web` and `anthropic-ai` are refused, `Claude-User` is not named, so
`*` governs us (2026-09-07). `/admin` is refused. No `Crawl-delay`; 2 s are ours.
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
from _open import Open, add_max_age, today_utc
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "sociumjob.com"
SITEMAP = f"https://{HOST}/sitemap.xml"
AD_PATH = re.compile(r"^/jobs/.+-(\d{13})$")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #783: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "sociumjob", "host": "sociumjob.com", "by": "terms",
           "clause": "article 5 «Propriété intellectuelle et intégrité du Site»",
           "says": "Utiliser des logiciels ou procédés manuels pour copier nos pages web ou pour enregistrer ou "
                   "collecter les informations sur ces pages sans le consentement exprès préalable et écrit de la "
                   "Société",
           "means": "using software or manual processes to copy the site's web pages, or to record or collect the "
                    "information on them, without the company's prior written consent",
           "note": "it names software that copies pages or collects what is on them, not robots by that word; "
                   "another line of the same article limits repeated and systematic extraction only beyond normal private use",
           "at": "https://sociumjob.com/pages/cgu", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sociumjob] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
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
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    employer = (one(jp.get("hiringOrganization")).get("name") or "").strip() or None
    return {
        "source": "sociumjob", "country": None,
        "ledger_id": f"sociumjob:{slug}", "id": slug, "url": url, "lastmod": lastmod,
        "title": (jp.get("title") or "").strip() or None,
        "employer": employer,
        # addressRegion and addressCountry are database ids here, not names: never carried
        "location": (addr.get("addressLocality") or "").strip() or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType"),
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def cmd_discover(a):
    got, locs = read_sitemap()
    kept = [g for g in got if since_ok(g[2], a.since)]
    for slug, url, lastmod in kept:
        print(json.dumps({"source": "sociumjob", "country": None, "ledger_id": f"sociumjob:{slug}",
                          "id": slug, "url": url, "lastmod": lastmod}, ensure_ascii=False))
    note(f"the sitemap lists {len(got)} advert address(es) of {locs} <loc>; {len(kept)} kept"
         + (f" since {a.since}" if a.since else "")
         + ". **The board states no total, and the sitemap keeps expired adverts** — `search` tells them apart.")


def cmd_search(a, today=None):
    o = Open(today or today_utc(), max_age=a.max_age)
    got, locs = read_sitemap()
    todo = [g for g in got if since_ok(g[2], a.since)]
    if a.limit:
        todo = todo[:a.limit]
    emitted, gone, bad, undated = 0, 0, 0, 0
    for slug, url, lastmod in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad - o.old - (0 if a.with_expired else o.closed)
            break
        rec = record(slug, url, lastmod, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        if not o.keep(rec["closes"], rec["posted"]):
            if not (rec["closes"] and a.with_expired):
                continue
            rec["expired"] = True
        undated += not rec["closes"]
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(("**0 open today** among the adverts asked; " if not emitted and (o.closed or o.old) else "")
         + f"the sitemap lists {len(got)}; {len(todo)} asked" + (f" since {a.since}" if a.since else "")
         + f"; {emitted} emitted, {o.closed} past their validThrough" + ("" if a.with_expired else " (skipped)")
         + f", {undated} with no validThrough (state unknown, emitted), {o.old} without one and older than --max-age {a.max_age} days (set aside)"
         + f", {gone} gone (404/410), {bad} without a readable JobPosting or not read."
         + (f" 0 open today among the {o.closed + o.old} read." if not emitted and (o.closed or o.old) else ""))
    if todo and not emitted and not (o.closed or o.old):
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="West African jobs from SociumJob: the sitemap, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="the offers sitemap — address and lastmod, one request")
    d.add_argument("--since")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting, filtered by --since on the lastmod or --limit (an advert is ~1.8 MB)")
    s.add_argument("--since")
    s.add_argument("--limit", type=int)
    s.add_argument("--with-expired", action="store_true", help="emit adverts past their validThrough too, flagged")
    add_max_age(s)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
