#!/usr/bin/env python3
"""ShaqoHel (`shaqohel.com`, Somalia): a Somali board — UN agencies, NGOs, banks — read through the JSON feed the site
declares for AI agents, against the count its own list states. Issue #2770.

  shaqohel.py list [--limit N]

THE RULES (`robots.txt`, 200, 1 175 B, 2026-12-23): `*` and every named AI agent may read `/jobs` and `/api/feeds/*`,
and `/api/*` is refused otherwise (`Allow: /api/feeds/*` is the longer rule). No crawl delay; 2 s is ours.

THE TERMS (`/terms`, «Last Updated: October 2026», read 2026-12-23 before any list): nothing on robots, scraping,
automated access or AI. `no-clause`.

THE FEED IS THE SITE'S OWN: `/llms.txt` (named in `robots.txt`) lists «Real-Time Syndication Feeds for AI Search Bots»,
the first being `https://shaqohel.com/api/feeds/jobs.json` (JSON Feed 1.1). Its items carry the job page, title,
publication and expiry dates, and `_geo_metadata` (organisation, place, kind, status). The list page `/jobs` states
«Showing 1 – 15 of N jobs»; its pager is buttons, not links, so it is read for N only. The run compares the feed with N.

BY DATE: an item past its expiry is counted and not emitted; an item whose status is not OPEN is counted and not
emitted. TENDERS (`employment_type` TENDER) are counted apart and not emitted.

THE RECORD: the job page's slug (the ledger key), the job page, title, organisation, place, kind, category, published,
expires, the external application address the feed gives. The description is not kept.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "shaqohel.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
FEED = f"{BASE}/api/feeds/jobs.json"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STATED_RE = re.compile(r"Showing\s+\d+\s*[–-]\s*\d+\s+of\s+(\d[\d,]*)\s+jobs")
JOB_RE = re.compile(r"^https://shaqohel\.com/jobs/([a-z0-9][a-z0-9-]*)$")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[shaqohel] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url not in (LIST, FEED):
        die(f"{url}: only {LIST} and {FEED} are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    accept = "application/json" if url == FEED else "text/html,*/*;q=0.8"
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": accept})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(v):
    return re.sub(r"\s+", " ", htmlmod.unescape(str(v))).strip() if v is not None else ""


def stated(page):
    m = STATED_RE.search(text(re.sub(r"<[^>]+>", " ", page or "")))
    return int(m.group(1).replace(",", "")) if m else None


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(v or ""))
    return m.group(1) if m else None


def cmd_list(a):
    on = today().isoformat()
    code, page = request(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL)
    n = stated(page)
    if n is None:
        die(f"{LIST}: HTTP 200 but no «Showing … of N jobs» — the page changed shape; INDETERMINATE.", EXIT_PARTIAL)
    code, body = request(FEED)
    if code != 200:
        die(f"{FEED}: HTTP {code}", EXIT_PARTIAL)
    try:
        items = json.loads(body).get("items")
    except (ValueError, AttributeError):
        items = None
    if not isinstance(items, list):
        die(f"{FEED}: HTTP 200 but no `items` list — INDETERMINATE.", EXIT_PARTIAL)
    seen, emitted, expired, closed, tenders, bad = set(), 0, 0, 0, 0, 0
    for it in items:
        m = JOB_RE.match(str(it.get("url") or "")) if isinstance(it, dict) else None
        title = text(it.get("title")) if m else ""
        if not m or not title:
            bad += 1
            continue
        slug = m.group(1)
        if slug in seen:
            continue
        seen.add(slug)
        geo = it.get("_geo_metadata") if isinstance(it.get("_geo_metadata"), dict) else {}
        kind = text(geo.get("employment_type")) or None
        expires = day(it.get("date_expires") or geo.get("deadline"))
        if kind == "TENDER":
            tenders += 1
            continue
        if text(geo.get("status")) not in ("", "OPEN"):
            closed += 1
            continue
        if expires and expires < on:
            expired += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps({"source": "shaqohel", "country": "SO", "ledger_id": f"shaqohel:{slug}", "id": slug,
                          "url": it["url"], "title": title, "company": text(geo.get("organization")) or None,
                          "location": text(geo.get("location")) or None, "employment_type": kind,
                          "category": text(geo.get("category")) or None, "posted": day(it.get("date_published")),
                          "expires": expires, "apply_url": text(it.get("external_url")) or None}, ensure_ascii=False))
        emitted += 1
    word = "equal" if len(seen) == n else "NOT equal"
    note(f"{len(seen)} distinct item(s) in the site's feed, its list states {n} — {word}. {emitted} emitted, {tenders} "
         f"tender(s) set apart, {expired} past their expiry, {closed} not OPEN, {bad} unreadable")
    if bad or len(seen) != n:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ShaqoHel — the site's own JSON feed, against its list's count. Issue #2770.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job in the feed; tenders and expired ones counted apart")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
