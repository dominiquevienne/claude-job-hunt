#!/usr/bin/env python3
"""Taiwan Jobs (`job.taiwanjobs.gov.tw`, 台灣就業通) — Taiwan's public employment service, read through the JSON its own search page posts to: the 1 000 newest rows the service lets any search reach, **a declared sample the service, not we, bounds**.

  taiwanjobs.py list [--limit N] [--max-windows N]

THE RULES: `User-Agent: ZoomEye` `Disallow: /` — nothing else; our client reads under `*`.

THE PAGE: `/internet/index/job_search_list.aspx` (ASP.NET, about 3 minutes to answer on
2026-12-08) renders no row; its script `job_search_list.js` posts to
`ajax/job_search_listPage.ashx` the form `{startAt, pageSize: 20, getRow, sortField,
specialTag, qStamp}` — `qStamp` read in the page, the session cookie kept — and receives
`{totalRowsAll, rows}`. `getRow` is the page's own formula, (target page − pages shown) ×
20: the walk asks windows of 200 (a jump of ten pages), newest first (`TRANDATE_D`). The
window at `startAt` 0 brings 20 rows whatever it asks; from then on 100 and 200 are served
(2026-12-08 18:00 UTC) — so the walk advances by the rows it RECEIVED, and ends on an empty
window, a window with nothing new, or the cap. About 110 seconds a window.

THE CAP: `totalRowsAll` is 1 000 and a window at `startAt` 1 000 or 5 000 comes back
empty with `totalRowsAll` 0 (2026-12-08 17:40 UTC): any search reaches 1 000 rows, no more.
The figure is a cap, not the market — printed, never called coverage.

THE RECORD: id (`HIRE_ID`), address — **the page's own link**,
`jobQuery_result_statistic.ashx?jl=<JOB_LINK>`, never opened — title as the page builds
it (occupation, then the job name in brackets), **scrubbed of e-mail addresses and
telephone numbers** (the employer writes the occupation: «※請先電洽張督導 <number>» on 1
of 998 rows on 2026-12-08; `withheld_fields` and `contacts_withheld` say so), employer, `place` (city and district
only), positions, pay as printed (type, low–high), `posted` (`TRANDATE`). **`JOB_DETAIL`
(the description) and `APPLY_CD` (how to apply) never leave.** Requests go through
`_gated` (#1607); three seconds between requests.

Measured for #1810, 2026-12-08 17:25–17:45 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "job.taiwanjobs.gov.tw"
BASE = "https://job.taiwanjobs.gov.tw/internet/index/"
PAGE = BASE + "job_search_list.aspx"
DATA = BASE + "ajax/job_search_listPage.ashx"
LINK = BASE + "jobQuery_result_statistic.ashx?jl="
QSTAMP = (re.compile(r'id="[^"]*hidQStamp"[^>]*value="([^"]*)"'), re.compile(r'value="([^"]*)"[^>]*id="[^"]*hidQStamp"'))
WINDOW = 200
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# The bounds are the shared ASCII ones (#1812, found here: Python's `\w` holds every CJK
# character, so a `(?<![\w/])` bound let «張督導0912-…» through). The BODY is this adapter's, and
# was measured on the 998 titles of 2026-12-08: `/` is a date separator in Taiwan («2026/12/08»,
# the ROC calendar's «115/12/08», and «2026/12/08 13» which no whole-date test spares) and never a
# telephone's — with it in the body, 116 of the 117 matches were dates, and withholding them would
# declare a contact nobody filed (#1236). Without it: 1 match, the number.
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")  # no `/` in the body; no not_after (cd, 08.12: it re-opened «王先生-0912…»)
MAX_WINDOWS = 12

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[taiwanjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)
_OPENER = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, data=None):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA}
    if data is not None:
        headers.update({"X-Requested-With": "XMLHttpRequest",
                        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
        data = urllib.parse.urlencode(data).encode()
    try:
        with _OPENER.open(urllib.request.Request(wire_url(url), data=data, headers=headers), timeout=400) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def qstamp(body):
    for rx in QSTAMP:
        m = rx.search(body or "")
        if m:
            return m.group(1)
    return None


def text(v):
    v = re.sub(r"\s+", " ", str(v or "")).strip()
    return v or None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def record(row):
    occ, job = text(row.get("OCCU_DESC")), text(row.get("CJOB_NAME"))
    title = f"{occ}{text(row.get('STRACTIONMSG')) or ''}({job})" if occ and job else (occ or job)
    title, took = scrub(title)
    low, high = text(row.get("SALARY_L")), text(row.get("SALARY_U"))
    amount = "–".join(x for x in (low, high) if x)
    pay = " ".join(x for x in (text(row.get("SALARYTP")), amount) if x) or None
    place = " ".join(x for x in (text(row.get("CITYNAME")), text(row.get("ZIPNAME"))) if x) or None
    r = {
        "source": "taiwanjobs", "country": "TW", "ledger_id": f"taiwanjobs:{row['HIRE_ID']}", "id": str(row["HIRE_ID"]),
        "url": LINK + row["JOB_LINK"] if row.get("JOB_LINK") else None,
        "title": title,
        "employer": text(row.get("COMPNAME")),
        "place": place,
        "positions": text(row.get("AVAILREQNUM")),
        "pay": pay,
        "posted": (text(row.get("TRANDATE")) or "").replace("/", "-") or None,
    }
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = fetch(PAGE)
    if code != 200:
        die(f"{PAGE}: HTTP {code}")
    stamp = qstamp(body)
    if stamp is None:
        die(f"{PAGE}: HTTP 200 and no `hidQStamp` — the page changed shape.", EXIT_PARTIAL)
    kept, seen, total, windows, repeats, start = [], set(), None, 0, 0, 0
    while windows < a.max_windows:
        windows += 1
        code, body = fetch(DATA, {"startAt": start, "pageSize": 20, "getRow": WINDOW, "sortField": "TRANDATE_D",
                                  "specialTag": "", "qStamp": stamp})
        try:
            data = json.loads(body) if code == 200 else None
        except ValueError:
            data = None
        if not isinstance(data, dict) or not isinstance(data.get("rows"), list):
            die(f"{DATA}: HTTP {code}, no `rows` — the service changed shape or refused.", EXIT_PARTIAL if kept else EXIT_BROKEN)
        if total is None:
            total = data.get("totalRowsAll")
        start += len(data["rows"])
        new = 0
        for row in data["rows"]:
            if not isinstance(row, dict) or "HIRE_ID" not in row:
                continue
            if row["HIRE_ID"] in seen:
                repeats += 1
                continue
            seen.add(row["HIRE_ID"])
            kept.append(record(row))
            new += 1
        if not new or (isinstance(total, int) and len(seen) >= total):
            break
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the search service, {windows} window(s) of {WINDOW}: **{len(kept)} distinct row(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "") + ".")
    if isinstance(total, int):
        note(f"the service's `totalRowsAll` is {total} — **a cap on what any search reaches (1 000 on 2026-12-08), "
             "not the market**: A SAMPLE, the newest first.")
    else:
        note("the service gave no `totalRowsAll`" + (", so a zero here has no witness." if not kept else "."))
    if not kept and total == 0:
        note(stated_zero("the service's `totalRowsAll` is 0"))   # #2366


def main():
    p = argparse.ArgumentParser(description="Taiwan Jobs (Taiwan, public employment service) — the 1 000 newest rows its search reaches, a declared sample; no advert page, no description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest rows, 200 a window, up to the service's cap")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-windows", type=int, default=MAX_WINDOWS)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
