#!/usr/bin/env python3
"""Wadhefa (`www.wadhefa.com`, «وظيفة.كوم», Saudi Arabia) — the site's own job list, read in ONE request. Issue #1900.

  wadhefa.py jobs [--limit N]

ONE PAGE IS THE WHOLE LIST

`/jobfind.php` (2026-12-09 13:42:05Z, 86 782 B) lists 29 rows, ids 90275–90315, with no pager
and no stated count: each row is the date added (`DD/MM/YYYY`), the title linking
`/details/job/<id>/search/`, the employer (a link to `/details/company/<id>/`, or «بيانات
مخفية» when the employer is hidden) and the place. The rules carry `crawl-delay: 30`; one read
a run keeps it trivially, and **no advert page is opened** — at 30 s each, a sweep that opened
them would cost 30 s an advert for fields (job type, salary) the list does not need.

NO CLOSING DATE IS WRITTEN ANYWHERE

Neither the list nor the advert read (`/details/job/90314/`, 13:42:55Z: no JobPosting) writes
when an offer closes. Records carry `closes: null`. **The repository's convention for an adapter
with no closing date applies** (`employment_kg.py`, `punajuaj.py`, `zzzcg.py`): `--max-age`, 60
days by default, strict — a row added more than 60 days ago is not emitted, and the run says how
many the window set aside (the pilot, 2026-12-09). A row whose date cannot be read is kept and
counted, as `zzzcg.py` does.

NEVER EMITTED

Anything but the four cells of the row: the advert's description, requirements and the
application channel are not read at all.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.wadhefa.com"
LIST = f"https://{HOST}/jobfind.php"
ROW = re.compile(
    r'(?s)<tr[^>]*>\s*<td[^>]*>\s*(?:&nbsp;)?\s*<input type="checkbox" name="job_id\[\]" value="(\d+)"[^>]*>\s*</td>'
    r'\s*<td[^>]*>\s*(\d{2})/(\d{2})/(\d{4})\s*</td>'
    r'\s*<td[^>]*>.*?<a href="https://www\.wadhefa\.com/details/job/(\d+)/search/"[^>]*>(.*?)</a>\s*</td>'
    r'\s*<td[^>]*>(.*?)</td>'
    r'\s*<td[^>]*>(.*?)</td>\s*</tr>')
ROW_START = re.compile(r'name="job_id\[\]" value="\d+"')
COMPANY = re.compile(r'<a href="https://www\.wadhefa\.com/details/company/\d+/[^"]*"[^>]*>(.*?)</a>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
MAX_AGE = 60
# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "posted", "closes", "employer", "location")
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working — measured LIVE on 2026-12-09 (see the card).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[wadhefa] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=30.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def rows(page):
    """`(records, unread)` — every checkbox row is counted, so a row the pattern misses is named."""
    out = []
    for m in ROW.finditer(page):
        jid, dd, mm, yyyy, link_id, title, company, place = m.groups()
        if jid != link_id or not text(title):
            continue
        try:
            posted = datetime.date(int(yyyy), int(mm), int(dd)).isoformat()
        except ValueError:
            posted = None
        c = COMPANY.search(company)
        out.append({"source": "wadhefa", "country": "SA", "ledger_id": f"wadhefa:{jid}", "id": jid,
                    "url": f"https://{HOST}/details/job/{jid}/", "title": text(title), "posted": posted,
                    "closes": None, "employer": (text(c.group(1)) or None) if c else None,
                    "location": text(place) or None})
    return out, len(ROW_START.findall(page)) - len(out)


def cmd_jobs(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    code, page = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL)
    got, unread = rows(page)
    if not got:
        die(f"{LIST}: no job row — the list changed; a misreading, not an empty board.", EXIT_PARTIAL)
    seen = {}
    for r in got:
        seen.setdefault(r["id"], r)
    old = [r for r in seen.values() if r["posted"] and (today - datetime.date.fromisoformat(r["posted"])).days > a.max_age]
    undated = sum(1 for r in seen.values() if not r["posted"])
    kept = [r for r in seen.values() if r not in old]
    for r in kept[: a.limit or None]:
        print(json.dumps({k: r.get(k) for k in KEEP}, ensure_ascii=False))
    hidden = sum(1 for r in kept if not r["employer"])
    note(f"the list carries {len(got) + unread} row(s): {len(seen)} distinct, {unread} unreadable; **{len(kept)} emitted** "
         f"(added at most {a.max_age} day(s) ago), {len(old)} older set aside by the window, {undated} with no readable "
         f"date kept; {hidden} emitted with the employer hidden by the site. The list states no total and the site "
         "writes no closing date. One request, `crawl-delay: 30` kept; no advert opened.")
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Wadhefa's jobs (Saudi Arabia), from the site's own list, in one request.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every row of the site's job list")
    j.add_argument("--limit", type=int)
    j.add_argument("--max-age", type=int, default=MAX_AGE, help=f"emit only rows added at most this many days ago (default {MAX_AGE}); the site writes no closing date")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
