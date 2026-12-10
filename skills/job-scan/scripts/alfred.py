#!/usr/bin/env python3
"""Alfreð (`alfred.is`) — Iceland's national generalist board, a Next.js site read through its job sitemap and each job page's own data.

  alfred.py list [--limit N] [--max-age DAYS]

THE LIST IS ONE PAGE; THE SITEMAP NAMES EVERY JOB; EACH PAGE SAYS IF IT IS OPEN

The front page's `__NEXT_DATA__` carries the first 27 jobs and the board's
own count — `jobs.totalCount` 472, `totalPages` 18 on 2026-12-07 15:40 UTC
(the filter panel prints «Öll störf (472)»). Its other pages are not URLs:
`?page=2` serves page one again, and the client pages through `/api/*`, which
the rules refuse to everyone — never asked.

So the adapter reads the job sitemap the rules declare
(`sitemap-jobs.xml`, through `sitemap.xml`): 528 `/starf/<slug>` addresses
that day. Each job page's `__NEXT_DATA__` carries `initialJobData.job` —
id, title, employer (`brand`), addresses, `published`, `deadline` and the
board's own `expired` flag. **A job is emitted when the board does not hold
it expired and its own deadline is not past**; the others are counted and
named. With no deadline, the posting date decides (`--max-age`, 60 days, `_open.py`):
on 2026-12-10, 13 vacancies and 43 general applications had no deadline and were older.

THE WITNESS: the board's `totalCount` against the open jobs emitted — the
sitemap is wider than the live list (general applications, recently closed
jobs), and the difference is printed both ways.

THE RECORD: id, title, employer, places, job types, posting date, deadline,
the application link the board gives (`applyWeb`), and the description
with e-mails and numbers withheld (#1238/#1321, the date guard of #1609).
Every request goes through `_gated` (#1607). No `Crawl-delay` is written:
one request a second is ours.

Measured for #1456 (opened under #1373), 2026-12-07 15:36–15:50 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _open import Open, add_max_age
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact, is_date

HOST = "alfred.is"
BASE = "https://alfred.is"
SITEMAP = BASE + "/sitemap-jobs.xml"
NEXT_RE = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
JOB_RE = re.compile(r"<loc>\s*(https://alfred\.is/starf/[^<\s]+?)\s*</loc>")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the open
# jobs of the run of 2026-12-07 15:50 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[alfred] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml;q=0.9", "Accept-Language": "is,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def next_data(body):
    m = NEXT_RE.search(body or "")
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except ValueError:
        return None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(markup):
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", markup or "")
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def is_expired(v):
    return v is True or (isinstance(v, str) and v.strip().lower() == "true")


def record(url, j):
    brand = j.get("brand") if isinstance(j.get("brand"), dict) else {}
    description, took = scrub(text(j.get("bodyhtml") or j.get("description")))
    r = {
        "source": "alfred", "country": "IS", "ledger_id": f"alfred:{j.get('id')}", "id": str(j.get("id")),
        "url": url,
        "title": (j.get("title") or "").strip() or None,
        "employer": (brand.get("name") or "").strip() or None,
        "places": [a.get("formatted") for a in (j.get("addresses") or []) if isinstance(a, dict) and a.get("formatted")],
        # `jobTypes` is a list of names («Fullt starf», «Tímabundið») on 2026-12-07
        "job_types": [t if isinstance(t, str) else t.get("name") for t in (j.get("jobTypes") or [])
                      if (isinstance(t, str) and t) or (isinstance(t, dict) and t.get("name"))],
        # a standing general application («Almenn umsókn», slug `almenn-umsokn-<n>`, no deadline, some from
        # 2020: 45 of 528 on 2026-12-07) is not a vacancy. NOT `typeId`: 2 covers 316 entries that day,
        # general applications and vacancies alike — it is emitted raw, unread
        "kind": "general_application" if ((j.get("slug") or "").startswith("almenn-umsokn")
                                          or (j.get("title") or "").strip().lower() == "almenn umsókn") else "job",
        "type_id": j.get("typeId"),
        "posted": j.get("published"),
        "closes": (j.get("deadline") or "")[:10] or None,
        "apply_url": j.get("applyWeb") or None,
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, root = get(BASE + "/")
    d = next_data(root) if code == 200 else None
    jobs = (((d or {}).get("props") or {}).get("pageProps") or {}).get("jobs") or {}
    stated = jobs.get("totalCount") if isinstance(jobs.get("totalCount"), int) else None
    code, xml = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}")
    urls = list(dict.fromkeys(JOB_RE.findall(xml)))
    if not urls:
        die(f"{SITEMAP}: HTTP 200 and no /starf/ address — the sitemap changed shape.", EXIT_PARTIAL)
    today = dt.date.today().isoformat()
    rows, expired, past, missing, old = [], 0, 0, [], {"job": 0, "general_application": 0}
    keep = Open(today, max_age=getattr(a, "max_age", 60))
    for url in urls:
        code, body = get(url)
        if code in (404, 410):
            missing.append(url)
            continue
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        j = (((next_data(body) or {}).get("props") or {}).get("pageProps") or {}).get("initialJobData") or {}
        j = j.get("job") if isinstance(j.get("job"), dict) else None
        if not j or not j.get("id"):
            missing.append(url)
            continue
        if is_expired(j.get("expired")):
            expired += 1
            continue
        r = record(url, j)
        if r["closes"] and r["closes"] < today:
            past += 1
            continue
        if not keep.keep(r["closes"], r["posted"]):
            old[r["kind"]] += 1
            continue
        rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    vacancies = [r for r in rows if r["kind"] == "job"]
    general = len(rows) - len(vacancies)
    note(f"{len(urls)} job address(es) in the sitemap; {len(missing)} gone or without job data, {expired} held "
         f"expired by the board, {past} past their own deadline — **{len(rows)} open emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + f" — {len(vacancies)} vacancies, {general} standing general application(s) (`kind`).")
    note(f"no deadline and posted more than {keep.max_age} days ago, not emitted (`--max-age`): {old['job']} vacancies, "
         f"{old['general_application']} general application(s).")
    read = len(vacancies) + old["job"]      # what the board counts: its total knows no age
    if stated is None:
        note("the front page states no `totalCount` this run — no witness.")
    elif stated == read:
        note(f"{read} open vacancies, the board states {stated} — equal.")
    else:
        note(f"{read} open vacancies, the board states {stated} — {abs(stated - read)} "
             + ("short: the sitemap may lag the list" if stated > read else "more than it states: the list may hide some")
             + ".")
    if urls and len(missing) == len(urls):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Alfreð — the job sitemap, each job page's own data; open jobs emitted against the board's totalCount.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every open job named by the job sitemap")
    s.add_argument("--limit", type=int)
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
