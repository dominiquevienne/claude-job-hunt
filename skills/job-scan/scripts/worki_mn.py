#!/usr/bin/env python3
"""Worki (`worki.mn`, Mongolia): the ads of the board's own job list, through the GraphQL query
its own client sends — **never the description, never the requirements, never a CV**.

  worki_mn.py list [--pages N] [--limit N]

THE ADDRESS, read from the site's client bundle (`/_nuxt/…js`, 2026-12-09): the store's
`filterJobs` POSTs the `jobFilter` query to `https://graphql.worki.mn/graphql`, always with
`searchType: "ALL"`; without it the resolver answers 500 (so does `GET api.worki.mn/api/job`,
the bundle's `getAll`). The router declares `/job/:id`: the ad page is
`https://worki.mn/job/<id>`.

THE RULES: `worki.mn/robots.txt` is Cloudflare's content-signal comments and no group;
`graphql.worki.mn/robots.txt` answers 400 — an absence of rules, not certain (#283).

THE PAGE: `jobFilter` {totalElements, totalPages, number, numberOfElements, last, content[]}.
The query asks only for id, name, positionType, positionLevel, expiryDate, addressNames,
salary {min, max, option, negotiate} and company {id, slug, name}. The bundle's own field list
also carries description, responsibility, benefits and requirement — never asked here.

THE RECORD — an allow-list: id, url, title and employer (scrubbed of telephones and e-mail
addresses), position type, level, places, salary (min/max as numbers, or negotiable), expires
(date only). The API names no currency; the site's job card prints `jobSalary + " ₮"`
(`/_nuxt/6f3e79d.js`), so a figure is stamped `salary_currency: "MNT"` — the board's own unit.

THE WITNESS: page 1's `totalElements`, printed beside the pages read — never this run's
denominator.

Measured for #1908, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "graphql.worki.mn"
API = "https://graphql.worki.mn/graphql"
AD = "https://worki.mn/job/{}"
SIZE = 20
QUERY = ("query ($page: Int, $size: Int, $searchType: String) { jobFilter (page: $page, size: $size, searchType: $searchType) "
         "{ totalElements totalPages number numberOfElements last content { id name positionType positionLevel expiryDate "
         "addressNames salary { min max option negotiate } company { id slug name } } } }")
RETRY_WAIT = 10
sleep = time.sleep
ID = re.compile(r"^\d{1,20}$")
DAY = re.compile(r"^(\d{4}-\d{2}-\d{2})[ T]")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d", seven=False)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "worki-mn", "host": "worki.mn", "by": "terms", "clause": "§ 4.7.3",
           "says": "Аливаа дата мэдээлэл татаж авах, цуглуулах, робот эсвэл түүнтэй төстэй мэдээлэл цуглуулах, олборлох "
                   "техник технологийг ашиглахгүй байх",
           "means": "not to download or collect any data, nor use robots or similar techniques to collect and extract "
                   "information",
           "at": "https://worki.mn/term", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[worki] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def post(url, payload):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), data=json.dumps(payload).encode(),
                                 headers={"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def payload(n):
    return {"query": QUERY, "variables": {"page": n, "size": SIZE, "searchType": "ALL"}}


def page_of(body):
    """`data.jobFilter` if it carries `content[]`, else None (a GraphQL error included)."""
    try:
        d = json.loads(body)
    except (ValueError, TypeError):
        return None
    j = (d.get("data") or {}).get("jobFilter") if isinstance(d, dict) and isinstance(d.get("data"), dict) else None
    return j if isinstance(j, dict) and isinstance(j.get("content"), list) else None


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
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


def text(v):
    if not isinstance(v, str):
        return None
    v = v.strip()
    return v or None


def count(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def strings(v):
    return [x.strip() for x in v if isinstance(x, str) and x.strip()] or None if isinstance(v, list) else None


def record(a):
    aid = a.get("id")
    aid = str(aid) if isinstance(aid, (str, int)) else None  # True → "True", which ID refuses
    if not aid or not ID.match(aid):
        return None
    title, t1 = scrub(text(a.get("name")))
    if not title:
        return None
    co = a.get("company") if isinstance(a.get("company"), dict) else {}
    employer, t2 = scrub(text(co.get("name")))
    sal = a.get("salary") if isinstance(a.get("salary"), dict) else {}
    m = DAY.match(a.get("expiryDate")) if isinstance(a.get("expiryDate"), str) else None
    r = {"source": "worki", "country": "MN", "ledger_id": f"worki:{aid}", "id": aid, "url": AD.format(aid),
         "title": title, "employer": employer, "position_type": text(a.get("positionType")),
         "position_level": text(a.get("positionLevel")), "places": strings(a.get("addressNames")),
         "salary_min": count(sal.get("min")), "salary_max": count(sal.get("max")), "salary_currency": None,
         "salary_negotiable": sal.get("negotiate") is True, "expires": m.group(1) if m else None}
    if r["salary_min"] is not None or r["salary_max"] is not None:
        r["salary_currency"] = "MNT"
    took = t1 + t2
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, total, unread, failed, pages = set(), [], None, 0, None, 0
    for n in range(a.pages):
        code, body = post(API, payload(n))
        data = page_of(body) if code == 200 else None
        if n == 0 and data is None:
            sleep(RETRY_WAIT)
            code, body = post(API, payload(n))
            data = page_of(body) if code == 200 else None
            if data is None:
                die(f"{API} page 0: " + (f"HTTP {code}" if code != 200 else "no `jobFilter.content` — the answer changed shape or the resolver failed") + ".")
        if data is None:
            failed = f"page {n}: " + (f"HTTP {code}" if code != 200 else "no `jobFilter.content`")
            break
        pages += 1
        if total is None:
            total = count(data.get("totalElements"))
        if not data["content"]:
            break
        for ad in data["content"]:
            r = record(ad) if isinstance(ad, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        if data.get("last") is True:
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) read, {len(out)} distinct ad(s)" + (f", **{unread} unreadable**" if unread else "")
         + f" (--pages {a.pages}); the board states {total if total is not None else '(none)'} ads, never this run's denominator"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ". No description and no requirement is asked.")
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Worki (Mongolia) — the board's own job list; never the description, never a CV.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the ads, page by page")
    s_.add_argument("--pages", type=int, default=10)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
