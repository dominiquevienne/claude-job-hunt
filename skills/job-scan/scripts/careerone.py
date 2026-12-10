#!/usr/bin/env python3
"""CareerOne (`www.careerone.com.au`, Australia) — the national list «Jobs in All Australia», read
from the Next.js data its server renders: a declared sample of N pages, 20 jobs a page.

  careerone.py list [--pages N] [--limit N]

THE RULES (`/robots.txt`, 1 305 B on 2026-12-08): `*` closes the ad pages (`*/jobview/`) and
assets; `/jobs/in-australia` and its `?page=N` are open. No ad page is ever requested.

THE PAGE: `/jobs/in-australia` states its count («95602 jobs», and `jobCount` in the data) and
carries its 20 jobs in the `self.__next_f.push` stream (`"jobs":[…]`); the pager writes
`?page=2` … `?page=<last>`. The default order is the site's («Relevant»): no address written by
the page carries the date sort, so none is composed.

THE RECORD — an allow-list, nothing else: id, link (`/jobview/detail/<uuid>`, never opened),
title, employer, place, state, category, job type, contract, pay (only when shown and not
estimated), activated and expiry dates. NEVER `apply_email`, `user`, the description, the
bullets. Title and employer are scrubbed of e-mail addresses and telephone numbers.

THE WITNESS: rows read against 20 × pages read, beside the stated count — a sample, so the
stated count is never the denominator of rows not read. Each page's links (`/jobview/detail/…`)
are checked against the ids of its data.

Measured for #1846, 2026-12-08.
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

from _open import Open, add_max_age, today_utc
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.careerone.com.au"
BASE = "https://www.careerone.com.au"
LIST = BASE + "/jobs/in-australia"
PER_PAGE = 20
DEFAULT_PAGES = 5
RETRY_WAIT = 10
sleep = time.sleep
PUSH = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
LINK = re.compile(r'href="/jobview/detail/([0-9a-f-]{36})"')
PAGER = re.compile(r'href="/jobs/in-australia\?page=(\d+)"')
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# AU: every number has nine national digits after the trunk 0 (fixed «0X XXXX XXXX», mobile «04XX XXX
# XXX») — the common body, eight digits and more
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


REFUSED = {"board": "careerone", "host": "www.careerone.com.au", "by": "terms", "clause": "(j)",
           "says": "The use of any data mining, robots or similar data gathering or extraction methods is prohibited.",
           "at": "https://www.careerone.com.au/terms", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[careerone] {msg}", file=sys.stderr)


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


def get(url):
    if "/jobview/" in url:
        raise ValueError(f"{url}: an ad page is closed by the rules and never requested")
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def stream(body):
    """The Next.js flight stream, its string chunks decoded and joined."""
    return "".join(json.loads('"' + p + '"') for p in PUSH.findall(body or ""))


def data(body):
    """(jobs, stated count, last page, linked uuids) of one list page; jobs None when absent."""
    t = stream(body)
    jobs, count = None, None
    i = t.find('"jobs":[')
    if i >= 0:
        try:
            jobs = json.JSONDecoder().raw_decode(t, i + len('"jobs":'))[0]
        except ValueError:
            jobs = None
    m = re.search(r'"jobCount":(\d+)', t)
    if m:
        count = int(m.group(1))
    pages = [int(p) for p in PAGER.findall(body or "")]
    return jobs, count, max(pages) if pages else None, list(dict.fromkeys(LINK.findall(body or "")))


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


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def record(j):
    uuid = j.get("uuid") or j.get("group_uuid")
    if not j.get("id") or not uuid:
        return None
    title, t1 = scrub((j.get("job_title") or "").strip() or None)
    employer, t2 = scrub((j.get("company_name") or j.get("account_name") or "").strip() or None)
    shown = not j.get("pay_hidden") and not j.get("pay_is_estimated")
    r = {"source": "careerone", "country": "AU", "ledger_id": f"careerone:{j['id']}", "id": str(j["id"]),
         "url": f"{BASE}/jobview/detail/{uuid}", "title": title, "employer": employer,
         "place": j.get("location_label") or None, "state": j.get("location_state_code") or None,
         "category": j.get("category_label") or None, "job_type": j.get("job_type_label") or None,
         "contract": j.get("contract_type_label") or None,
         "pay_min": num(j.get("pay_min")) if shown else None, "pay_max": num(j.get("pay_max")) if shown else None,
         "pay_type": (j.get("pay_type") or None) if shown else None,
         "posted": (j.get("activates_at") or "")[:10] or None, "expires": (j.get("expires_at") or "")[:10] or None}
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r, uuid


def cmd_list(a):
    want = max(1, a.pages)
    rows, stated, last, failed, short, unlinked, n = {}, None, None, [], [], 0, 0
    read, repeats, sponsored = 0, 0, 0
    page = 1
    while page <= want:
        url = LIST if page == 1 else f"{LIST}?page={page}"
        code, body = get(url)
        jobs, count, top, links = data(body) if code == 200 else (None, None, None, [])
        if code == 200 and not jobs:
            sleep(RETRY_WAIT)
            code, body = get(url)
            jobs, count, top, links = data(body) if code == 200 else (None, None, None, [])
        if code != 200 or jobs is None:
            if page == 1:
                die(f"{url}: HTTP {code}, no job data — the page changed shape or refused.")
            failed.append(f"page {page}: HTTP {code}")
            break
        n += 1
        stated = stated if stated is not None else count
        last = top if top is not None else last
        seen = set()
        for j in jobs:
            got = record(j)
            if got:
                r, uuid = got
                seen.add(uuid)
                read += 1
                if r["id"] in rows:
                    repeats += 1
                    sponsored += bool(j.get("is_sponsored"))
                rows.setdefault(r["id"], r)
        unlinked += len(seen - set(links))
        if len(jobs) < PER_PAGE:
            short.append(f"page {page}: {len(jobs)}")
        if last is None or page >= last:  # the last page the pager writes, or no pager
            break
        page += 1
    out = list(rows.values())
    opened = Open(today_utc(), max_age=getattr(a, "max_age", 60))
    emitted = [r for r in out if opened.keep(r["expires"], r["posted"])]
    for r in emitted[:a.limit] if a.limit else emitted:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{n} page(s) of «Jobs in All Australia» read (the site's order): **{len(emitted)} emitted of {len(out)} distinct job(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + f" — a SAMPLE: {PER_PAGE} × {n} = {PER_PAGE * n} expected on full pages; the site states {stated if stated is not None else 'no count'}"
         + (f" over {last} page(s)" if last else "") + ", never the denominator of rows not read.")
    note(opened.said())
    if repeats:
        note(f"{read} row(s) read, **{repeats} repeated** from an earlier page ({sponsored} of them sponsored) — one row each.")
    if short:
        note("short page(s): " + "; ".join(short) + ".")
    if unlinked:
        note(f"**{unlinked} job(s) in the data have no `/jobview/detail/` link on their page** — the extraction and the page disagree.")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="CareerOne (Australia) — a declared sample of the national list its server renders; no ad page, no application e-mail.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first N pages of «Jobs in All Australia»")
    s_.add_argument("--pages", type=int, default=DEFAULT_PAGES)
    s_.add_argument("--limit", type=int)
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
