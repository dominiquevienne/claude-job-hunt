#!/usr/bin/env python3
"""Chiletrabajos (`www.chiletrabajos.cl`, Chile): the RSS feed the front page writes, one request for the whole
board. Issue #2613.

  chiletrabajos.py list [--days 30] [--limit N]

THE RULES: `*` refuses `/partners/` and `/ofertasmuchomas`; `Scrapy,proximic` are refused `/`. Neither of our
names is named; the paths read are allowed. The request goes out under Claude-User.

THE TERMS: «Términos y condiciones» (read 2026-12-20) have no clause on automated access, robots or the reuse
of the adverts; they bind what users submit, and the brand.

THE ROUTE: `/` writes `/rss.xml`. The feed holds every advert of the last ~2½ months (35 696 on 2026-12-20,
21 MB, `lastBuildDate` a few days behind), each `<item>` with `category`, `title` («<post> | <city>»), `link`
(`/trabajo/<slug>-<id>`), a short `description`, `pubDate` (ISO) and `guid` (the id). Items dated within
`--days` (default 30) are emitted. The description, an excerpt of the advert, is not carried. The feed is read
with patterns, not an XML parser: it is a stranger's 21 MB document.

An item with no guid, title or link makes the run partial. `--limit N` caps what is emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "www.chiletrabajos.cl"
BASE = f"https://{HOST}"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
FEED_RE = re.compile(r'href="(https://www\.chiletrabajos\.cl/rss\.xml)"')
ITEM_RE = re.compile(r"(?s)<item>(.*?)</item>")
LINK_RE = re.compile(r"^https://www\.chiletrabajos\.cl/trabajo/[A-Za-z0-9-]+$")
BUILT_RE = re.compile(r"<lastBuildDate>([^<]*)</lastBuildDate>")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[chiletrabajos] {msg}", file=sys.stderr)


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
    _PACES.setdefault(HOST, Pace(HOST, own=1.5)).wait()   # no Crawl-delay written; 1.5 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,application/rss+xml,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=180) as r:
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


def record(item):
    """An `<item>` → the record, or None when it cannot be named. The description is not carried."""
    gid, title, link = tag(item, "guid"), tag(item, "title"), tag(item, "link")
    if not gid or not gid.isdigit() or not title or not link or not LINK_RE.match(link):
        return None
    post, sep, city = title.rpartition(" | ")
    if not sep:
        post, city = title, None
    stamp = tag(item, "pubDate") or ""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", stamp)
    return {
        "source": "chiletrabajos", "country": "CL",
        "ledger_id": f"chiletrabajos:{gid}", "id": gid,
        "title": post.strip(), "place": (city or "").strip() or None,
        "category": tag(item, "category"),
        "posted": m.group(1) if m else None,
        "url": link,
    }


def cmd_list(a):
    since = (datetime.date.today() - datetime.timedelta(days=a.days)).isoformat()
    code, root = request(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}", EXIT_PARTIAL)
    m = FEED_RE.search(root)
    if not m:
        die(f"{BASE}/: 200 but no `/rss.xml` is written — the page changed; not an empty board", EXIT_PARTIAL)
    code, feed = request(m.group(1))
    if code != 200:
        die(f"{m.group(1)}: HTTP {code}", EXIT_PARTIAL)
    items = ITEM_RE.findall(feed)
    if not items:
        die(f"{m.group(1)}: 200 but no <item> — the feed changed; not an empty board", EXIT_PARTIAL)
    built = BUILT_RE.search(feed)
    emitted = older = undated = bad = 0
    seen = set()
    for item in items:
        r = record(item)
        if r is None:
            bad += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if not r["posted"]:
            undated += 1
        elif r["posted"] < since:
            older += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} emitted of the {len(items)} items in the feed (built {built.group(1).strip() if built else 'at an unwritten time'}); "
         f"{older} published before {since}, {undated} undated (emitted), {bad} that do not read")
    note("one request for the whole board; the description, an excerpt of the advert, is not carried.")
    if bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Chiletrabajos (Chile) — the RSS feed `/` writes, in one request. Issue #2613.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="`/`, then the feed it writes (2 requests)")
    s.add_argument("--days", type=int, default=30, help="the window, in days of publication (default 30)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
