#!/usr/bin/env python3
"""Government of Belize Job Opportunities — the public service's vacancies on the NeoPeople platform, read on its own table.

  gob_belize.py list [--limit N]

THE TABLE IS THE LIST; IT COUNTS OPENINGS, NOT POSTINGS

`https://gobjobs.neopeople.bz/` (where the former `jobs.publicservice.gov.bz`
redirects) serves one table: job title, ministry, department, location(s)
with their openings, total openings, work type, closing date, and a «View»
link `apply.php?id=<n>&ftoken=<hash>`. Measured 2026-12-07 13:50 UTC: five
postings (ids 40–44), seven openings in all, no pagination. The filter form
(department, work type, location) posts to `home.php` and is never used:
the unfiltered table is the list.

**NO COUNT OF POSTINGS IS STATED**: each row prints its own openings
(«2 total openings»). The witness is internal and named: rows read, distinct
posting ids emitted, and the openings summed — a posting with two openings
is one record carrying `openings: 2`, never two records.

THE RECORD: the posting id, title, ministry, department, the places with
their openings («Orange Walk» 1, «Toledo» 1), total openings, work type
(«Established»), the closing date («15-Dec-2026» → ISO), and the «View»
link as the board writes it. The detail page is never fetched: the table
carries everything, and contacts are never read. No `robots.txt` (404,
absent, certain). **The newer address a search engine gives,
`gob.neopeople.bz`, refuses everyone in writing (`Disallow: /`)** — never
read; if the board moves there the redirect guard refuses it (#1605).

Measured for #1533 (opened under #1372), 2026-12-07 13:48–13:55 UTC.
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
from _zero import empty_first_page
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607

HOST = "gobjobs.neopeople.bz"
BASE = "https://gobjobs.neopeople.bz/"
ROW_RE = re.compile(r"<tr>(.*?)</tr>", re.S)
LINK_RE = re.compile(r'href="(apply\.php\?id=(\d+)[^"]*)"')
PLACE_RE = re.compile(r'<span class="location-name">(.*?)</span>\s*<span class="opening-count">\s*(\d+)\s*openings?', re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the five
# rows of 2026-12-07 13:52 UTC (`employer` is the ministry, as the table writes it).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


REFUSED = {"board": "gob-belize-neopeople", "host": "gobjobs.neopeople.bz", "by": "terms", "clause": "§ 3 (4)",
           "says": "you will not access the Site through automated or non-human means, whether through a bot, script or "
                   "otherwise",
           "at": "https://gobjobs.neopeople.bz/termsofuse.php", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gob_belize] {msg}", file=sys.stderr)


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
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "en"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def iso(d):
    try:
        return dt.datetime.strptime((d or "").strip(), "%d-%b-%Y").date().isoformat()
    except ValueError:
        return None


def rows_of(body):
    out = []
    for tr in ROW_RE.findall(body or ""):
        link = LINK_RE.search(tr)
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if not link or len(tds) < 6:
            continue
        ministry = re.search(r'<div class="text-muted small">(.*?)</div>', tds[1], re.S)
        dept = re.search(r'<div class="fw-bold"[^>]*>(.*?)</div>', tds[1], re.S)
        total = re.search(r'<div class="total-openings">\s*(\d+)', tds[3])
        ident = link.group(2)
        out.append({
            "source": "gob_belize", "country": "BZ", "ledger_id": f"gob_belize:{ident}", "id": ident,
            "url": urllib.parse.urljoin(BASE, htmlmod.unescape(link.group(1))),
            "title": text(tds[0]),
            "employer": text(ministry.group(1)) if ministry else None,
            "department": text(dept.group(1)) if dept else None,
            "places": [{"place": text(p), "openings": int(n)} for p, n in PLACE_RE.findall(tds[2])],
            "openings": int(total.group(1)) if total else None,
            "work_type": text(tds[4]),
            "closes": iso(text(tds[5])),
        })
    return out


def cmd_list(a):
    code, body = get(BASE)
    if code != 200:
        die(f"{BASE}: HTTP {code}")
    found = rows_of(body)
    if not found:
        if "Job Title" in body:
            note(empty_first_page("gob_belize", "", "posting", where=BASE))
            return
        die(f"{BASE}: HTTP 200 and no job table — the page changed shape.", EXIT_PARTIAL)
    rows, seen = [], set()
    for r in found:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    openings = sum(r["openings"] or 0 for r in rows)
    note(f"no count of postings is stated: {len(found)} row(s) read, **{len(rows)} distinct posting id(s) emitted**, "
         f"{openings} opening(s) between them"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    unsplit = [r["id"] for r in rows if r["openings"] is not None and r["places"]
               and sum(p["openings"] for p in r["places"]) != r["openings"]]
    if unsplit:
        note(f"posting(s) whose places do not add up to their total openings: {', '.join(unsplit)}.")


def main():
    p = argparse.ArgumentParser(description="Government of Belize on NeoPeople — the unfiltered table of gobjobs.neopeople.bz; postings counted against their openings.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every posting in the table")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
