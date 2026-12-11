#!/usr/bin/env python3
"""智联招聘 Zhaopin (`www.zhaopin.com`) — China, one position page at a time: the first twenty national offers of each position.

  zhaopin.py positions                       # the position slugs the front page links, with their names
  zhaopin.py search --position java [--position kuaiji …] [--limit N]

THE RULES LEAVE ONLY PATHS, AND ONLY ONE LIST PATH STAYS A PATH

The rules (592 B) refuse to `*` every query string (`/*?*`), every `*/api/*`,
every `/*.json*` and `/*.js*`. Measured 2026-12-07 12:44–12:50 UTC:

  * `/sou/jl530/` and `/sou/jl530/p2` — the path walks #156 named — REDIRECT
    to `/jobs/?jl=530`, a query string the rules refuse. **The adapter never
    asks for them, and refuses any redirect whose target the rules refuse**
    (the redirect handler takes the guard again on the new URL). *The first
    measurement followed that redirect once, through `bin/fetch-body.py`,
    before this was seen.*
  * `/position/<slug>/` stays a path: 200, server-rendered, its
    `__INITIAL_STATE__` carrying `positionList` — 20 offers, national
    (`queryParams.jl = 489`), in the page's own order (`order: 11` — not date
    order: an accountant page mixed January and December). «Load more» is a
    client call to the refused `/api/`.

**NO COUNT IS STATED AND NO PAGE SAYS IT IS COMPLETE.** `positionCount` is 0
on every page read and `hasMore` was False even for 会计 (accountant)
nationally, so neither is a witness. The witness is internal and named:
the cards the page served against the records emitted, per position, and
the distinct ids across positions. **The board's size is not known from here,
and the adapter says so on every run.**

THE RECORD: the job number (`CC…J…`, also in `/jobdetail/<number>.htm`),
title, company, city and district, salary as written («4000-6000元»),
experience, education, publication time, the position slug it came from.
**`displayPhoneNumber` and the recruiter (`staffCard`) are never emitted.**

THE POSITIONS: the front page links 900 `/position/<slug>/` with their
Chinese names; `positions` prints them so a person can choose. A search
term the front page does not link has no path form.

Measured for #1517 (opened under #1368), 2026-12-07 12:44–12:52 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _zero import empty_first_page
import _gated  # #1607
import _refusal  # #2273

HOST = "www.zhaopin.com"
BASE = "https://www.zhaopin.com"
POSITION = BASE + "/position/{slug}/"
SLUG_RE = re.compile(r"^[a-z0-9]+$")
STATE_RE = re.compile(r"__INITIAL_STATE__\s*=\s*(\{.*?\})\s*</script>", re.S)
LINK_RE = re.compile(r'<a[^>]*href="https://www\.zhaopin\.com/position/([a-z0-9]+)/?"[^>]*>([^<]*)</a>')

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `search` run must produce to count as working — the four keys filled on the
# 60 records of three positions (java, kuaiji, xiaoshou) on 2026-12-07 12:51 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("search",)}


REFUSED = {"board": "zhaopin", "host": "www.zhaopin.com", "by": "terms", "clause": "«特别提示»",
           "says": "“非法获取”是指采用包括但不限于“蜘蛛”(spider)程序、爬虫程序、拟人程序、自动化脚本、数据挖掘工具等非真"
                   "实用户操作的手段",
           "means": "«unlawfully obtaining» means using spider programs, crawlers, programs that imitate a person, automated "
                    "scripts, data mining tools and other means not operated by a real user",
           "held": "its terms also forbid using any of its content with an artificial intelligence, deployment "
                   "of a model included, and the owner has not settled that clause",
           "at": "https://rd6.zhaopin.com/aboutus/legal/service", "read": "2026-12-11"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zhaopin] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (`/sou/…` →
    `/jobs/?jl=…`). Since #1607 the handler is the shared one, which ends on 7 (8 for an
    unknown) and follows 308 on every Python; the name stays for this module's bench."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.5)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9", "Accept-Language": "zh-CN,zh;q=0.9"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def state(body, url):
    m = STATE_RE.search(body or "")
    if not m:
        die(f"{url}: HTTP 200 and no `__INITIAL_STATE__` — the page changed shape.", EXIT_PARTIAL)
    try:
        return json.loads(m.group(1))
    except ValueError:
        die(f"{url}: `__INITIAL_STATE__` is not JSON — the page changed shape.", EXIT_PARTIAL)


def text(v):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(v or "")))).strip() or None


def record(p, slug):
    number = (p.get("number") or "").strip()
    return {
        "source": "zhaopin", "country": "CN", "ledger_id": f"zhaopin:{number}", "id": number,
        "url": f"{BASE}/jobdetail/{number}.htm",
        "title": text(p.get("name")),
        "employer": text(p.get("companyName")),
        "city": text(p.get("workCity")),
        "district": text(p.get("cityDistrict")),
        "salary": text(p.get("salary60")),
        "experience": text(p.get("workingExp")),
        "education": text(p.get("education")),
        "posted": p.get("publishTime") or None,
        "position": slug,
        # `displayPhoneNumber` and the recruiter card (`staffCard`) are never read into a record
    }


def cmd_positions(a):
    code, body = get(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}")
    seen = {}
    for slug, name in LINK_RE.findall(body):
        seen.setdefault(slug, text(name))
    if not seen:
        die(empty_first_page("zhaopin", "", "position link", where=BASE + "/"), EXIT_PARTIAL)
    for slug, name in sorted(seen.items()):
        print(json.dumps({"position": slug, "name": name}, ensure_ascii=False))
    note(f"{len(seen)} position slug(s) linked from the front page.")


def cmd_search(a):
    rows, seen, served = [], set(), 0
    for slug in a.position:
        if not SLUG_RE.match(slug):
            die(f"--position {slug}: a slug is lower-case letters and digits, as `positions` prints it")
        url = POSITION.format(slug=slug)
        code, body = get(url)
        if code == 404:
            note(f"{slug}: HTTP 404 — no such position page.")
            continue
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        st = state(body, url)
        cards = st.get("positionList") or []
        served += len(cards)
        kept = 0
        for p in cards:
            r = record(p, slug)
            if not r["id"] or r["id"] in seen:
                continue
            seen.add(r["id"])
            rows.append(r)
            kept += 1
        q = st.get("queryParams") or {}
        note(f"{slug} («{q.get('kw')}», jl {q.get('jl')}): {len(cards)} card(s) served, {kept} new record(s).")
        if not cards:
            note(empty_first_page("zhaopin", slug, "offer", where=url))
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"**{len(rows)} distinct offer(s)** from {served} card(s) over {len(a.position)} position page(s). "
         "No count is stated and no page says it is complete: these are the first cards of each "
         "position, in the page's own order — the board's size is not known from here.")
    if served and not rows:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Zhaopin — /position/<slug>/ pages, the first 20 national offers each; queries and /api/ are refused by the rules and never asked.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("positions", help="the position slugs linked from the front page, with their names")
    s.set_defaults(fn=cmd_positions)
    s = sub.add_parser("search", help="the first offers of one or more position pages")
    s.add_argument("--position", action="append", required=True)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
