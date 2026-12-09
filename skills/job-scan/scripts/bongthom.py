#!/usr/bin/env python3
"""BongThom (`www.bongthom.com`, Cambodia) — the jobs the site publishes in its own feed. Issue #1888.

  bongthom.py jobs [--limit N]

THE PAGES ARE A CLIENT SHELL; THE FEED IS NOT

`/` and `/job_list.html` are the same 6 035-byte shell (2026-12-09): no job link in them, and
the client bundle (`app.bundle.js`, 1.49 MB) names no data API for the list — only page paths.
**The shell itself links `/rss.xml`**, the site's own «Job Listings» feed: 257 items on
2026-12-09 13:28:02Z, each a title, a link `/job_detail/<slug>_<id>.html` and a `pubDate`. The
rules (88 B) refuse only `/switch_language/`, `/job_embed/` and `/*?print=true`; no
`Crawl-delay`, so 2 s are ours. Nothing here is a library's internal call: plain GETs of a
published feed and of server-rendered pages.

THE FEED STATES NO TOTAL

It is whatever the site puts in it. The run prints the number of items read, and nothing is
claimed about the site's whole inventory.

EACH ADVERT

The advert page is server-rendered: «Closing Date» as `<time datetime="YYYY-MM-DD">`, Location,
Career Category, Schedule, Salary, and the employer («with <name>», linking `/company_detail/…`).
**An advert whose closing date has passed is not emitted.** Calls for tenders are published in
the same feed («ការប្រកាសអញ្ជើញចូលរួមធ្វើការដេញថ្លៃ»); they are emitted with their category, as
the site files them, and are not filtered out by guess.

NEVER EMITTED

The «Contact Details» block (office address, e-mail, telephone) and the «Announcement
Description», which carries them too; the feed item's own `<description>`.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.bongthom.com"
FEED = f"https://{HOST}/rss.xml"
ITEM = re.compile(r"(?s)<item>(.*?)</item>")
TAG = lambda name: re.compile(rf"(?s)<{name}>(.*?)</{name}>")
LINK = re.compile(r"^https://www\.bongthom\.com/job_detail/[A-Za-z0-9_%-]*?_?(\d+)\.html$")
CLOSING = re.compile(r'Closing Date:\s*</strong>\s*<time datetime="(\d{4}-\d{2}-\d{2})"')
FIELD = lambda label: re.compile(rf"(?s)</span>{label}:\s*</strong>\s*<span class=\"value\"[^>]*>(.*?)</span>")
EMPLOYER = re.compile(r'(?s)<a href="https://www\.bongthom\.com/company_detail/[^"]+" class="clearfix sub-title">\s*with\s+(.*?)</a>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "posted", "closes", "employer", "location",
        "category", "schedule", "salary_text")
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working — measured LIVE on 2026-12-09 (see the card).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bongthom] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    s = re.sub(r"(?s)^<!\[CDATA\[(.*)\]\]>$", r"\1", (s or "").strip())
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def items(feed):
    out = []
    for body in ITEM.findall(feed):
        t, l, d = TAG("title").search(body), TAG("link").search(body), TAG("pubDate").search(body)
        link = text(l.group(1)) if l else ""
        m = LINK.match(link)
        if not t or not m or not text(t.group(1)):
            out.append(None)
            continue
        posted = None
        if d:
            try:
                posted = datetime.datetime.strptime(text(d.group(1)), "%a, %d %b %Y %H:%M:%S %z").date().isoformat()
            except ValueError:
                posted = None
        out.append({"source": "bongthom", "country": "KH", "ledger_id": f"bongthom:{m.group(1)}", "id": m.group(1),
                    "url": link, "title": text(t.group(1)), "posted": posted})
    return out


def advert(page):
    def one(rx):
        m = rx.search(page)
        return (text(m.group(1)) or None) if m else None
    c = CLOSING.search(page)
    return {"closes": c.group(1) if c else None, "employer": one(EMPLOYER), "location": one(FIELD("Location")),
            "category": one(FIELD("Career Category")), "schedule": one(FIELD("Schedule")),
            "salary_text": one(FIELD("Salary"))}


def cmd_jobs(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today().isoformat()
    code, feed = get(FEED)
    if code != 200:
        die(f"{FEED}: HTTP {code}", EXIT_PARTIAL)
    got = items(feed)
    if not got:
        die(f"{FEED}: no <item> — the feed changed; a misreading, not an empty board.", EXIT_PARTIAL)
    seen, bad = {}, 0
    for rec in got:
        if rec is None:
            bad += 1
        elif rec["id"] not in seen:
            seen[rec["id"]] = rec
    emitted = closed = undated = unread = 0
    for rec in list(seen.values())[: a.limit or None]:
        code, page = get(rec["url"])
        if code != 200:
            unread += 1
            note(f"{rec['url']}: HTTP {code} — not emitted, named here")
            continue
        rec.update(advert(page))
        if rec["closes"] and rec["closes"] < today:
            closed += 1
            continue
        if not rec["closes"]:
            undated += 1
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    note(f"the feed carries {len(got)} item(s), {len(seen)} distinct, {bad} unreadable; {emitted} emitted, {closed} already "
         f"closed and not emitted, {undated} with no closing date written, {unread} advert page(s) unread. The feed states "
         "no total: this is what the site published in it. Never emitted: the contact block and the description.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="BongThom's jobs (Cambodia), from the site's own RSS feed and advert pages.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every item of the site's feed, each advert read for its closing date")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
