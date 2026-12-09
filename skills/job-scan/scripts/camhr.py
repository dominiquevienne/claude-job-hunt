#!/usr/bin/env python3
"""CamHR (`www.camhr.com`, Cambodia — a national job board): the newest ads from the public
job list its own client calls — **never the contact object, the address, age, sex or marital
status**.

  camhr.py list [--pages N] [--limit N]

THE ADDRESS, read from the site's client bundle (`/a/_nuxt/…js`, 2026-12-09):
`baseUrl:"https://api.camhr.com/v1.0.0"`, `getJobsList` → `GET /jobs?<params>` with the
default `{page:1, size:10}`; the router's base `/a/` and route `/job/:id` give the ad's page.

THE RULES: `api.camhr.com/robots.txt` answers 401 — an absence of rules (#201/#283),
`allowed()` True, not certain; `www.camhr.com`'s `*` refuses `/cgi-bin/` and `/pages/` only.

THE PAGE: `data` {page, size, totalCount (a string), totalPage, result[]}. An ad carries id,
title, employer {company}, category / industry / level / term / salary as labelled codes,
locations[], hirelings, isurgent, pubdate, firstPubdate, expdate — and `address`, `ageFrom`,
`ageTo`, `sex`, `marital`, and a `contact` object (a person's name, e-mail, telephone, fax, an
`imPassword` field). Those are never read into the record, and the raw response is never kept.

THE RECORD — an allow-list: id, url, title and employer (scrubbed of telephones and e-mail
addresses), category, industry, level, term, salary (the board's label), locations,
vacancies (`hirelings`), urgent, published (`firstPubdate`, date only), expires (`expdate`,
date only).

THE WITNESS: `totalCount` printed beside the pages read — never this run's denominator.

Measured for #1887, 2026-12-09.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "api.camhr.com"
API = "https://api.camhr.com/v1.0.0/jobs?page={}&size={}"
AD = "https://www.camhr.com/a/job/{}"
SIZE = 10
# The client's own map is {en: "en-US", zh: "zh-CN", km: "km", …}; a bare `en` was answered with
# Chinese labels on 2026-12-09 — the value the site sends is the one that holds.
LANG = "en-US"
RETRY_WAIT = 10
sleep = time.sleep
ID = re.compile(r"^\d{1,12}$")
DAY = re.compile(r"^(\d{4}-\d{2}-\d{2})T")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d", seven=False)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "locations"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[camhr] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json", "Accept-Language": LANG})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def data_of(body):
    """`data` of a list answer, or None."""
    try:
        d = json.loads(body)["data"]
    except (ValueError, KeyError, TypeError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get("result"), list) else None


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


def label(v):
    return text(v.get("label")) if isinstance(v, dict) else None


def day(v):
    m = DAY.match(v) if isinstance(v, str) else None
    return m.group(1) if m else None


def record(a):
    aid = a.get("id")
    aid = str(aid) if isinstance(aid, (str, int)) else None  # True → "True", which ID refuses
    if not aid or not ID.match(aid):
        return None
    title, t1 = scrub(text(a.get("title")))
    if not title:
        return None
    emp = a.get("employer") if isinstance(a.get("employer"), dict) else {}
    employer, t2 = scrub(text(emp.get("company")))
    locs = a.get("locations") if isinstance(a.get("locations"), list) else []
    places = [p for p in (label(l.get("locationId")) for l in locs if isinstance(l, dict)) if p]
    n = a.get("hirelings")
    took = t1 + t2
    r = {"source": "camhr", "country": "KH", "ledger_id": f"camhr:{aid}", "id": aid, "url": AD.format(aid),
         "title": title, "employer": employer, "category": label(a.get("categoryId")), "industry": label(a.get("industrialId")),
         "level": label(a.get("jobLevelId")), "term": label(a.get("termId")), "salary": label(a.get("salaryId")),
         "locations": places or None, "vacancies": n if isinstance(n, int) and not isinstance(n, bool) and n > 0 else None,
         "urgent": a.get("isurgent") is True, "published": day(a.get("firstPubdate")), "expires": day(a.get("expdate"))}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, total, unread, failed, pages = set(), [], None, 0, None, 0
    for n in range(1, a.pages + 1):
        url = API.format(n, SIZE)
        code, body = get(url)
        data = data_of(body) if code == 200 else None
        if n == 1 and data is None:
            sleep(RETRY_WAIT)
            code, body = get(url)
            data = data_of(body) if code == 200 else None
            if data is None:
                die(f"{url}: " + (f"HTTP {code}" if code != 200 else "no `data.result` — the answer changed shape") + ".")
        if data is None:
            failed = f"page {n}: " + (f"HTTP {code}" if code != 200 else "no `data.result`")
            break
        pages += 1
        if total is None:
            t = data.get("totalCount")
            total = int(t) if isinstance(t, (str, int)) and str(t).isdigit() else None
        if not data["result"]:
            break
        for ad in data["result"]:
            r = record(ad) if isinstance(ad, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        last = data.get("totalPage")
        if isinstance(last, int) and n >= last:
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) read, {len(out)} distinct ad(s)" + (f", **{unread} unreadable**" if unread else "")
         + f" — a declared sample (--pages {a.pages}); the board states totalCount {total if total is not None else '(none)'}, never this run's denominator"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ". No contact, address, age, sex or marital status is read into a record.")
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="CamHR (Cambodia) — the newest ads; never the contact, address, age, sex or marital status.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest ads, page by page")
    s_.add_argument("--pages", type=int, default=10)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
