#!/usr/bin/env python3
"""The Gambia Jobs (`www.thegambiajobs.com`, Gambia): a national board — government, NGO, UN and private-sector
vacancies — read over HTTP from its own list `/jobs` and the pages that list links. Issue #2714.

  thegambiajobs.py list [--limit N]

THE RULES (`robots.txt`, 200, 235 B, 2026-12-22): `*` allows `/` and refuses `/dashboard/`, `/admin/`, `/api/`,
`/auth/`, `/messages/`, `/onboarding/`; a sitemap is declared; no crawl delay. 2 s is ours. Claude-User.

THE TERMS (`/terms`, linked from `/`, «Last updated: January 2024», read 2026-12-22): «Prohibited Conduct» lists
«Scraping, harvesting, or collecting user data without consent», and the intellectual-property clause forbids
reproducing, distributing or deriving works without written permission. The first is about user data (the
`work24.md` reading); the second about copying, not reading (the Kalibrr reading). `no-clause`. This adapter reads
public job cards only, and emits no description.

THE ROUTE: a Next.js page. Its job cards travel in the page's own React Server Components payload
(`self.__next_f.push`), which this adapter decodes — rows by id, a `T` row by its declared length in bytes — and
walks from each `job-card` link through its lazy references. Each card gives its title (`h3`), a «Closed» badge when
the job is closed, the organisation, place, contract, «Posted <d Mon YYYY>» and the salary line. The list states
«N jobs found»; the pager links `/jobs?page=N`, walked lowest unread first. A closed job is counted and not emitted;
an open one posted more than 60 days ago is emitted and counted as likely stale. The run is whole only when the
distinct jobs read equal the stated count (exit 6 otherwise).

THE RECORD: the job page (also the id), title, organisation, place, contract, posted date, salary line.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.thegambiajobs.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 30
PUSH_RE = re.compile(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', re.S)
STATED_RE = re.compile(r">\s*(\d[\d,]*)\s*(?:<!-- -->\s*)?jobs? found\s*<")
PAGE_RE = re.compile(r'href="/jobs\?page=(\d+)"')
POSTED_RE = re.compile(r"^Posted (\d{1,2}) ([A-Z][a-z]{2,8})\.? (\d{4})$")
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                     "dec"), 1)}
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[thegambiajobs] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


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
    if parts.path != "/jobs" or not re.fullmatch(r"(?:page=[2-9]|page=[1-9]\d+)?", parts.query):
        die(f"{url}: only the list and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def flight_rows(page):
    """The page's React Server Components rows, by id: JSON rows parsed, `T` rows cut by their length in UTF-8 bytes."""
    data = "".join(json.loads(f'"{c}"') for c in PUSH_RE.findall(page))
    rows, i = {}, 0
    while i < len(data):
        m = re.compile(r"([0-9a-f]*):").match(data, i)
        if not m:
            j = data.find("\n", i)
            i = len(data) if j < 0 else j + 1
            continue
        rid, i = m.group(1), m.end()
        if data[i:i + 1] == "T":
            comma = data.find(",", i)
            left, k = int(data[i + 1:comma], 16), comma + 1
            while left > 0 and k < len(data):           # the length counts bytes: walk characters until it is spent
                left -= len(data[k].encode("utf-8"))
                k += 1
            rows[rid], i = data[comma + 1:k], k
            continue
        j = data.find("\n", i)
        j = len(data) if j < 0 else j
        body, i = data[i:j], j + 1
        if body[:1] in '[{"':
            try:
                rows[rid] = json.loads(body)
            except ValueError:
                pass
    return rows


def _texts(node, rows, out, cls, depth=0):
    if depth > 80:
        return
    if isinstance(node, str):
        m = re.fullmatch(r"\$L?([0-9a-f]+)", node)
        if m and m.group(1) in rows:
            _texts(rows[m.group(1)], rows, out, cls, depth + 1)
        elif not node.startswith("$") and node.strip():
            out.append((cls, node.strip()))
    elif isinstance(node, list):
        if len(node) == 4 and node[0] == "$" and isinstance(node[3], dict):
            _texts(node[3].get("children"), rows, out, f"{node[1]}.{node[3].get('className', '')}", depth + 1)
        else:
            for x in node:
                _texts(x, rows, out, cls, depth + 1)
    elif isinstance(node, dict):
        _texts(node.get("children"), rows, out, cls, depth + 1)


def cards(rows):
    """[(href, [(element.class, text), …])] for each job card, in the payload's order, each href once."""
    found, seen = [], set()

    def find(node, depth=0):
        if depth > 100:
            return
        if isinstance(node, list):
            if (len(node) == 4 and node[0] == "$" and isinstance(node[3], dict)
                    and str(node[3].get("href", "")).startswith("/jobs/")
                    and "job-card" in str(node[3].get("className", ""))):
                if node[3]["href"] not in seen:
                    seen.add(node[3]["href"])
                    out = []
                    _texts(node[3].get("children"), rows, out, "")
                    found.append((node[3]["href"], out))
                return
            for x in node:
                find(x, depth + 1)
        elif isinstance(node, dict):
            for v in node.values():
                find(v, depth + 1)
    for v in rows.values():
        find(v)
    return found


def posted(s):
    m = POSTED_RE.match(s)
    if not m or m.group(2)[:3].lower() not in MONTHS:
        return None
    try:
        return dt.date(int(m.group(3)), MONTHS[m.group(2)[:3].lower()], int(m.group(1))).isoformat()
    except ValueError:
        return None


def record(href, texts):
    """(record, closed) from one card; None when the card gives no title or no job path."""
    if not re.fullmatch(r"/jobs/[a-z0-9][a-z0-9-]*", href):
        return None
    title = next((t for c, t in texts if c.startswith("h3.")), None)
    if not title:
        return None

    def by(test):
        return next((t for c, t in texts if test(c.split(".", 1)[1].split() if "." in c else [])), None)
    closed = any(t == "Closed" for c, t in texts if c.startswith("span."))
    when = next((t for c, t in texts if t.startswith("Posted ")), None)
    url = BASE + href
    return {"source": "thegambiajobs", "country": "GM", "ledger_id": f"thegambiajobs:{href[6:]}", "id": url,
            "title": title, "employer": by(lambda k: "text-muted" in k and "font-medium" in k),
            "place": by(lambda k: k[:1] == ["truncate"] and any(x.startswith("max-w-") for x in k)),
            "contract": by(lambda k: k == ["truncate"]), "posted": posted(when) if when else None,
            "salary": by(lambda k: "font-bold" in k and "text-primary" in k), "url": url}, closed


def cmd_list(a):
    on = today()
    linked, read, stated, failed = {1}, set(), None, []
    seen, emitted, closed, stale, undated, bad = set(), 0, 0, 0, 0, 0
    while linked - read and len(read) < MAX_PAGES:
        n = min(linked - read)
        read.add(n)
        url = LIST if n == 1 else f"{LIST}?page={n}"
        code, page = request(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}", EXIT_PARTIAL)
            failed.append(f"page {n} ({code})")
            continue
        m = STATED_RE.search(page)
        if m and stated is None:
            stated = int(m.group(1).replace(",", ""))
        linked |= {int(x) for x in PAGE_RE.findall(page)}
        got = cards(flight_rows(page))
        if not got:
            if n == 1:
                size = f"{len(page):,}".replace(",", " ")
                die(f"{url}: HTTP 200, {size} characters, no job card in the page's payload — the page changed shape, "
                    "or the board has no job; INDETERMINATE, not a zero.", EXIT_PARTIAL)
            failed.append(f"page {n} (no job card)")
            continue
        for href, texts in got:
            r = record(href, texts)
            if r is None:
                bad += 1
                continue
            rec, is_closed = r
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if is_closed:
                closed += 1
                continue
            if not rec["posted"]:
                undated += 1
            elif (on - dt.date.fromisoformat(rec["posted"])).days > STALE_DAYS:
                stale += 1                          # emitted all the same, and said: the rule for weak boards
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
    left = sorted(linked - read)
    total = len(seen) + bad
    note(f"«{stated if stated is not None else '?'} jobs found» stated; {len(seen)} distinct read over {len(read)} "
         f"page(s): {closed} closed (not emitted), {emitted} emitted, of which {stale} posted more than {STALE_DAYS} "
         f"days ago (likely stale) and {undated} undated; {bad} card(s) that do not read")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if left:
        note(f"stopped at {MAX_PAGES} pages; linked and not read: {left[:5]}")
    if stated is None:
        note("the list stated no count: the run cannot be said whole")
    elif total != stated:
        note(f"read {total} against {stated} stated: the run is not whole")
    if failed or left or bad or stated is None or total != stated:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="The Gambia Jobs — the list and its pages. Issue #2714.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job on the list, closed ones counted and set aside")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
