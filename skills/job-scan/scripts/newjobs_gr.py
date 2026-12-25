#!/usr/bin/env python3
"""Greece, Newjobs (`www.newjobs.gr`, a general board on Workable's job-board app) — its jobs by the page's own token
chain (#2247).

  newjobs_gr.py list [--pages N] [--limit N]

OFF BY DEFAULT: the terms (§ 10) bind users not to apply «any form of software or scripts» to the site. Read as a
refusal (owner, Q48); nothing is sent, not even for the rules, until the user writes
`boards.newjobs-gr.terms_acknowledged: true` in their own config.

THE ROUTE (measured 2026-12-23, 16:41:18–16:41:53Z): `/` carries `window.jobBoard.initialState["api/v1/jobs"]` —
`totalSize` (9 115 that day), the first jobs and a `nextPageToken`. The page's own script asks the next page as a
GET of `/api/v1/jobs?pageToken=<token>` (20 jobs and the next token); this tool sends the same GET. `robots.txt`
refuses `/search*?*` and `/search`, never `/api/`; no search is ever asked. The walk stops at `--pages` (default
25; 0 = to the end of the chain) — the bound is said against `totalSize` on every run — or when the site gives no further token.

THE RECORD: id, address (`/view/…`, never opened), title, employer, place, country (GR when the site says Greece),
posted and updated day, employment type, workplace, featured. Descriptions are never emitted (an employer's
description can carry personal links); the job object carries no contact field.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "www.newjobs.gr"
ROOT = f"https://{HOST}/"
API = f"https://{HOST}/api/v1/jobs"
PAGES = 25

REFUSED = {"board": "newjobs-gr", "host": "www.newjobs.gr", "by": "terms", "clause": "§ 10",
           "says": "ή εφαρμόζετε οποιαδήποτε μορφή λογισμικού ή σεναρίων στην Ιστοσελίδα",
           "means": "users agree not to apply any form of software or scripts to the Website.",
           "note": "the clause sits in a sentence about viruses and is ambiguous; § 19.2 grants candidates access "
                   "for looking for a job. Read as a refusal under the owner's Q48",
           "at": "https://www.newjobs.gr/terms", "read": "2026-12-10"}

TOKEN = re.compile(r"[A-Za-z0-9+/=_-]{8,400}")
VIEW = re.compile(r"https://www\.newjobs\.gr/view/[A-Za-z0-9]{6,40}/[^\s\"'<>]{0,2000}")   # a Greek slug, percent-encoded, runs past 600
_PACE = Pace(HOST, own=2.0)

# #2247, the pilot's ruling of 2026-12-25: public-sector notices are mixed in and no field tells them apart, so they
# are not counted and no «0» is printed. What `state` other than «published» means is not established: said as is.
NOT_MARKED = "non-job notices: not marked by the source"

def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[newjobs-gr] {msg}", file=sys.stderr)


def page_url(token):
    return f"{API}?" + urllib.parse.urlencode({"pageToken": token})


def is_asked(url):
    """The only two shapes this tool sends: the home page and the next-page GET the page itself builds."""
    if url == ROOT:
        return True
    p = urllib.parse.urlsplit(url or "")
    q = urllib.parse.parse_qs(p.query, keep_blank_values=True)
    return (f"{p.scheme}://{p.netloc}{p.path}" == API and set(q) == {"pageToken"} and len(q["pageToken"]) == 1
            and TOKEN.fullmatch(q["pageToken"][0]) is not None and not p.fragment)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_asked(url):
        die(f"{url}: neither the home page nor the page's own next-page GET — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def first_page(body):
    """`initialState["api/v1/jobs"].data` from the home page, or None."""
    key = '"api/v1/jobs":'
    i = (body or "").find(key)
    if i < 0:
        return None
    try:
        o, _end = json.JSONDecoder().raw_decode(body, i + len(key))
    except ValueError:
        return None
    d = o.get("data") if isinstance(o, dict) else None
    return d if isinstance(d, dict) and isinstance(d.get("jobs"), list) else None


def text(v):
    if not isinstance(v, str):
        return None
    return re.sub(r"\s+", " ", v).strip() or None


def day(v):
    return v[:10] if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v) else None


def record(j):
    url = j.get("url")
    ident = j.get("id")
    if not (isinstance(url, str) and VIEW.fullmatch(url) and isinstance(ident, str) and text(j.get("title"))):
        return None
    co = j.get("company") if isinstance(j.get("company"), dict) else {}
    loc = j.get("location") if isinstance(j.get("location"), dict) else {}
    locs = [text(x) for x in j.get("locations") or [] if text(x)]
    return {
        "source": "newjobs-gr", "ledger_id": f"newjobs-gr:{ident}", "id": ident, "url": url,
        "title": text(j.get("title")), "employer": text(co.get("title")),
        "place": locs[0] if locs else ", ".join(p for p in (text(loc.get("city")), text(loc.get("subregion"))) if p) or None,
        "places": locs, "country": "GR" if loc.get("countryName") == "Greece" else None,
        "posted": day(j.get("created")), "updated": day(j.get("updated")),
        "employment": text(j.get("employmentType")), "workplace": text(j.get("workplace")),
        "featured": bool(j.get("isFeatured")),
    }


def cmd_list(a, get=fetch):
    if a.pages < 0:
        die("--pages: 0 (to the end of the chain) or more.", EXIT_REFUSED)
    code, body = get(ROOT)
    if code != 200:
        die(f"{ROOT}: HTTP {code}")
    d = first_page(body)
    if d is None:
        die(f"{ROOT}: HTTP 200 and no job list in the page's initial state — the page changed.")
    total = d.get("totalSize")
    out, seen, broken, skipped, n = [], set(), 0, 0, 1
    while True:
        for j in d.get("jobs") or []:
            ident = j.get("id") if isinstance(j, dict) else None
            if ident is not None and ident in seen:
                continue
            if ident is not None:
                seen.add(ident)
            if isinstance(j, dict) and j.get("state") not in (None, "published"):
                skipped += 1
                continue
            r = record(j) if isinstance(j, dict) else None
            if r is None:
                broken += 1
            else:
                out.append(r)
        token = d.get("nextPageToken")
        if not token or (a.pages and n >= a.pages):
            break
        if not (isinstance(token, str) and TOKEN.fullmatch(token)):
            die(f"page {n}: a next-page token of an unknown shape — the site changed.")
        url = page_url(token)
        code, body = get(url)
        if code != 200:
            die(f"{API} (page {n + 1}): HTTP {code}")
        try:
            d = json.loads(body)
        except ValueError:
            d = None
        if not (isinstance(d, dict) and isinstance(d.get("jobs"), list)):
            die(f"{API} (page {n + 1}): HTTP 200 and no job list — the answer changed.")
        n += 1
    ended = not d.get("nextPageToken")
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} job(s) read on {n} page(s); the site states {total}"
         + (f"; {skipped} not published, not emitted" if skipped else "")
         + ("; the chain ended" if ended else f"; stopped at --pages {a.pages} with a next page still offered")
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + f"; {NOT_MARKED}.")
    if broken:
        note(f"{broken} job(s) did not read (no id, title or /view/ address).")
        sys.exit(EXIT_PARTIAL)
    if ended and isinstance(total, int) and len(out) + skipped < total:
        note(f"{total - len(out) - skipped} fewer than the site states, at the end of its own chain.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Greece, Newjobs: its jobs by the page's own token chain.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the jobs, newest first, up to --pages pages of the site's own chain (0 = to its end)")
    s_.add_argument("--pages", type=int, default=PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
