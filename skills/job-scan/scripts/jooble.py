#!/usr/bin/env python3
"""Jooble France (`fr.jooble.org`) — the aggregator's advert sitemaps, then each advert's JobPosting. A SAMPLE, not a sweep.

  jooble.py discover [--files N]
  jooble.py search   [--files N] [--limit N]

THE ENUMERATOR, AND WHY IT IS BOUNDED

`/sitemap.xml` (90 639 B, 2026-12-08) lists **718** files: `jdp` 517, `rjdp`
125 — both are ADVERTS, `/jdp/<id>` and `/rjdp/<id>`, each with a JobPosting —
and `kwserp` 76 (keyword facets). About 640 000 advert addresses in 642 files,
~70 MB to enumerate, then **~440 KB an advert**. `--files N` reads the first N
advert files of the index (2 by default); `search --limit` reads that many
adverts (20 by default).

**The `<lastmod>` is not an advert's.** In every file read, the 1 000
`<lastmod>` share ONE value — the file's regeneration time — and so do the 718
of the index (2026-12-08). There is no freshness signal before the advert, so
there is no `--since`: the date is the advert's own `datePosted`.

WHAT IS NOT READ

The facets (`kwserp`) link their offers to `/away/…` and `/desc/…`, and the
rules refuse both to everyone (`Disallow: /away/`, `/desc/`): a keyword search
would go only where the host has closed. The adapter reads the index, the
advert files and the advert pages; nothing else.

The description is never copied: `description_chars` counts it. No
`Crawl-delay` is written; 2 s are ours.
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

HOST = "fr.jooble.org"
INDEX = f"https://{HOST}/sitemap.xml"
ADVERT_FILE = re.compile(r"/sitemap_tree_r?jdp_fr_FR_\d+\.xml$")   # `kwserp` files are facets, not adverts
CHILD = re.compile(r"(?s)<sitemap>\s*<loc>\s*([^<\s]+)\s*</loc>")
URL_RE = re.compile(r"(?s)<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
AD_PATH = re.compile(r"^/(r?jdp)/(-?\d{6,})$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1104: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "jooble-fr", "host": "fr.jooble.org", "by": "terms", "clause": "§ 4 m)",
           "says": "Vous ne pouvez pas utiliser de robots d'indexation, bots, indexeurs, robots d'exploration, collecteurs "
                   "ou tout autre processus automatique pour accéder à, acquérir, copier ou surveiller toute partie du Site "
                   "ou tout contenu",
           "means": "you may not use crawlers, bots, indexers, spiders, harvesters or any other automatic process to access, "
                   "acquire, copy or monitor any part of the site or any content",
           "at": "https://fr.jooble.org/info/terms", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jooble] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def entries(xml):
    """[(id, url, kind)] — `kind` is `jdp` or `rjdp`; the file's `<lastmod>` is not carried (one value per file)."""
    out = []
    for loc, _lastmod in URL_RE.findall(xml or ""):
        parts = urllib.parse.urlsplit(html_mod.unescape(loc))
        m = AD_PATH.match(parts.path)
        if parts.netloc == HOST and m and not parts.query:
            out.append((m.group(2), f"https://{HOST}{parts.path}", m.group(1)))
    return out


def read_sitemaps(files=None):
    """[(id, url, lastmod)] over the jdp and rjdp files; (rows, children read, children declared, failures)."""
    code, idx = fetch(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}.")
    kids = [html_mod.unescape(k) for k in CHILD.findall(idx)]
    kids = [k for k in kids if ADVERT_FILE.search(urllib.parse.urlsplit(k).path)]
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


def record(i, url, kind, page):
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    addr = addr if isinstance(addr, dict) else {}
    return {
        "source": "jooble", "country": "FR",
        "ledger_id": f"jooble:{i}", "id": i, "url": url, "kind": kind,
        "title": html_mod.unescape(jp.get("title") or "").strip() or None,
        "employer": one(jp.get("hiringOrganization")).get("name") or None,
        "location": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "postcode": addr.get("postalCode") or None,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "contract": jp.get("employmentType") or None,
        "description_chars": len(re.sub(r"<[^>]+>", " ", jp.get("description") or "").strip()),
    }


def _scope(n_read, n_declared, failed):
    return (f"{n_read} of the {n_declared} advert file(s) read"
            + (f"; {len(failed)} FAILED ({', '.join(failed[:3])})" if failed else ""))


def cmd_discover(a):
    rows, n_read, n_declared, failed = read_sitemaps(a.files)
    for i, url, kind in rows:
        print(json.dumps({"source": "jooble", "country": "FR", "ledger_id": f"jooble:{i}",
                          "id": i, "url": url, "kind": kind}, ensure_ascii=False))
    note(f"{_scope(n_read, n_declared, failed)}; {len(rows)} distinct advert address(es). "
         f"**A sample of the board**: the other files are not read unless --files asks.")
    if not rows:
        sys.exit(EXIT_BROKEN)
    if failed:
        sys.exit(EXIT_PARTIAL)


def cmd_search(a):
    rows, n_read, n_declared, failed = read_sitemaps(a.files)
    todo = rows[:a.limit] if a.limit else rows
    emitted, gone, bad = 0, 0, 0
    for i, url, kind in todo:
        code, page = fetch(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            note(f"{url}: HTTP {code} — stopped here.")
            bad += len(todo) - emitted - gone - bad
            break
        rec = record(i, url, kind, page)
        if rec is None or not rec["title"]:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{_scope(n_read, n_declared, failed)}; {len(rows)} listed, {len(todo)} asked"
         + f"; {emitted} emitted, {gone} gone (404/410), {bad} without a readable JobPosting or not read.")
    if todo and not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Jooble France: a sample of the advert sitemaps, then each advert's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="advert addresses from the first N advert files (no lastmod: it is the file's)")
    d.add_argument("--files", type=int, default=2, help="advert files to read (642 exist, ~1 000 addresses each)")
    d.set_defaults(fn=cmd_discover)
    s = sub.add_parser("search", help="each advert's JobPosting (~440 KB a page), up to --limit")
    s.add_argument("--files", type=int, default=1, help="advert files to read (642 exist, ~1 000 addresses each)")
    s.add_argument("--limit", type=int, default=20)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
