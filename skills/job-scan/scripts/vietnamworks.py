#!/usr/bin/env python3
"""VietnamWorks (`www.vietnamworks.com`, Vietnam): a national job board, its open jobs, newest first. Issue #2745.

  vietnamworks.py list [--limit N] [--pages P]

THE ROUTE, AS THE PAGE TAKES IT. The search page (`/tim-viec-lam/tim-tat-ca-viec-lam`) is Next.js:
its `__NEXT_DATA__` states the total (`seoSearch.searchResultData.nbHits`, 7 972 on 2026-12-22)
and no row. The rows come from the page's own bundle, which instantiates
`msBaseUrl: "https://ms.vietnamworks.com"` and calls

    POST https://ms.vietnamworks.com/job-search/v1.0/search
    {"query": "", "filter": [], "ranges": [], "order": [...], "hitsPerPage": 50, "page": N}

with `Content-Type: application/json` and no `Authorization`, no token, no CSRF (chunk read on
2026-12-22 15:26–15:28Z; the routes that need a login — `/api-gateway/…/save-job`,
`/profile/…` — send `Bearer`, this one does not). A public POST with no token is replayed under
the owner's decision of 2026-12-14 (Q60). **The bundle also sends `X-Source: Page-Container`;
this adapter does not**: the route answered the same without it (15:29:23Z), and that label
names the site's own page, which we are not.

THE ORDER. The bundle sorts by date with `{"field": "approvedOn", "value": "desc"}`
(`_formatOrderES`); without an order the list comes by the site's priority. **The walk reads
`--pages` pages of 50 (20 by default, the 1 000 newest) and says how far it got against the total
the answer states: partial by design.** The whole list is reachable — page 159 held the last 22 of
7 972 (15:29:23Z) — and `--pages 160` reads it.

**`retrieveFields` IS NOT SENT.** The bundle can name the fields it wants; with that list the
answer kept every field AND emptied `jobUrl`, `alias` and `canonical` on all 50 rows (15:29:46Z),
while the same order without it filled them (15:30:03Z). So it neither hides a contact nor helps.

THE RECORD: id, address (`jobUrl`, never opened), title, employer (none when the ad is
anonymous: the site then writes «Vietnamworks' Client»), places (`workingLocations[].cityNameVI`),
level, salary as the site prints it, posted (`approvedOn`), closes (`expiredOn`). **Every row
carries `emailAddress`, `contactName` and the street address**; none of them is copied, and what
left is declared (`withheld_fields`, `contacts_withheld`, #1321). Title and employer pass the
shared scrub. **A row whose `expiredOn` is before today in Vietnam (UTC+7) is counted and not
emitted.** **An ad the site gives no address is counted and named, not emitted**: a title it cannot
slug («高级区域销售经理», 2144365) leaves `jobUrl` and `alias` empty and `canonical` «-<id>-jv»;
no address is composed for it.

THE RULES. `ms.vietnamworks.com/robots.txt` answered 404 (15:28:19Z): no rules, certain.
`www`'s rules refuse profile, login, apply and ajax paths; nothing here asks for them.
THE TERMS (`shared/boards/vietnamworks.md`, read 2026-12-13): the company may refuse those who run
a competing recruitment service or exploit its information for another purpose; no robot is named.

Exit: 0 also at the designed page bound; 2 broken (the route does not answer, or its shape changed);
6 partial (a row of another shape did not read, named, or the list ended short of its stated
total); 7 refused by the rules; 8 rules indeterminate.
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
from _withheld import present, taken, withheld_a_contact
from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "ms.vietnamworks.com"
API = f"https://{HOST}/job-search/v1.0/search"
PER_PAGE = 50
PAGES = 20
MAX_PAGES = 200
ORDER = [{"field": "approvedOn", "value": "desc"}]
JOB_URL = re.compile(r"https://www\.vietnamworks\.com/[^/?#\s]+-(\d+)-jv")   # a slug can hold «_» (2144908)
ICT = datetime.timezone(datetime.timedelta(hours=7))
ANONYMOUS = "Vietnamworks' Client"
# 2144365 «高级区域销售经理» (2026-12-22): a title the site cannot slug leaves `jobUrl` and `alias`
# empty and `canonical` «-2144365-jv». The site gives that ad no address; none is composed. It is
# counted and named, and — a fact of the site, not a misreading — does not make the run partial.
NO_ADDRESS = "the site gives it no address (no slug)"

# The site writes Vietnamese numbers as 0xxx xxx xxx or +84 …; amounts as «15.000.000 - 20.000.000»,
# which PHONE_NOT_A_RANGE spares. `₫` and `$` guard a price.
PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d", not_after="₫$")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))
# What every row of the answer carries and the record never copies (2026-12-22, 172 rows read).
LEFT = {"contact:e-mail": [("emailAddress",)], "contact:name": [("contactName",)],
        "premises:street": [("address",), ("workingLocations", "address")]}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# reading of 2026-12-22.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "closes"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[vietnamworks] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def query(n):
    """The body the page's bundle sends for page `n` (0-based), date order, no field list."""
    return {"query": "", "filter": [], "ranges": [], "order": ORDER, "hitsPerPage": PER_PAGE, "page": n}


def fetch(body):
    gate(API)
    _PACE.wait()
    req = urllib.request.Request(wire_url(API), data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"User-Agent": UA, "Accept": "application/json",
                                          "Content-Type": "application/json", "Accept-Language": "vi,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{API}: {type(e).__name__}: {e}")


def clean(s):
    s = re.sub(r"\s+", " ", s or "").strip()
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s)) or None


def places(src):
    out = []
    for loc in src.get("workingLocations") or ():
        c = isinstance(loc, dict) and (loc.get("cityNameVI") or loc.get("cityName"))
        if c and c.strip() not in out:
            out.append(c.strip())
    return ", ".join(out) or None


def unread(src):
    """Why a row does not read — the first missing piece, named — or None when it reads."""
    if not isinstance(src, dict):
        return "not an object"
    jid, url = src.get("jobId"), src.get("jobUrl") or ""
    m = JOB_URL.fullmatch(url)
    if not isinstance(jid, int):
        return "no jobId"
    if not (src.get("jobTitle") or "").strip():
        return "no jobTitle"
    if not url and not src.get("alias") and src.get("canonical") == f"-{jid}-jv":
        return NO_ADDRESS
    if not m or m.group(1) != str(jid):
        return f"jobUrl {url[:80]!r}"
    for k in ("approvedOn", "expiredOn"):
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", (src.get(k) or "")[:10]):
            return f"{k} {src.get(k)!r}"
    return None


def row(src):
    """The record of one answer row, or None when it does not read (see `unread`)."""
    if unread(src):
        return None
    jid, title, url = src["jobId"], src["jobTitle"].strip(), src["jobUrl"]
    posted, closes = src["approvedOn"][:10], src["expiredOn"][:10]
    employer = (src.get("companyName") or "").strip()
    r = {
        "source": "vietnamworks", "country": "VN", "ledger_id": f"vietnamworks:{jid}", "id": jid,
        "url": url, "title": clean(title),
        "employer": None if src.get("isAnonymous") or employer == ANONYMOUS else clean(employer),
        "place": places(src), "level": (src.get("jobLevel") or "").strip() or None,
        "salary": (src.get("prettySalary") or "").strip() or None,
        "posted": posted, "closes": closes,
    }
    w = sorted(set(taken(r, WITHHELD_MARKERS)) | set(present(src, LEFT)))
    if w:
        r["withheld_fields"] = w
        if withheld_a_contact(w):
            r["contacts_withheld"] = True
    return r


def vietnam_today(now=None):
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(ICT).date().isoformat()


def cmd_list(a, get=fetch, today=None):
    today = today or vietnam_today()
    out, seen, stated, pages_stated, broken, bare, past, n, last = [], set(), None, None, [], [], 0, 0, False
    for n in range(1, min(a.pages, MAX_PAGES) + 1):
        code, body = get(query(n - 1))
        if code != 200:
            die(f"{API} (page {n - 1}): HTTP {code}")
        try:
            d = json.loads(body)
            meta, data = d["meta"], d["data"]
            if meta.get("code") != 200 or not isinstance(data, list):
                raise ValueError
            stated, pages_stated = int(meta["nbHits"]), int(meta["nbPages"])
        except (ValueError, KeyError, TypeError):
            die(f"{API} (page {n - 1}): not the search answer — its shape changed; a misreading, not an empty list.")
        if not data:
            if n == 1 and stated:
                die(f"{API}: the answer states {stated} jobs and holds no row — the rows changed shape.")
            last = True
            break
        for src in data:
            r = row(src)
            if r is None:
                why = unread(src)
                if why == NO_ADDRESS:
                    if src["jobId"] not in seen:
                        seen.add(src["jobId"])
                        bare.append(src["jobId"])
                    continue
                broken.append(f"{src.get('jobId') if isinstance(src, dict) else '?'}: {why}")
            elif r["id"] in seen:
                continue
            elif r["closes"] < today:
                seen.add(r["id"])
                past += 1
            else:
                seen.add(r["id"])
                out.append(r)
        if n >= pages_stated:
            last = True
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} open job(s) read on {n} page(s) of {PER_PAGE}, newest first, against the {stated} the answer states"
         + (f"; {past} past their closing date in Vietnam ({today}), not emitted" if past else "")
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if bare:
        note(f"{len(bare)} open job(s) the site gives no address (a title it cannot slug), NOT emitted: {bare[:10]}")
    if broken:
        note(f"{len(broken)} row(s) did not read, NOT emitted: {broken[:10]}")
    if not last:
        note(f"partial by design: {n} page(s) read of the {pages_stated} the answer states; --pages reads further.")
    elif stated and len(seen) + len(broken) < stated:
        note(f"the list ended at page {n} with {len(seen) + len(broken)} of the {stated} it states.")
        sys.exit(EXIT_PARTIAL)
    if broken:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="VietnamWorks (Vietnam): the open jobs of the national board, newest first.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the open jobs, page by page, newest first")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--pages", type=int, default=PAGES, help=f"how many pages of {PER_PAGE} to read (default {PAGES})")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
