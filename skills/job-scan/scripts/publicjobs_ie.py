#!/usr/bin/env python3
"""publicjobs.ie (Ireland — the State's public-service recruitment body): the vacancies of its
Oleeo (TAL.net) job board, walked by the board's own «Next page» links.

  publicjobs_ie.py list [--pages N] [--limit N]

THE HOSTS: `www.publicjobs.ie` links three job boards on `publicjobs.tal.net` —
`…/candidate/jobboard/vacancy/3/adv/` «Job Search», `/6/` and `/7/` «Available Appointments».
Board 3 carried the three vacancy types (External Recruiter, publicjobs, State Boards) on
2026-12-09; boards 6 and 7 were single-type subsets of it. Board 3 is the list.

THE RULES: `publicjobs.tal.net/robots.txt` (215 B, 2026-12-09) — `*` refuses `/*/agent/`,
`/*/ats/` and `/*/channel/`, with **`Crawl-delay: 10`**; `ClaudeBot`, `GPTBot` and three
others are refused `/`. `Claude-User` is not named and falls under `*`: the job board is
allowed. 10 s between requests, always.

THE PAGE: server-rendered tiles `<li … data-oppid="N">`, each with its link
`/candidate/so/pm/1/pl/3/opp/<id>-<slug>/en-GB`, title, «Vacancy type», «Department/
Organisation», «Location», «Advertising Date», «Closing Date» (`4 Dec 2026`). The page's own
«Next page» link (`?start=50`) is the only way forward this script takes.

THE WITNESS: pages walked, distinct tiles read, and why the walk stopped (no next link, or
`--pages`). No total is stated by the board.

Measured for #1879, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "publicjobs.tal.net"
LIST = "https://publicjobs.tal.net/vx/lang-en-GB/mobile-0/appcentre-ext/brand-4/xf-423dd989250d/candidate/jobboard/vacancy/3/adv/"
RETRY_WAIT = 10
sleep = time.sleep
TILE = re.compile(r'<li class="[^"]*opp-container[^"]*" id="oppid-(\d+)" data-oppid="\1">(.*?)</li>', re.S)
LINK = re.compile(r'<a class="subject" href="(https://publicjobs\.tal\.net/vx/[^"]*/candidate/so/pm/\d+/pl/\d+/opp/\d+-[^"]*)">\s*(.*?)\s*</a>', re.S)
FIELD = re.compile(r'<span class="candidate-opp-field-label">([^<]*):</span>\s*([^<]*?)\s*</div>')
NEXT = re.compile(r'<span class="next_links">\s*<a href="(\?start=\d+)">Next page</a>')
REFUSED_PATH = re.compile(r"/(?:agent|ats|channel)/")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "organisation"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[publicjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if REFUSED_PATH.search(parts.path):
        die(f"{url}: refused in writing (/*/agent/, /*/ats/, /*/channel/) — never asked", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=10.0)   # the host's written Crawl-delay


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html", "Accept-Language": "en-GB"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(v):
    v = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", v or ""))).strip()
    return v or None


def day(v):
    try:
        return datetime.datetime.strptime(v or "", "%d %b %Y").date().isoformat()
    except ValueError:
        return None


def tiles(body):
    out = []
    for oid, inner in TILE.findall(body or ""):
        m = LINK.search(inner)
        if not m:
            out.append(None)
            continue
        f = {k.strip(): text(v) for k, v in FIELD.findall(inner)}
        out.append({"source": "publicjobs-ie", "country": "IE", "ledger_id": f"publicjobs-ie:{oid}", "id": oid,
                    "url": html.unescape(m.group(1)), "title": text(m.group(2)),
                    "vacancy_type": f.get("Vacancy type"), "organisation": f.get("Department/Organisation"),
                    "location": f.get("Location"), "posted": day(f.get("Advertising Date")), "closes": day(f.get("Closing Date"))})
    return out


def cmd_list(a):
    url, pages, seen, out, unread, failed, stop = LIST, 0, set(), [], 0, None, None
    while url:
        code, body = get(url)
        found = tiles(body) if code == 200 else []
        if pages == 0 and not found:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = tiles(body) if code == 200 else []
            if not found:
                die(f"{url}: " + (f"HTTP {code}" if code != 200 else "no vacancy tile — the board's markup changed, or it is empty") + ".")
        if not found:
            failed = f"{url}: " + (f"HTTP {code}" if code != 200 else "no vacancy tile")
            break
        pages += 1
        new = 0
        for t in found:
            if t is None:
                unread += 1
            elif t["id"] not in seen:
                seen.add(t["id"])
                out.append(t)
                new += 1
        if not new:
            failed = f"{url}: page {pages} brought nothing new — the pager loops"
            break
        m = NEXT.search(body)
        if not m:
            stop = "no next link — the end of the board"
            url = None
        elif pages >= a.pages:
            stop = f"--pages {a.pages}"
            url = None
        else:
            url = urllib.parse.urljoin(LIST, html.unescape(m.group(1)))
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) walked, {len(out)} distinct vacanc{'y' if len(out) == 1 else 'ies'}"
         + (f", **{unread} unreadable tile(s)**" if unread else "")
         + (f" — stopped on {stop}" if stop else "")
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ". The board states no total.")
    if failed or unread:
        if failed:
            note(f"**walk broken** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="publicjobs.ie (Ireland) — the public-service vacancies of its Oleeo job board, by its own Next page links.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the board's vacancies, page by page")
    s_.add_argument("--pages", type=int, default=10)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
