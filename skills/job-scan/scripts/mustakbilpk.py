#!/usr/bin/env python3
"""Mustakbil (`www.mustakbil.com`, Pakistan) — the Pakistani items of the RSS feed the site publishes
and links from its own list page: a declared sample, the newest first.

  mustakbilpk.py list [--limit N]

THE RULES: `www.mustakbil.com/robots.txt` (2 338 B on 2026-12-08) — `*`: `Allow: /`, only
`/clearCache`, the ad-slot images, the review form and `/people/` withheld; no `Crawl-delay`.
`rss.mustakbil.com/robots.txt` redirects to it, so the feed's host is `certain: False`.

THE FEED: `https://rss.mustakbil.com/jobs-rss`, written by `/jobs/pakistan` — RSS 2.0, 500 items,
the newest across every Mustakbil country (322 `country: Pakistan` on 2026-12-08). Each item:
title, link (`/jobs/job/<id>`), `pubdate`, category, company, city, country, reference number,
and a summary (`description`, `content:encoded`) that is NEVER emitted.

THE COUNT: `/jobs/pakistan` states «N open jobs in Pakistan» (`totalCount` in its transfer state).
The list's next page is fetched by a call built at runtime and metered for guests — never
composed. The stated count is printed beside the sample, never as its denominator.

Measured for #1847, 2026-12-08.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import email.utils
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.mustakbil.com"
FEED = "https://rss.mustakbil.com/jobs-rss"
LIST = "https://www.mustakbil.com/jobs/pakistan"
COUNTRY = "Pakistan"
JOB = re.compile(r"^https://www\.mustakbil\.com/jobs/job/(\d+)$")
STATED = re.compile(r'"totalCount":\s*(\d+)')
RETRY_WAIT = 10
sleep = time.sleep
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# PK: ten national digits (fixed «0XX XXXXXXX», mobile «03XX XXXXXXX») — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


REFUSED = {"board": "mustakbil-pk", "host": "www.mustakbil.com", "by": "terms", "clause": "the list of what users must not do",
           "says": "Scrape, crawl, harvest, mirror, frame, or otherwise extract content or data from the Services using any "
                   "automated means, or attempt to bypass any access controls, rate limits, or technical protection "
                   "measures.",
           "at": "https://www.mustakbil.com/about/terms", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mustakbilpk] {msg}", file=sys.stderr)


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


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def when(s):
    """ISO date of an item's `pubdate`. The feed escapes its «+» twice («&#x2B;0000»): the parser then
    drops the offset, and the DATE it reads is the one written — only the date is emitted."""
    try:
        return email.utils.parsedate_to_datetime((s or "").strip()).date().isoformat()
    except (TypeError, ValueError, IndexError):
        return None


def field(item, tag):
    return re.sub(r"\s+", " ", html.unescape(item.findtext(tag) or "")).strip() or None


def items(body):
    """The feed's items, or None when the body is not an RSS feed."""
    try:
        root = ET.fromstring(body.encode("utf-8") if isinstance(body, str) else body)
    except ET.ParseError:
        return None
    return root.findall("./channel/item")  # an HTML page parses with no item: empty, so broken


def record(item):
    m = JOB.match((item.findtext("link") or "").strip())
    if not m:
        return None
    title, t1 = scrub(field(item, "title"))
    employer, t2 = scrub(field(item, "company"))
    r = {"source": "mustakbil", "country": "PK", "ledger_id": f"mustakbil:{m.group(1)}", "id": m.group(1),
         "url": m.group(0), "title": title, "employer": employer, "place": field(item, "city"),
         "category": field(item, "category"), "posted": when(item.findtext("pubdate") or item.findtext("pubDate"))}
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = get(FEED)
    got = items(body) if code == 200 else None
    if code == 200 and not got:
        sleep(RETRY_WAIT)
        code, body = get(FEED)
        got = items(body) if code == 200 else None
    if code != 200 or not got:
        die(f"{FEED}: HTTP {code}, {len(got) if got else 0} item(s) — the feed changed shape, emptied or refused.")
    ours = [i for i in got if field(i, "country") == COUNTRY]
    rows, unlinked = {}, 0
    for i in ours:
        r = record(i)
        if r:
            rows.setdefault(r["id"], r)
        else:
            unlinked += 1
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    dates = sorted(r["posted"] for r in out if r["posted"])
    code2, page = get(LIST)
    m = STATED.search(page or "") if code2 == 200 else None
    stated = f"the list page states {m.group(1)} open in Pakistan" if m else f"the list page gave no count (HTTP {code2})"
    note(f"the feed: {len(got)} item(s), {len(ours)} in {COUNTRY}: **{len(out)} distinct job(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f", posted {dates[0]} to {dates[-1]}" if dates else "")
         + f" — a SAMPLE, the feed's window; {stated}, never the denominator of what the feed does not carry.")
    if unlinked:
        note(f"**{unlinked} {COUNTRY} item(s) carry no `/jobs/job/<id>` link** — not emitted.")
    if not m:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Mustakbil (Pakistan) — the Pakistani items of the RSS feed the site publishes; no summary, no ad page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the Pakistani items of the feed")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
