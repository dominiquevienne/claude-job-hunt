#!/usr/bin/env python3
"""Government of Dominica Web Portal — Vacancies (`dominica.gov.dm/vacancies`, Dominica): the
public service's vacancies whose own `Expires` date has not passed.

  govdominica.py jobs [--limit N]

THE LIST

`/vacancies` is a Joomla category rendered server-side as a table — Title, Published,
Expires — one row per vacancy (`<tr class="cat-list-row…">`). On 2026-12-08: 4 rows,
published 03–04.12.2026, expiring 15.01 and 18.01.2027. On 2026-09-21 the same page stated
«There are no vacancies to display at the moment because their respective deadlines have all
expired»: **the portal hides expired vacancies itself**, and the `Expires` column states each
deadline; a row past it is still never emitted. A page that renders the table with no row is
the portal's zero, said as such; a page without the table is a misreading.

ONE REQUEST A RUN

The rules (2026-12-08) declare `Crawl-delay: 30` and refuse nothing on `/vacancies`. The list
is one page (no pager on 2026-12-08); a pager link, if one appears, is reported, not followed,
so a run never asks more than the page it reads. `Pace` honours the delay all the same.

EACH VACANCY

The title, the address (`/vacancies/<slug>`), the publication date and the deadline. The
vacancy's page is not read; its text is the ministry's, and the list carries no contact.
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

HOST = "dominica.gov.dm"
LIST = f"https://{HOST}/vacancies"
ROW = re.compile(r'(?s)<tr class="cat-list-row\d"\s*>(.*?)</tr>')
TITLE = re.compile(r'(?s)<td[^>]*class="list-title"[^>]*>\s*<a href="(/vacancies/[^"#?]+)">(.*?)</a>')
PUBLISHED = re.compile(r'(?s)<td headers="categorylist_header_date" class="list-date[^"]*">(.*?)</td>')
EXPIRES = re.compile(r'(?s)<td headers="categorylist_header_date_expires" class="list-date[^"]*">(.*?)</td>')
TABLE = re.compile(r'categorylist_header_date_expires|There are no vacancies to display')
PAGER = re.compile(r'href="(/vacancies\?[^"]*(?:start|limitstart)=\d+[^"]*)"')
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug",
                                      "sep", "oct", "nov", "dec"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #753: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# vacancy emitted. **SCOPE: the rows whose own `Expires` is today or later.** The portal's zero
# («There are no vacancies…») is a run that held.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[govdominica] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def day(s):
    m = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3})[a-z]* (\d{4})", text(s))
    if not m or m.group(2).lower() not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    except ValueError:
        return None


def rows(page):
    """[(slug or None, record or None)] in the table's order."""
    out = []
    for body in ROW.findall(page):
        t = TITLE.search(body)
        if not t or not text(t.group(2)):
            out.append((None, None))
            continue
        path = t.group(1)
        p, e = PUBLISHED.search(body), EXPIRES.search(body)
        out.append((path, {
            "source": "govdominica", "country": "DM",
            "ledger_id": f"govdominica:{path.rsplit('/', 1)[1]}", "id": path.rsplit("/", 1)[1],
            "url": f"https://{HOST}{path}",
            "title": text(t.group(2)),
            "employer": "Government of Dominica",
            "posted": day(p.group(1)) if p else None,
            "closes": day(e.group(1)) if e else None,
        }))
    return out


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    code, page = get(LIST)
    if code != 200:
        die(f"{LIST}: " + (f"HTTP {code}" if code else f"no answer ({page})"))
    if not TABLE.search(page):
        die(f"{LIST}: neither the vacancies table nor the portal's own «no vacancies» — the page "
            f"changed; a misreading, not an empty board.", EXIT_PARTIAL)
    got = rows(page)
    emitted = expired = undated = bad = 0
    for _, rec in got:
        if rec is None:
            bad += 1
            continue
        if rec["closes"] is None:
            undated += 1
            continue
        if rec["closes"] < today:
            expired += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    pager = sorted(set(PAGER.findall(page)))
    # `checked_run.py` takes a zero for the board's state only with the number of adverts read beside it
    head = "0 open today (the portal's zero)" if not got else f"0 open today among the {expired} read" if expired and not emitted else f"{emitted} open vacanc{'y' if emitted == 1 else 'ies'} emitted"
    note(f"{head}. {len(got)} row(s) in the table: {expired} past their own `Expires`, {undated} without "
         f"a readable one (not emitted), {bad} unreadable"
         + (f". **The page links {len(pager)} more page(s), not read: {', '.join(pager)}**" if pager else "")
         + ".")
    if bad or pager:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Government of Dominica's open vacancies, from its portal's own table.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the vacancies whose Expires date is today or later")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
