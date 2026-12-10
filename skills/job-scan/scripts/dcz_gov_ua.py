#!/usr/bin/env python3
"""Державна служба зайнятості (`www.dcz.gov.ua`) — Ukraine's State Employment Service, read through the vacancy list it publishes itself as open data on `data.gov.ua`.

  dcz_gov_ua.py list [--limit N]

THE SITE'S OWN ROUTE IS GATED; THE PUBLISHED DATASET IS NOT

`www.dcz.gov.ua` is an Angular application; its vacancy API
(`dczworknowbot.dcz.gov.ua:334/api/vac`, read in its own bundle) is opened
only through a session obtained by a client-side **proof of work** — an
anti-automation gate, and we never defeat one. The same bundle links the
service's organisation on the national open-data portal, and its dataset
«6. Перелік актуальних вакансій станом на дату» (list of current vacancies at
a date, `data.gov.ua/dataset/0000000`) carries, beside monthly spreadsheets
since 2018, a series of full XML dumps `dczvac<YYYYMMDDhhmmss…>.xml`. The
adapter reads the dataset page, takes the dump with the latest stamp, and
reads it: on 2026-12-07 the latest was **2026-11-13 10:08**, 117 MB,
33 324 `<job>`. `data.gov.ua`'s rules leave both paths open to `*`.

THE WITNESS: the `<job>` elements in the dump against the distinct ids
read; **the dump's date is printed with its age in days** — the dataset is
a snapshot, not the live list, and a run says how old it is.

THE RECORD, FROM `<job>`: the id, the vacancy's address on `www.dcz.gov.ua`,
the profession (`name`), the region, the salary as written, the registration
date (`pubdate`, «05.03.2024» → ISO), the job type, and **the employment
centre that registered it** (`company` is the centre's branch, «1405,
Миколаївська філія …», not the employer — the employer is not published, so
the field is `centre`, never `employer`). `expire` repeats `pubdate` on
every job of the 2026-11-13 dump and is not kept. **`phone` (on 33 323
jobs), `email` and the free-text `description` are never emitted** — they
carry contacts. Requests go through `_gated` (#1607).

NO AGE LIMIT HERE (#2169): a vacancy with no closing date stops at 60 days on
the other boards. This public service states in writing that the list is the
one of current vacancies at the dump's date, so all are emitted, and the run
says how many are older than 60 days (27 545 of 33 324 on 2026-12-10).

Measured for #1488 (opened under #1386), 2026-12-07 23:00–23:15 UTC.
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

from _open import Open, today_utc
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "data.gov.ua"
DATASET = "https://data.gov.ua/dataset/0000000"
TITLE = "Перелік актуальних вакансій станом на дату"      # the dataset's own title, read 2026-12-07
DUMP_RE = re.compile(r'href="(https://data\.gov\.ua/dataset/[^"]*/download/dczvac(\d{14})[^"]*\.xml)"')
JOB_RE = re.compile(r'<job id="(\d+)">(.*?)</job>', re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the jobs of the
# 2026-11-13 dump, read 2026-12-07 23:15 UTC. No `employer`: the dump does not publish one.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "region", "centre"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dcz_gov_ua] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html, application/xml", "Accept-Language": "uk,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=300) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def field(block, tag):
    m = re.search(r"<%s>(.*?)</%s>" % (tag, tag), block, re.S)
    if not m:
        return None
    v = re.sub(r"^\s*<?!\[CDATA\[|\]\]>?\s*$", "", m.group(1).strip())
    return re.sub(r"\s+", " ", htmlmod.unescape(v)).strip() or None


def iso(d):
    m = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", d or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def jobs(xml):
    out = []
    for ident, block in JOB_RE.findall(xml or ""):
        out.append({
            "source": "dcz_gov_ua", "country": "UA", "ledger_id": f"dcz_gov_ua:{ident}", "id": ident,
            "url": field(block, "link"),
            "title": field(block, "name"),
            "region": field(block, "region"),
            "salary": field(block, "salary"),
            "centre": field(block, "company"),
            "job_type": field(block, "jobtype"),
            "posted": iso(field(block, "pubdate")),
        })
    return out


def latest_dump(page):
    found = DUMP_RE.findall(page or "")
    if not found:
        return None, None
    url, stamp = max(found, key=lambda x: x[1])
    return url, dt.datetime.strptime(stamp, "%Y%m%d%H%M%S")


def cmd_list(a):
    code, page = get(DATASET)
    if code != 200:
        die(f"{DATASET}: HTTP {code}")
    url, when = latest_dump(page)
    if not url:
        die(f"{DATASET}: HTTP 200 and no `dczvac…xml` dump linked — the dataset changed shape.", EXIT_PARTIAL)
    code, xml = get(url)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL)
    raw = len(re.findall(r"<job id=", xml))
    rows, seen = [], set()
    for j in jobs(xml):
        if j["id"] in seen:
            continue
        seen.add(j["id"])
        rows.append(j)
    if not rows:
        die(f"{url}: HTTP 200 and no `<job>` read — the dump changed shape.", EXIT_PARTIAL)
    opened = Open(today_utc(), max_age=getattr(a, "max_age", 0))
    out = [r for r in rows if opened.keep(None, r["posted"])]
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    age = (dt.datetime.now(dt.timezone.utc).date() - when.date()).days
    note(f"the State Employment Service's dump of {when:%Y-%m-%d %H:%M}, **{age} day(s) old** — a snapshot, not the live list; "
         f"**{len(out)} emitted of {len(rows)} distinct vacanc(ies)**" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    note(opened.said())
    aged = Open(today_utc())
    for r in rows:
        aged.keep(None, r["posted"])
    note(f"{aged.old} of the {len(rows)} were registered more than {aged.max_age} days ago; the service titles its dataset «{TITLE}» "
         "(list of CURRENT vacancies at a date), so no age limit applies by default — `posted` is on every row, `--max-age` sets one.")
    note(f"{raw} <job> in the dump, {len(rows)} distinct ids — " + ("equal." if raw == len(rows) else f"{raw - len(rows)} repeated."))


def main():
    p = argparse.ArgumentParser(description="Державна служба зайнятості — the latest vacancy dump it publishes on data.gov.ua; the site's own API sits behind a proof-of-work gate and is not used.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy in the latest published dump")
    s.add_argument("--limit", type=int)
    s.add_argument("--max-age", type=int, default=0, help="leave out the vacancies registered more than this many days ago (default 0: no limit, see #2169)")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
