#!/usr/bin/env python3
"""Employment News / Rozgar Samachar — the weekly job journal of India's Ministry of Information
and Broadcasting (Publications Division): the «job highlights» its home page shows.

  employmentnews.py jobs [--limit N]

THE LIST (#2506)

`employmentnews.gov.in` is a React app. Its home page calls `GET /backend/api/home-api?lang=en`,
named in its own bundle (`/static/js/main.<hash>.js`, `K5("home-api?lang=")`). No login, key or
token is involved. One run makes ONE request. The answer is
`{"success": true, "jobHighlight": [...], "advertisement": [...], ...}`.

On 2026-12-19 at 14:32:53Z, `jobHighlight` held 7 rows. Each row gives the organisation, the
number of posts, the post or method of appointment and «last_date» («27 Dec 2026»). The
deadlines ran from 19 Dec 2026 to 07 Jan 2027.

**Each highlight becomes one record.** No highlight carries a link (`job_link: null`), so `url` is
the home page that shows them, and `ledger_id` is derived from organisation, post and deadline.
A highlight whose deadline is before today **in India (IST, UTC+5:30)** is not emitted.

WHAT IS NOT EMITTED

`advertisement` (40 rows on 2026-12-19) is a showcase of printed ads. Each is a title and an image
or PDF, with no date field. The 31 titles that name their issue run from October 2025 to November
2026, so the showcase cannot say which ads are still open. It is read and counted, never emitted.

The rules: `robots.txt` is `*` with an empty `Disallow` (2026-12-19). No `Crawl-delay`: 2 s are
ours. Terms: the copyright policy (a text in the site's own bundle) permits «limited
reproduction of material for personal and non-commercial use … provided that the source is
clearly acknowledged», and the hyperlinking policy needs no permission to link. No clause names
automation (`personal-use`). Every record names its source.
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "employmentnews.gov.in"
BASE = f"https://{HOST}"
HOME = f"{BASE}/"
API = f"{BASE}/backend/api/home-api?lang=en"
SOURCE_NAME = "Employment News (Publications Division, Ministry of Information and Broadcasting)"
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every highlight
# emitted. **SCOPE: the `jobHighlight` rows of the home page's own answer, less those past their
# deadline; the advertisement showcase is counted, never emitted.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[employmentnews] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/json", "Accept-Language": "en-IN,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                       "dec"), 1)}


def day(s):
    """'27 Dec 2026' → '2026-12-27', or None. The month is mapped here, never by `%b`, which
    follows the machine's locale."""
    m = re.fullmatch(r"\s*(\d{1,2})\s+([A-Za-z]{3})[A-Za-z]*\.?\s+(\d{4})\s*", str(s or ""))
    if not m or m.group(2).lower() not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    except ValueError:
        return None


def record(j):
    """One `jobHighlight` row → a record, or None when it has no organisation, no post or no
    readable deadline."""
    org = scrub(j.get("organisation"))
    post = scrub(j.get("method_of_appointment"))
    closes = day(j.get("last_date"))
    if not org or not post or closes is None:
        return None
    try:
        posts = int(str(j.get("post")).strip())
    except (TypeError, ValueError):
        posts = None
    key = hashlib.sha1(f"{org}\x1f{post}\x1f{closes}".encode("utf-8")).hexdigest()[:16]
    return declare({
        "source": "employmentnews", "country": "IN",
        "ledger_id": f"employmentnews:{key}", "id": key,
        "url": HOME,
        "title": post,
        "employer": org,
        "posts": posts,
        "closes": closes,
        "published_by": SOURCE_NAME,
    })


def india_today(now=None):
    """India's date, 'YYYY-MM-DD', for an aware `now` (default: this instant)."""
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(IST).date().isoformat()


def cmd_jobs(a, get=fetch, today=None):
    today = today or india_today()
    code, body = get(API)
    if code != 200:
        die(f"{API}: HTTP {code}")
    try:
        data = json.loads(body)
    except ValueError:
        die(f"{API}: not JSON — the service changed; a misreading.", EXIT_PARTIAL)
    rows = data.get("jobHighlight") if isinstance(data, dict) and data.get("success") is True else None
    if not isinstance(rows, list) or not rows:
        die(f"{API}: no `success: true` with a non-empty `jobHighlight` — a misreading, not an empty week.",
            EXIT_PARTIAL)
    ads = data.get("advertisement")
    recs = [record(j) if isinstance(j, dict) else None for j in rows]
    unreadable = sum(1 for r in recs if r is None)
    past = sum(1 for r in recs if r and r["closes"] < today)
    emitted, seen, dup = 0, set(), 0
    for r in recs:
        if r is None or r["closes"] < today:
            continue
        if r["id"] in seen:
            dup += 1
            continue
        seen.add(r["id"])
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} highlight(s) emitted. {len(rows)} read, {past} past their deadline (today {today} in India), "
         f"{unreadable} unreadable, {dup} repeated. "
         f"{len(ads) if isinstance(ads, list) else 0} showcase advertisement(s) counted, not emitted (undated).")
    if unreadable:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Employment News (India): the job highlights of the ministry's weekly.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every job highlight still before its deadline")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
