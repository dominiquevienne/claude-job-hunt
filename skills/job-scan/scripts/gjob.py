#!/usr/bin/env python3
"""gjob.dk — Det Grønlandske Sundhedsvæsen (Greenland's public health service): its own list of
open posts. Every post is in Greenland.

  gjob.py jobs [--limit N]

THE LIST (#2495)

`gjob.dk/sog-job/` («Ledige stillinger», linked from the home page) is a Vue page. On load it
calls `GET /api/mindkey/getjoblistvacancies`, with no parameter; this call is named in its own
`/dist/scripts/app.bundle.js`. No login, key or token is involved. The answer is
`{"success": true, "message": null, "data": {"vacancies": [...]}}`. On 2026-12-19 at 13:13:01Z
it held 100 rows with 100 distinct ids, deadlines from 2026-12-20 to 2027-06-01, and none past.

THE ROUND HUNDRED

100 rows is a number a server might cap at. The page's own filter `?fieldsOfWork=SYGE/RAD`
answered 44 rows, exactly the 44 nurses of the unfiltered list, so no cap was seen. This script
does not assume there is none. When the unfiltered list holds `CAP` rows or more, it also asks
each field of work the page offers (`/api/mindkey/getjoblistfilters`, `fieldsOfWork`) and emits
the union by id. The run is partial if a field answers `CAP` rows or more, or if a vacancy
carries no field the page offers, because then the union cannot be shown to be whole.

EACH POST

The title, the profession (`vacancyTypeDescription`), the workplace (`location`, a hospital,
health centre or region), the publication date and the application deadline, and the teaser.
`url` is the page's own link for one post, `/sog-job/` + `linkQueryParam`
(`?page=details&VID=26-707`). `closes` is the deadline. A post whose deadline is before today
**in Nuuk** is not emitted. Nuuk is taken as UTC−2: Greenland's summer time (UTC−1) moves the
day's edge by one hour, and then only in summer. The emitted text is scrubbed of e-mails and
telephone numbers, and a scrub is declared. On 2026-12-19 no teaser held one.

The rules: `gjob.dk/robots.txt` answers 404 (no rules, for certain, 2026-12-19). No
`Crawl-delay`: 2 s are ours. Terms: the site links only «Cookies og privatlivspolitik», which
holds no clause on access, copying or automation.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "gjob.dk"
BASE = f"https://{HOST}"
LIST = f"{BASE}/sog-job/"
API = f"{BASE}/api/mindkey/getjoblistvacancies"
FILTERS = f"{BASE}/api/mindkey/getjoblistfilters"
CAP = 100
NUUK = datetime.timezone(datetime.timedelta(hours=-2))

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every post
# emitted. **SCOPE: every row of the unfiltered list, and at `CAP` rows or more the union of
# every field of work the page offers, less the posts whose deadline has passed.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gjob] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "application/json", "Accept-Language": "da,en;q=0.8"})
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


def day(s):
    """'2026-12-20T00:00:00' → '2026-12-20', or None."""
    m = re.match(r"\s*(\d{4})-(\d{2})-(\d{2})", str(s or ""))
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def record(v):
    """One vacancy → a record, or None when it has no id, no title or no readable deadline."""
    vid = str(v.get("id") or "").strip()
    title = scrub(v.get("title"))
    closes = day(v.get("endDate"))
    link = str(v.get("linkQueryParam") or "").strip()
    if not re.fullmatch(r"[\w-]+", vid) or not title or closes is None or not link.startswith("?"):
        return None
    place = scrub(v.get("location"))
    return declare({
        "source": "gjob", "country": "GL",
        "ledger_id": f"gjob:{vid}", "id": vid,
        "url": LIST + link,
        "title": title,
        "employer": "Det Grønlandske Sundhedsvæsen",
        "profession": scrub(v.get("vacancyTypeDescription")) or None,
        "location": f"{place}, Greenland" if place else "Greenland",
        "posted": day(v.get("startDate")),
        "closes": closes,
        "teaser": scrub(v.get("teaserText")) or None,
    })


def vacancies(get, url):
    """The `vacancies` list of one answer, or die partial on anything else."""
    code, body = get(url)
    if code != 200:
        die(f"{url}: HTTP {code}")
    try:
        data = json.loads(body)
    except ValueError:
        die(f"{url}: not JSON — the service changed; a misreading.", EXIT_PARTIAL)
    rows = (data.get("data") or {}).get("vacancies") if isinstance(data, dict) and data.get("success") is True \
        and isinstance(data.get("data"), dict) else None
    if not isinstance(rows, list):
        die(f"{url}: no `success: true` with a `vacancies` list — a misreading.", EXIT_PARTIAL)
    return rows


def fields_of_work(get):
    code, body = get(FILTERS)
    if code != 200:
        die(f"{FILTERS}: HTTP {code}")
    try:
        f = json.loads(body)["data"]["fieldsOfWork"]
        ids = [str(x["id"]) for x in f]
    except (ValueError, KeyError, TypeError):
        die(f"{FILTERS}: no `fieldsOfWork` — a misreading.", EXIT_PARTIAL)
    if not ids:
        die(f"{FILTERS}: an empty `fieldsOfWork` — a misreading.", EXIT_PARTIAL)
    return ids


def nuuk_today(now=None):
    """Nuuk's date, 'YYYY-MM-DD', for an aware `now` (default: this instant)."""
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(NUUK).date().isoformat()


def cmd_jobs(a, get=fetch, today=None):
    today = today or nuuk_today()
    rows = vacancies(get, API)
    if not rows:
        die(f"{API}: an empty list — a whole health service with no post is a misreading.", EXIT_PARTIAL)
    ids = [str(v.get("id") or "") for v in rows if isinstance(v, dict)]
    dup = len(ids) - len(set(ids))
    trouble = []
    if len(rows) >= CAP:
        fields = fields_of_work(get)
        known = set(fields)
        by_id = {str(v.get("id") or ""): v for v in rows if isinstance(v, dict)}
        for f in fields:
            sub = vacancies(get, f"{API}?{urllib.parse.urlencode({'fieldsOfWork': f})}")
            if len(sub) >= CAP:
                trouble.append(f"field {f} answered {len(sub)} row(s), at the cap")
            for v in sub:
                if isinstance(v, dict):
                    by_id.setdefault(str(v.get("id") or ""), v)
        orphans = [i for i, v in by_id.items() if not set(map(str, v.get("vacancyFieldOfWorkIds") or ())) & known]
        if orphans:
            trouble.append(f"{len(orphans)} post(s) carry no field the page offers")
        added = len(by_id) - len(set(ids))
        note(f"{len(rows)} row(s) unfiltered, at or over {CAP}: {len(fields)} field(s) of work asked, "
             f"{added} post(s) added by them.")
        rows = list(by_id.values()) + [v for v in rows if not isinstance(v, dict)]
    recs = [record(v) if isinstance(v, dict) else None for v in rows]
    unreadable = sum(1 for r in recs if r is None)
    past = sum(1 for r in recs if r and r["closes"] < today)
    emitted = 0
    for r in recs:
        if r is None or r["closes"] < today or (a.limit and emitted >= a.limit):
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} post(s) emitted. {len(recs)} read, {past} past their deadline (today {today} in Nuuk), "
         f"{unreadable} unreadable, {dup} duplicate id(s)." + "".join(f" {t}." for t in trouble))
    if unreadable or dup or trouble:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="gjob.dk: Greenland's health service, its open posts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every open post of Det Grønlandske Sundhedsvæsen")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
