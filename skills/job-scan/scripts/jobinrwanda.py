#!/usr/bin/env python3
"""Job in Rwanda (`www.jobinrwanda.com`, Rwanda): the site's own **Jobs** tab, one
server-rendered page, its cards sorted by the badge the site writes; tenders, consultancies
and the other tabs are named with their own counts, never mixed in.

  jobinrwanda.py list [--limit N]

THE TABS ARE THE SITE'S (#1981)

The home page and every list write the tab bar «Featured 193 · Jobs 98 · Tenders 76 ·
Consultancy 10 · Public 3 · Others 9» (2026-12-09), linking `/jobs/featured`, `/jobs/all`,
`/jobs/tender`, `/jobs/consultancy`, `/jobs/public-adverts`, `/jobs/others`. All share the
`/job/<slug>` path, so the path does not tell a job from a tender. **The tabs and the card's
own badge do**: measured the same day, `/jobs/all` held 98 cards all badged «Job»; `/jobs/tender`
76 «Tender»; `/jobs/consultancy` 10 «Consultancy» (terms of reference); `/jobs/public-adverts`
2 «Tender» and 1 «Other»; `/jobs/others` 9 «Other» (training intakes). None of them shares a
node id with `/jobs/all`.

So the adapter reads **only `/jobs/all`**, emits the cards badged «Job», counts any other
badge found there as set aside, and prints the other tabs' own counts from the tab bar — read,
never walked. `/jobs/all` has no pager: one page, «emitted N» next to «Jobs N».

THE RECORD — FROM THE CARD

Node id (`data-history-node-id`), title, employer, place, «Published on DD-MM-YYYY», the
deadline's own `<time datetime>`, the level line, and the page's `/job/<slug>` URL. An advert past
its deadline is not emitted. **Only `KEEP` leaves** (#75). 2 s between requests.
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
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.jobinrwanda.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/all"
ARTICLE = re.compile(r'<article data-history-node-id="(\d+)"(.*?)</article>', re.S)
HREF = re.compile(r'href="(/job/[^"#?]+)"')
TITLE = re.compile(r'<h5 class="card-title">(.*?)</h5>', re.S)
EMPLOYER = re.compile(r'<a href="/employer/[^"]+">(.*?)</a>', re.S)
PUBLISHED = re.compile(r"Published on (\d{2})-(\d{2})-(\d{4})")
DEADLINE = re.compile(r'<time datetime="(\d{4}-\d{2}-\d{2})')
BADGE = re.compile(r'<span class="badge[^"]*">([^<]+)</span>')
TAB = re.compile(r'href="/jobs/(featured|all|tender|consultancy|public-adverts|others)"[^>]*>\s*([A-Za-z]+)\s*(?:<[^>]+>\s*)*(\d+)')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "level", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "jobinrwanda", "host": "www.jobinrwanda.com", "by": "terms",
           "clause": "«Job in Rwanda Content»",
           "says": "The use of any data mining, robots or similar data gathering or extraction methods is "
                   "prohibited unless expressly approved by Job in Rwanda in writing.",
           "at": "https://www.jobinrwanda.com/page/terms-use", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobinrwanda] {msg}", file=sys.stderr)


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
    s = re.sub(r"<!--.*?-->", "", s or "", flags=re.S)
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def tabs(page):
    """{tab path: (label, count)} as the tab bar writes them."""
    return {k: (label, int(n)) for k, label, n in TAB.findall(re.sub(r"<!--.*?-->", "", page, flags=re.S))}


def cards(page):
    out = []
    for nid, block in ARTICLE.findall(page):
        h = HREF.search(block)
        if not h:
            continue
        clean = re.sub(r"<!--.*?-->", "", block, flags=re.S)
        t, e, p, d = TITLE.search(block), EMPLOYER.search(clean), PUBLISHED.search(clean), DEADLINE.search(clean)
        meta = text(clean.split('class="card-text"', 1)[1]) if 'class="card-text"' in clean else ""
        place = re.search(r"\|\s*([^|]+?)\s*\|\s*Published on", meta)
        level = re.search(r"Deadline\s+\d{2}-\d{2}-\d{4}\s+(.+?)\s+(?:Job|Tender|Consultancy|Other)\s*$", meta)
        out.append({"source": "jobinrwanda", "country": "RW", "ledger_id": f"jobinrwanda:{nid}", "id": nid,
                    "url": BASE + h.group(1), "title": text(t.group(1)) if t else None,
                    "employer": text(e.group(1)) if e else None, "location": place.group(1) if place else None,
                    "level": level.group(1) if level else None,
                    "posted": f"{p.group(3)}-{p.group(2)}-{p.group(1)}" if p else None,
                    "closes": d.group(1) if d else None,
                    "badge": ", ".join(BADGE.findall(clean)) or None})
    return out


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.date.today()).isoformat()
    code, page = get(LIST)
    got = cards(page) if code == 200 else []
    bar = tabs(page) if code == 200 else {}
    if not got or "all" not in bar:
        die(f"{LIST}: HTTP {code}, no job card or no «Jobs N» tab — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    seen, emitted, aside, expired = set(), 0, {}, 0
    for rec in got:
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        if rec["badge"] != "Job":
            aside[rec["badge"] or "no badge"] = aside.get(rec["badge"] or "no badge", 0) + 1
            continue
        if rec["closes"] and rec["closes"] < today:
            expired += 1
            continue
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
        if a.limit and emitted >= a.limit:
            break
    stated = bar["all"][1]
    others = ", ".join(f"{lab} {n}" for k, (lab, n) in bar.items() if k not in ("all", "featured"))
    set_aside = ", ".join(f"{k} {v}" for k, v in aside.items()) or "none"
    diff = "" if a.limit else (" — equal" if len(seen) == stated else f" — {abs(stated - len(seen))} {'short' if len(seen) < stated else 'over'}")
    note(f"the Jobs tab: {len(seen)} card(s) read, the tab states {stated}{diff}; set aside by their own badge: {set_aside}; "
         f"{expired} past their deadline (not emitted); **{emitted} emitted**.")
    note(f"Not read — the site's other tabs, by their own counts: {others or 'none written'}. Tenders, consultancies and "
         "training calls are listed there under the same /job/ path; none is emitted.")
    if not emitted:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Job in Rwanda: the site's Jobs tab, cards sorted by their own badge.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read /jobs/all")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
