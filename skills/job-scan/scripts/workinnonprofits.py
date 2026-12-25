#!/usr/bin/env python3
"""WorkInNonProfits.ca (`workinnonprofits.ca`, Canada): non-profit jobs, read from the job feed its own pages declare.
Issue #2223.

  workinnonprofits.py list [--limit N]

OFF BY DEFAULT: the publisher's terms forbid «automated means, including spiders, robots, crawlers, data mining tools»
(`REFUSED`, #2273). Nothing is sent, not even for `robots.txt`, until the user writes
`boards.workinnonprofits.terms_acknowledged: true` (owner, Q48, 2026-12-11).

THE RULES (`robots.txt`, 2026-12-23): `*` refuses `/email/`, `/account/`, `/share_ping/`; the feed is open.

THE ROUTE: the list page `/jobs/list` carries no row in its HTML; it declares, by `<link rel="alternate">`, four feeds: jobs
and volunteer opportunities, each as RSS2 and Atom. This reads ONE: the jobs, RSS2, `/dynamic/job_feed_rss2.xml`. The
volunteer posts are in their own feed, which is never read: none reaches the record.

THE BOUND: the feed carries the newest 50 (2026-12-23: posted 18.12 to 23.12) and states no total; the list stated 216 on
2026-12-10. Every run says it reads the feed's newest only, and exits 0: that bound is the feed's structure.

AN ITEM: title, `/jobs/view/<id>/E`, pubDate, and a description of `<b>Employer:</b> …<br/><b>Location:</b> …<br/>
<b>Type:</b> …<br/><b>Deadline:</b> Wednesday, 30 December 2026`. `Type` is the employer's own words (terms, then pay);
it is emitted as written. A post whose deadline is past is counted apart.

THE RECORD: `workinnonprofits:<id>`, the advert's address, title, employer, place, terms, posted, closes.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import email.utils
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "workinnonprofits.ca"
FEED = f"https://{HOST}/dynamic/job_feed_rss2.xml"
JOB = re.compile(r"^https://workinnonprofits\.ca/jobs/view/(\d+)/[A-Z]$")
FIELD = re.compile(r"<b>\s*([A-Za-z]+)\s*:\s*</b>\s*(.*?)\s*(?=<br\s*/?>|<a\b|$)", re.S)
DEADLINE = re.compile(r"^(?:[A-Z][a-z]+,\s*)?(\d{1,2}) ([A-Z][a-z]+) (\d{4})$")
MONTHS = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"), 1)}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "terms", "posted", "closes")
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "workinnonprofits", "host": "workinnonprofits.ca", "by": "terms",
           "clause": "the list of what the user agrees not to do, o)",
           "says": "use automated means, including spiders, robots, crawlers, data mining tools, or the like to download "
                   "data from the Service - unless expressly permitted by WorkInNonProfits.ca",
           "at": "https://workinnonprofits.ca/terms", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[workinnonprofits] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(code, body). No refusal is retried."""
    if url != FEED:
        die(f"{url}: not the job feed this adapter reads — refused before sending", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en-CA,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def items(body):
    """The feed's items, or None when the body is not an RSS feed (or declares a DTD, which is never parsed)."""
    if not body or re.search(r"<!(?:DOCTYPE|ENTITY)", body[:4096], re.I):
        return None
    try:
        root = ET.fromstring(body.encode("utf-8"))
    except ET.ParseError:
        return None
    return root.findall("./channel/item") if root.tag == "rss" else None


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


def closes(s):
    m = DEADLINE.match(s or "")
    if not m or m.group(2) not in MONTHS:
        return None
    try:
        return dt.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    except ValueError:
        return None


def record(item):
    """(record, None) or (None, why it does not read)."""
    link = (item.findtext("link") or "").strip()
    m = JOB.match(link)
    title = text(item.findtext("title"))
    if not m or not title:
        return None, f"{title or '(no title)'} — {link or '(no link)'}"
    f = {k.lower(): text(v) for k, v in FIELD.findall(item.findtext("description") or "")}
    try:
        posted = email.utils.parsedate_to_datetime(item.findtext("pubDate") or "").date().isoformat()
    except (TypeError, ValueError):
        posted = None
    c = closes(f.get("deadline"))
    if f.get("deadline") and c is None:
        return None, f"{title}: a deadline that does not read, «{f['deadline']}»"
    return {"source": "workinnonprofits", "country": "CA", "ledger_id": f"workinnonprofits:{m.group(1)}", "id": m.group(1),
            "url": link, "title": title, "employer": f.get("employer"), "place": f.get("location"),
            "terms": f.get("type"), "posted": posted, "closes": c.isoformat() if c else None}, None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or dt.date.today()
    code, body = get(FEED)
    got = items(body) if code == 200 else None
    if got is None:
        die(f"{FEED}: HTTP {code}, not an RSS feed — a misreading, not an empty board.", EXIT_BROKEN)
    seen, expired, unread, emitted = set(), 0, [], 0
    for it in got:
        r, why = record(it)
        if r is None:
            unread.append(why)
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["closes"] and r["closes"] < today.isoformat():
            expired += 1
        elif not (a.limit and emitted >= a.limit):
            print(json.dumps({k: r.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    note(f"the job feed's {len(got)} item(s), its newest only: the feed states no total (the list stated 216 on "
         f"2026-12-10). Counted apart, not emitted: {expired} past their deadline. **{emitted} emitted.** Volunteer posts "
         f"have their own feed, never read.")
    for why in unread:
        note(f"an item that does not read, named here: {why}")
    if not got:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="WorkInNonProfits.ca — non-profit jobs in Canada, from its job feed. Issue "
                                            "#2223. Off until boards.workinnonprofits.terms_acknowledged: true.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest jobs the feed carries; posts past their deadline counted apart")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
