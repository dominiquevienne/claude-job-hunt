#!/usr/bin/env python3
"""Job-Maldives.com (`www.job-maldives.com`) — the Maldives' long-standing job board, a Blogger blog with one post per vacancy, read through the JSON summary feed its own page asks, newest first, back to a declared horizon.

  jobmaldives.py list [--days N] [--limit N]

THE RULES: `www.job-maldives.com/robots.txt` answers 200 with 0 bytes — the host wrote no
rule. The feed's `next` links go to `www.blogger.com`, whose rules refuse only editing,
comment and e-mail paths; `/feeds/` is open.

THE FEED: the page links an Atom feed (`/feeds/posts/default`) that loops — 302 to
`jobmaldives.blogspot.com`, 301 back (2026-12-08). The page's own slider asks
`/feeds/posts/summary?alt=json-in-script&max-results=10&orderby=published&callback=…`:
that address is read as the page writes it, and every further page is the feed's own
`next` link — nothing is composed. The summary is empty: no description, no contact.

THE HORIZON: posts never expire — the feed states 80 073 of them on 2026-12-08, an archive
back to the blog's first year. The run stops at the first post published more than
`--days` days ago (30 by default) — the feed is ordered by publication, newest first. The
archive's figure is printed, never used as a denominator.

THE RECORD: id (the post's), address (never opened), `title` — the role(s) as the post's
title prints them, before «Job Vacancy at»; a post can name several roles and is not
split —, `employer` (after «Job Vacancy at», else the «<employer> Jobs» label, else after
«Career / Internship Opportunities at»),
`departments` (the other labels), `posted` (the publication date, Maldives time). Title
and employer are scrubbed of e-mail addresses and telephone numbers (#1812; seven digits
and more — a Maldivian number has seven).
Requests go through `_gated` (#1607), one second apart on each host.

Measured for #1827, 2026-12-08 19:58–20:06 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.job-maldives.com"
BASE = "https://www.job-maldives.com"
# the address the page's own slider asks (its `jmSliderFallbackCb`), as the page writes it
START = BASE + "/feeds/posts/summary?alt=json-in-script&max-results=10&orderby=published&callback=jmSliderFallbackCb"
NEXT_HOSTS = {"www.job-maldives.com", "www.blogger.com"}
VACANCY = re.compile(r"^(.*?)\s+Job Vacanc(?:y|ies)\s+at\s+(.+?)\s*$", re.I)
# «Career Opportunities at X», «Internship Opportunities at X»: the post is the employer's call, its title kept whole
OPPORTUNITIES = re.compile(r"^(?:Career|Internship|Job)s?\s+Opportunit(?:y|ies)\s+at\s+(.+?)\s*$", re.I)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Maldivian numbers have SEVEN digits («7771234», «+960 777 1234»): the usual body ({6,}, eight and more)
# lets them through. Seven here, measured on the 849 titles of 2026-12-08: 0 match with either body; the
# cost is over-scrubbing («2026 - 2027», «Room 101-105» would be withheld), never a leak.
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{5,}\d")
DAYS = 30
MAX_PAGES = 1000

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobmaldives] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def get(url):
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    _PACES.setdefault(host, Pace(host, own=1.0)).wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/javascript, application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def feed(body):
    """The `feed` object inside the script's callback — None if the body is not one."""
    body = body or ""
    i, j = body.find("("), body.rfind(")")
    if i < 0 or j <= i:
        return None
    try:
        d = json.loads(body[i + 1:j])
    except ValueError:
        return None
    return d.get("feed") if isinstance(d, dict) and isinstance(d.get("feed"), dict) else None


def next_link(f):
    """The feed's own `next` address, kept only on the two hosts the run knows."""
    for l in f.get("link") or []:
        if isinstance(l, dict) and l.get("rel") == "next" and l.get("href"):
            if urllib.parse.urlsplit(l["href"]).netloc in NEXT_HOSTS:
                return l["href"]
    return None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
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


def published(e):
    try:
        return datetime.datetime.fromisoformat(re.sub(r"\.\d+", "", e["published"]["$t"]))
    except (KeyError, TypeError, ValueError):
        return None


def record(e):
    raw = re.sub(r"\s+", " ", (e.get("title") or {}).get("$t") or "").strip()
    labels = [c.get("term", "").strip() for c in e.get("category") or [] if isinstance(c, dict)]
    by = [l for l in labels if l.endswith(" Jobs")]
    m = VACANCY.match(raw)
    title, employer = (m.group(1), m.group(2)) if m else (raw or None, None)
    if not employer and by:
        employer = re.sub(r"\s+Jobs$", "", by[0]).strip()
    o = OPPORTUNITIES.match(raw)
    if not employer and o:
        employer = o.group(1)
    title, t1 = scrub(title)
    employer, t2 = scrub(employer)
    pid = re.search(r"post-(\d+)$", (e.get("id") or {}).get("$t") or "")
    url = next((l.get("href") for l in e.get("link") or [] if isinstance(l, dict) and l.get("rel") == "alternate"), None)
    when = published(e)
    r = {
        "source": "jobmaldives", "country": "MV",
        "ledger_id": f"jobmaldives:{pid.group(1) if pid else url}", "id": pid.group(1) if pid else None,
        "url": url,
        "title": title,
        "employer": employer,
        "departments": [l for l in labels if not l.endswith(" Jobs")] or None,
        "posted": when.date().isoformat() if when else None,
    }
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r, when


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def cmd_list(a):
    horizon = now() - datetime.timedelta(days=a.days)
    url, pages, kept, seen, total, reached, undated, failed = START, 0, [], set(), None, False, 0, None
    while url and pages < MAX_PAGES:
        code, body = get(url)
        pages += 1
        f = feed(body)
        if code != 200 or f is None:
            if not kept:
                die(f"{url}: HTTP {code}, not the feed's script — the feed changed shape or refused.")
            failed = f"{url}: HTTP {code}, not the feed's script"
            break
        if total is None:
            t = (f.get("openSearch$totalResults") or {}).get("$t")
            total = int(t) if isinstance(t, str) and t.isdigit() else None
        entries = f.get("entry") or []
        for e in entries:
            if not isinstance(e, dict):
                continue
            r, when = record(e)
            if when is None:
                undated += 1
            elif when < horizon:
                reached = True
                break
            if r["ledger_id"] in seen:
                continue
            seen.add(r["ledger_id"])
            kept.append(r)
        if reached or not entries:
            break
        url = next_link(f)
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the summary feed, {pages} page(s): **{len(kept)} post(s) published in the last {a.days} day(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {undated} without a readable date, kept" if undated else "") + ".")
    if failed:
        note(f"**the walk broke before the horizon** — {failed}; the {len(kept)} read are printed.")
    elif not reached:
        note("**the horizon was not reached** — "
             + (f"the walk stopped at {MAX_PAGES} pages" if pages >= MAX_PAGES else "the feed ended first") + ".")
    note(f"the feed states {total if total is not None else 'no'} post(s) in all — an archive without expiry, "
         "printed, never a denominator.")
    if failed or (pages >= MAX_PAGES and not reached):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Job-Maldives.com (Maldives) — the JSON summary feed the page asks, newest first, back to a horizon; no post page, no description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the posts of the last --days days")
    s_.add_argument("--days", type=int, default=DAYS)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
