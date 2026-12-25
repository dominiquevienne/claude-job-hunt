#!/usr/bin/env python3
"""GoodWork (`www.goodwork.ca`, Canada): green, social and non-profit jobs, read from its own list and pager. Issue #2221.

  goodwork.py list [--limit N]

OFF BY DEFAULT: a comment of its `robots.txt` says «GoodWork does not authorize automated job aggregation» (`REFUSED`,
#2273). Nothing is sent, not even for `robots.txt`, until the user writes `boards.goodwork-ca.terms_acknowledged: true`
(owner, Q48, 2026-12-11).

THE RULES (`robots.txt`, 2026-12-23): six named agents are refused everything (Indeed, Jooble, Jobrapido); there is no `*`
group, so `/jobs` is open to us. No `Crawl-delay`: 5 s of our own.

THE LIST: `/jobs` states «Page 1 of 4 (50 of 188 postings)» (2026-12-23) and links its pager as `/jobs/2` … `/jobs/4`;
each page is read from the link the previous one writes, to the end. The page says every posting shown is open
(«removed automatically on the deadline»), and each row's image carries «Status: Open/apply now. Date posted: Dec 21, 2026.»

A ROW: `<a href="/<kind>/<slug>-<id>">title</a>, <what the publisher wrote: terms, employer, place>`. Three kinds:
- `/jobs/…`: a posting. Emitted, unless its own words say volunteering («vol.», «volunteer», «free/vol.»).
- `/volunteer/…`: a volunteer post. Counted apart.
- `/a/…`: a standing page (an appeal, a group of camps, a farm partnership). Counted apart.
A row whose status is not «Open» is counted apart too. The rest of the line is free text in no fixed order, so it is
emitted whole as `details`, never split into employer and place by a guess.

THE RECORD: `goodwork:<id>`, the advert's address, title, details, posted.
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
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.goodwork.ca"
BASE = f"https://{HOST}"
LIST = "/jobs"
PAGE = re.compile(r"^/jobs/\d{1,3}$")
ROW = re.compile(r'<div id="\d+" class="listingthumb row"[^>]*>(.*?)'
                 r'(?=<div id="\d+" class="listingthumb row"|<div class="listing row"|$)', re.S)
LINK = re.compile(r'<span style="color:black;">\s*<a href="(/(jobs|volunteer|a)/[a-z0-9-]*?-(\d+))">(.*?)</a>(.*?)</span>\s*</div>',
                  re.S)
STATUS = re.compile(r'<span title="Status: ([^".]*)\. Date posted: ([A-Z][a-z]{2}) (\d{1,2}), (\d{4})\.?">')
STATED = re.compile(r"Page (\d+) of (\d+) \((\d+) of (\d+) postings\)")
VOLUNTEER = re.compile(r"(?i)^(?:free/)?vol(?:\.|unteer)(?:/board)?$")
MONTHS = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "details", "posted")
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "goodwork-ca", "host": "www.goodwork.ca", "by": "robots-comment", "clause": "comment in robots.txt",
           "says": "GoodWork does not authorize automated job aggregation",
           "note": "the sentence is aimed at aggregation; the terms of use name no robot",
           "at": "https://www.goodwork.ca/robots.txt", "read": "2026-12-23"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[goodwork] {msg}", file=sys.stderr)


def addressed(url):
    """Only the list and its pager, on this host, over https, without a query."""
    u = urllib.parse.urlsplit(url)
    return (u.scheme == "https" and u.netloc == HOST and (u.path == LIST or bool(PAGE.match(u.path)))
            and not u.query and not u.fragment)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)


def fetch(url):
    """(code, body). No refusal is retried."""
    if not addressed(url):
        die(f"{url}: not the list or its pager — refused before sending", EXIT_REFUSED)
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


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def rows(page):
    """[(row, None) | (None, the row's text)]: a row that does not read is returned as its text, never dropped."""
    out = []
    for r in ROW.findall(page or ""):
        a, s = LINK.search(r), STATUS.search(r)
        if not a or not s or s.group(2) not in MONTHS:
            out.append((None, text(r)[:120]))
            continue
        path, kind, ident, title, rest = a.groups()
        try:
            posted = dt.date(int(s.group(4)), MONTHS[s.group(2)], int(s.group(3))).isoformat()
        except ValueError:
            out.append((None, text(r)[:120]))
            continue
        details = text(rest).lstrip(", ").strip() or None
        fields = [f.strip() for f in (details or "").split(",")]
        out.append(({"kind": kind, "id": ident, "url": BASE + path, "title": text(title) or None, "details": details,
                     "posted": posted, "open": s.group(1).startswith("Open"),
                     "volunteer": kind == "volunteer" or any(VOLUNTEER.match(f) for f in fields)}, None))
    return out


def next_page(page, n):
    """The address of page `n` as the page writes it, or None."""
    for href in re.findall(r'href="([^"#]+)"', page or ""):
        if href == f"/jobs/{n}":
            return BASE + href
    return None


def cmd_list(a, get=None):
    get = get or fetch
    url, n, read, stated, unread, unreadable = BASE + LIST, 1, 0, None, [], []
    seen, counts, emitted = set(), {"volunteer": 0, "standing": 0, "not open": 0, "repeated": 0}, 0
    while url:
        code, page = get(url)
        got = rows(page) if code == 200 else []
        if not got:
            unread.append(url)
            note(f"{url}: HTTP {code}, no row — not read, named here")
            break
        read += 1
        m = STATED.search(text(page))
        stated = stated or (m and {"pages": int(m.group(2)), "total": int(m.group(4))})
        for r, raw in got:
            if r is None:
                unreadable.append(raw)
                continue
            if r["id"] in seen:
                counts["repeated"] += 1
                continue
            seen.add(r["id"])
            if r["kind"] == "a":
                counts["standing"] += 1
            elif r["volunteer"]:
                counts["volunteer"] += 1
            elif not r["open"]:
                counts["not open"] += 1
            elif not (a.limit and emitted >= a.limit):
                print(json.dumps({"source": "goodwork", "country": "CA", "ledger_id": f"goodwork:{r['id']}", "id": r["id"],
                                  "url": r["url"], "title": r["title"], "details": r["details"], "posted": r["posted"]},
                                 ensure_ascii=False))
                emitted += 1
        n += 1
        url = next_page(page, n)
    total = stated["total"] if stated else None
    pages = stated["pages"] if stated else None
    note(f"{read} page(s) read of the {pages} the site states; {len(seen)} posting(s) of the {total} it states. "
         f"Counted apart, not emitted: {counts['volunteer']} volunteer, {counts['standing']} standing page(s) under /a/, "
         f"{counts['not open']} not open, {counts['repeated']} repeated. **{emitted} emitted.**")
    for raw in unreadable:
        note(f"a row that does not read, named here: {raw}")
    if not seen and not unreadable:
        sys.exit(EXIT_BROKEN)
    if unread or unreadable or (total is not None and len(seen) < total):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="GoodWork — green, social and non-profit jobs in Canada. Issue #2221. "
                                            "Off until boards.goodwork-ca.terms_acknowledged: true.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every page of the list; volunteer posts and standing pages counted apart")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
