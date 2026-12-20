#!/usr/bin/env python3
"""We Work Remotely (`weworkremotely.com`, remote work, worldwide): the RSS feeds the board's own «RSS» page
writes, read over HTTP and merged. Issue #2615.

  weworkremotely.py list [--limit N]

THE RULES: `*` allows `/` and refuses `/admin/`, `/account/`, the job-seeker account and profile,
`/manage-company/` and the token links. The request goes out under Claude-User.

THE PAGES ARE CHALLENGED, THE FEEDS ARE NOT: `/` answers our client a Cloudflare challenge (403, «Just a
moment…», 2026-12-20). In a tab (Q40) it is served with no challenge, and its «RSS» page
(`/remote-job-rss-feed`) writes `/remote-jobs.rss` and one feed per category — the addresses below, copied
from that page on 2026-12-20, not composed. The feeds answer our client 200. If the page changes its feeds,
these addresses go stale: a feed answering 404 is said, and the run is partial.

THE TERMS (`/terms-and-conditions`, read in the tab on 2026-12-20): no clause on automated access, robots,
scraping or AI.

THE RECORD: each `<item>` gives `title` («Company: Post»), `region` («Anywhere in the World», «USA Only»…),
`country` (the countries a candidate may be hired from, flags and all — eligibility, not a workplace),
`state`, `category`, `type`, `pubDate`, `expires_at`, `guid`. Items are merged by guid across the feeds; an
item past `expires_at` is set aside. The description is not carried. The feeds are read with patterns, not an
XML parser.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import email.utils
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

HOST = "weworkremotely.com"
BASE = f"https://{HOST}"
# As written by `/remote-job-rss-feed` on 2026-12-20 (read in a tab: the page is challenged for our client).
FEEDS = (
    "/remote-jobs.rss",
    "/categories/remote-customer-support-jobs.rss",
    "/categories/remote-product-jobs.rss",
    "/categories/remote-full-stack-programming-jobs.rss",
    "/categories/remote-back-end-programming-jobs.rss",
    "/categories/remote-front-end-programming-jobs.rss",
    "/categories/remote-programming-jobs.rss",
    "/categories/remote-sales-and-marketing-jobs.rss",
    "/categories/remote-management-and-finance-jobs.rss",
    "/categories/remote-design-jobs.rss",
    "/categories/remote-devops-sysadmin-jobs.rss",
    "/categories/all-other-remote-jobs.rss",
)
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
ITEM_RE = re.compile(r"(?s)<item>(.*?)</item>")
GUID_RE = re.compile(r"^https://weworkremotely\.com/remote-jobs/([A-Za-z0-9-]+)$")
FLAG_RE = re.compile("[\U0001F1E6-\U0001F1FF]")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[weworkremotely] {msg}", file=sys.stderr)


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
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no Crawl-delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "application/rss+xml,application/xml;q=0.9,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def tag(item, name):
    m = re.search(rf"(?s)<{name}>(.*?)</{name}>", item)
    if not m:
        return None
    v = m.group(1).strip()
    if v.startswith("<![CDATA[") and v.endswith("]]>"):
        v = v[9:-3]
    v = htmlmod.unescape(v).strip()
    return v or None


def when(stamp):
    """An RFC 822 date → an aware datetime, or None."""
    try:
        d = email.utils.parsedate_to_datetime(stamp or "")
    except (TypeError, ValueError, IndexError):
        return None
    return d if d and d.tzinfo else None


def eligible(v):
    """«🇨🇦 Canada, 🇬🇧 United Kingdom of Great Britain and Northern Ireland, and 🇵🇱 Poland» → the three names, split on the flags."""
    if not v:
        return []
    if not FLAG_RE.search(v):                      # no flags: the field is one name, kept whole
        return [v.strip()]
    parts = re.split(r"[\U0001F1E6-\U0001F1FF]{2}", v)   # each country opens with its flag; «and» may sit inside a name
    return [re.sub(r"^(?:and\s+)|[,\s]+(?:and)?$", "", p.strip()).strip(" ,") for p in parts if p.strip(" ,")]


def record(item):
    """An `<item>` → the record, or None when it cannot be named. The description is not carried."""
    guid, title = tag(item, "guid"), tag(item, "title")
    m = GUID_RE.match(guid or "")
    if not m or not title:
        return None
    company, sep, post = title.partition(": ")
    if not sep:
        company, post = None, title
    posted, expires = when(tag(item, "pubDate")), when(tag(item, "expires_at"))
    return {
        "source": "weworkremotely", "country": None,
        "ledger_id": f"weworkremotely:{m.group(1)}", "id": m.group(1),
        "title": post.strip(), "employer": (company or "").strip() or None,
        "region": tag(item, "region"), "eligible": eligible(tag(item, "country")), "state": tag(item, "state"),
        "category": tag(item, "category"), "contract": tag(item, "type"),
        "posted": posted.date().isoformat() if posted else None,
        "closes": expires.date().isoformat() if expires else None,
        "remote": True, "url": guid,
    }


def cmd_list(a):
    now = datetime.datetime.now(datetime.timezone.utc)
    seen, emitted, expired, bad, missing, items = set(), 0, 0, 0, [], 0
    for path in FEEDS:
        url = BASE + path
        code, feed = request(url)
        if code != 200:
            missing.append(f"{path} (HTTP {code})")
            continue
        found = ITEM_RE.findall(feed)
        items += len(found)
        for item in found:
            r = record(item)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            exp = when(tag(item, "expires_at"))
            if exp and exp < now:
                expired += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    if len(missing) == len(FEEDS):
        die(f"no feed answered: {', '.join(missing)}", EXIT_PARTIAL)
    note(f"{emitted} emitted of the {len(seen)} distinct adverts in {len(FEEDS) - len(missing)} feeds ({items} items); "
         f"{expired} past `expires_at`, {bad} that do not read"
         + (f"; feeds that did not answer: {', '.join(missing)}" if missing else ""))
    note("the feeds the board's RSS page writes; the pages themselves are challenged for this client. No description is carried.")
    if bad or missing:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="We Work Remotely — the RSS feeds its RSS page writes, merged. Issue #2615.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help=f"the {len(FEEDS)} feeds (1 request each)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
