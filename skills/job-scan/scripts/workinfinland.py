#!/usr/bin/env python3
"""Work in Finland, «Open jobs» (`www.workinfinland.com`): the State's selection of Finnish jobs for
people who work in English, gathered from other boards. Issue #2133.

  workinfinland.py list [--limit N]

THE RULES, read 2026-12-10: `robots.txt` refuses preview addresses only; the terms name no robot,
allow non-commercial use and ask for the source to be named. 2 s between requests is ours.

THE ROUTE: `/api/jobs/?limit=&page=`, the address the page `/en/open-jobs/` fills itself from, plain
GET, no key. It states `totalJobs`; 100 a page is 13 requests for the whole list.

**The site owns no advert.** Each one lives on Työmarkkinatori, Jobly, The Hub or an employer's site:
`listed_on` names it, `url` leads there, and **this script never asks for that address**. The same
advert can therefore also come from the adapter of its source: never add the two counts. Some appear
twice here, once from each source, with two addresses: both are emitted, the sources differ.

**Jobly refuses robots in its terms** (`jobly.md`): its rows carry `open_by_hand: true`. The address is
for the user to open, never for a script or for a tab that Claude drives.

Two fields do not say what their name says:

- `expireDate` is often **the hour of the import plus one day** («2026-12-11T19:17:23.385Z» on all 52
  Jobly rows read on 2026-12-10, and on a few others). Such a stamp is not a closing date: `closes` is
  None and the run counts it. Read: a date no later than tomorrow whose milliseconds are not zero.
- `employer.city` is not always the place of work: in 3 of the 8 titles that name a town, the town
  differs («M365 Senior Specialist, Espoo» shows Helsinki). It leaves as `employer_city`.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import Open, day, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.workinfinland.com"
LIST = f"https://{HOST}/api/jobs/"
PAGE_SIZE = 100
MAX_PAGES = 100

# hosts whose own terms refuse robots: their address is the user's to open
BY_HAND = ("jobly.fi",)
IDS = (("jobly.fi", re.compile(r"-(\d+)$")), ("tyomarkkinatori.fi", re.compile(r"/vacancies/([0-9a-f-]{36})$")),
       ("thehub.fi", re.compile(r"/jobs/([0-9a-f]{24})$")))
STAMP = re.compile(r"\.(?!000Z)\d{3}Z$")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"(?:(?:\+|00)358[\s\-]?\(?0?\)?|0)[1-9]\d{0,2}(?:[\s\-]?\d){5,8}")

EXIT_PARTIAL, EXIT_REFUSED, EXIT_UNKNOWN = 6, 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "listed_on", "open_by_hand", "title", "employer", "employer_city",
        "closes", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_PARTIAL):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[workinfinland] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    if urllib.parse.urlsplit(url).netloc != HOST:
        die(f"{url}: not an address of {HOST}. The adverts live on other sites, which this script never asks.", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def address(page):
    return f"{LIST}?limit={PAGE_SIZE}&page={page}"


def read(code, body):
    """The answer as a dict, or None when it is not the list."""
    try:
        d = json.loads(body) if code == 200 else None
    except ValueError:
        return None
    return d if isinstance(d, dict) and isinstance(d.get("jobs"), list) and isinstance(d.get("totalJobs"), int) else None


def host_of(url):
    return re.sub(r"^www\.", "", (urllib.parse.urlsplit(url).hostname or "").lower())


def ident(url):
    """«jobly.fi:2816034»: the source's own number, else a fingerprint of the whole address."""
    host, path = host_of(url), urllib.parse.urlsplit(url).path.rstrip("/")
    for name, rx in IDS:
        m = rx.search(path) if host == name else None
        if m:
            return f"{host}:{m.group(1)}"
    return f"{host}:{hashlib.sha256(url.encode()).hexdigest()[:12]}"


def closing(v, today):
    """(closing day or None, True when the value is only the hour of the import plus one day)."""
    d = day(v)
    if d and STAMP.search(v) and d <= today + datetime.timedelta(days=1):
        return None, True
    return d.isoformat() if d else None, False


def scrub(s, where):
    """The text without an e-mail address or a telephone, and the names of what was struck."""
    s, took = re.sub(r"\s+", " ", s or "").strip(), []
    for rx, kind, mark in ((MAIL_RE, "e-mail", "[e-mail withheld]"), (PHONE_RE, "telephone", "[telephone withheld]")):
        s, n = rx.subn(mark, s)
        if n:
            took.append(f"{where}:{kind}")
    return s or None, took


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or today_utc()
    o = Open(today)
    seen, by, unread = set(), {}, []
    n = dict.fromkeys(("emitted", "stamp", "repeats", "broken", "struck", "read"), 0)
    total, last, page = None, 1, 1
    full = lambda: bool(a.limit) and n["emitted"] >= a.limit
    while page <= min(last, MAX_PAGES) and not full():
        code, body = get(address(page))
        d = read(code, body)
        if total is None:
            if d is None or (d["totalJobs"] and not d["jobs"]):
                die(f"{address(1)}: HTTP {code}, {len(body)} characters that are not the list -- a misreading, not an empty board.")
            total, last = d["totalJobs"], -(-d["totalJobs"] // PAGE_SIZE)
        if d is None or (not d["jobs"] and total):
            unread.append(page)
            note(f"{address(page)}: HTTP {code}, no advert of page {page} -- not read, named here")
            if code in (401, 403, 429):
                break
            page += 1
            continue
        page += 1
        for j in d["jobs"]:
            if full():
                break
            n["read"] += 1
            j = j if isinstance(j, dict) else {}
            e = j.get("employer") if isinstance(j.get("employer"), dict) else {}
            url = j.get("externalUrl") or ""
            title, took = scrub(j.get("title"), "title")
            if not title or not re.match(r"https?://[^/]+/", url):
                n["broken"] += 1
                continue
            key = ident(url)
            if key in seen:
                n["repeats"] += 1
                continue
            seen.add(key)
            closes, stamp = closing(j.get("expireDate"), today)
            n["stamp"] += stamp
            if not o.keep(closes):
                continue
            employer, more = scrub(e.get("name"), "employer")
            took = took + more
            host = host_of(url)
            rec = {"source": "workinfinland", "country": "FI", "ledger_id": f"workinfinland:{key}", "id": key, "url": url,
                   "listed_on": host, "title": title, "employer": employer, "employer_city": e.get("city") or None, "closes": closes}
            if host in BY_HAND:
                rec["open_by_hand"] = True
            if took:
                rec["withheld_fields"] = took
                n["struck"] += 1
            if withheld_a_contact(took):
                rec["contacts_withheld"] = True
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            n["emitted"] += 1
            by[host] = by.get(host, 0) + 1
    gap = total - n["read"]
    note(f"**{n['emitted']} emitted** from {n['read']} advert(s) read over {page - 1 - len(unread)} page(s); the site states {total}"
         + (f", {gap} more than read" if gap > 0 else f", {-gap} fewer than read" if gap < 0 else "") + ". "
         + "Where they live: " + (", ".join(f"{h} {c}" for h, c in sorted(by.items(), key=lambda x: (-x[1], x[0]))) or "none") + ". "
         + o.said() + f" {n['stamp']} carry the hour of the import instead of a closing date: `closes` is None. "
         f"{n['repeats']} repeat(s); {n['broken']} without a title or an address; {n['struck']} with a contact struck. {len(unread)} page(s) unread. "
         "None of these addresses was asked." + (f" Stopped by --limit {a.limit}, the rest was not asked." if full() else ""))
    if unread or n["broken"] or (gap > 0 and not full()):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Work in Finland: jobs in Finland for people who work in English, each with the board it lives on.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list, 100 adverts a page")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
