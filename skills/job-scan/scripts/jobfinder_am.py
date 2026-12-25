#!/usr/bin/env python3
"""Armenia, JobFinder.am (`www.jobfinder.am`) — its server-rendered list of vacancies, with each card's deadline (#2843).

  jobfinder_am.py list [--pages N] [--limit N]

THE ROUTE: `/en/jobs?page=N`, 20 cards a page, to the pager's last page (8 on 2026-12-23). The site states no count:
a run says how many cards it read on how many pages, and which bound stopped it.

THE RECORD (the card only — no job page is opened): id and address (`/en/jobs/<slug>/<id>`), title (as the employer
wrote it, often in Armenian), employer, schedule («Full Time», «Contract»), deadline (`dd/mm/yyyy` → ISO), place as
printed («Kotayk / Abovyan»), and country AM when the region is one of Armenia's (a card in «Russia / Moscow» is kept
with no country).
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "deadline"), "sweep": ("list",)}

HOST = "www.jobfinder.am"
LIST = f"https://{HOST}/en/jobs"
REGIONS = {"Yerevan", "Aragatsotn", "Ararat", "Armavir", "Gegharkunik", "Kotayk", "Lori", "Shirak", "Syunik",
           "Tavush", "Vayots Dzor", "Armenia"}
_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobfinder-am] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def is_list(url):
    return url == LIST or re.fullmatch(re.escape(LIST) + r"\?page=([2-9]|[1-9]\d{1,3})", url) is not None


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the vacancy list — never sent", EXIT_REFUSED)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def day_of(s):
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", (s or "").strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def last_page(body):
    got = [int(n) for n in re.findall(r"/en/jobs\?page=(\d{1,4})\"", body or "")]
    return max(got) if got else None


CARD = re.compile(r'<div class="job-company-position desktop">\s*<a href="https://www\.jobfinder\.am/en/jobs/([^/"]{1,300})/(\d{1,9})"\s+'
                  r'class="j-position">(.*?)</a>', re.S)


def cards(body):
    """`[(id, record or None)]` in page order."""
    out = []
    starts = list(CARD.finditer(body or ""))
    for i, m in enumerate(starts):
        blk = body[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(body)]
        slug, ident, title = m.group(1), m.group(2), text(m.group(3))
        employer = text((re.search(r'<div class="j-company mt-2">(.*?)</div>', blk, re.S) or [0, ""])[1])
        deadline = day_of((re.search(r'<span class="j-date">([^<]*)</span>', blk) or [0, ""])[1])
        if not (title and employer and deadline):
            out.append((ident, None))
            continue
        spans = [text(s) for s in re.findall(r"<span>(.*?)</span>",
                                             (re.search(r'<div class="j-location mt-2">(.*?)</div>', blk, re.S) or [0, ""])[1], re.S)]
        spans = [s for s in spans if s]
        out.append((ident, {
            "source": "jobfinder-am", "ledger_id": f"jobfinder-am:{ident}", "id": ident,
            "url": f"https://{HOST}/en/jobs/{slug}/{ident}", "title": title, "employer": employer,
            "schedule": text((re.search(r'<div class="j-schedule[^"]*">(.*?)</div>', blk, re.S) or [0, ""])[1]),
            "deadline": deadline, "place": " / ".join(spans) or None,
            "country": "AM" if spans and spans[0] in REGIONS else None,
        }))
    return out


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, broken, why, last, n = [], set(), 0, None, None, 0
    while True:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        got = cards(body)
        if not got and "job_item" not in body:
            die(f"{url}: HTTP 200 and no vacancy card — the page changed.")
        last = max([x for x in (last, last_page(body), n) if x is not None]) if (last or last_page(body)) else None  # the current page is not linked
        for ident, r in got:
            if ident in seen:
                continue
            seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if not got or last is None or n >= last:
            why = "the end of the list"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} vacancy(ies) read on {n} page(s), stopped at {why}; the pager's last page was "
         f"{last if last is not None else 'not shown'}, and the site states no count"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title, employer or deadline).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Armenia, JobFinder.am: the vacancy list with deadlines.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, to the pager's last")
    s_.add_argument("--pages", type=int, default=30, help="stop after this many pages (default 30)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
