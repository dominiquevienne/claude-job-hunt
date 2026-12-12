#!/usr/bin/env python3
"""JobThai (`www.jobthai.com`) — Thailand's leading job board, read on the one list page its server renders: 20 rows from the page's own Apollo state against the total the same state gives, **a declared sample that the site's architecture and its API's rules, not we, bound**.

  jobthai.py list [--limit N]

THE PAGE: `/th/jobs` is a Next.js page whose `__NEXT_DATA__` carries the Apollo cache
of its first search: `ROOT_QUERY.searchJobs({filter:{l:"th",page:1},orderBy:
"UPDATED_AT_DESC"…}).data` = `{total, data: [20 rows]}` — 47 616 on 2026-12-08.

WHY ONE PAGE: the pager's `/th/jobs?page=2` is served the same first page (the same
rows: the server renders page 1 and the browser fetches the rest), and the browser
fetches it from `api.jobthai.com`, whose rules are `User-agent: *` `Disallow: /` —
refused for every route. The `jobdetail` sitemap names 48 475 advert addresses with no
title; it is not read here. Nothing is composed.

THE RECORD: id, address (`/th/job/<id>` — never opened), title, employer, `place` —
**the province and the district only** (`workLocation`, a free text that can name a
shop or a street, never leaves), job type, region, pay as printed, urgent flag,
`updated` (the row's `updatedAt`). Title and employer are the employer's own text: they are
scrubbed of e-mail addresses and telephone numbers (the shared ASCII bounds, #1812 — Thai
letters are word characters to Python), and `withheld_fields` / `contacts_withheld` say so on the
record concerned. Requests go through `_gated` (#1607).

THE WITNESS: the `total` beside the rows, printed and compared with nothing — 20 of
47 616 is a sample, not a coverage ratio.

Measured for #1807, 2026-12-08 17:15–17:19 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.jobthai.com"
BASE = "https://www.jobthai.com"
LIST = BASE + "/th/jobs"
NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")  # no `/` in the body; no not_after (cd, 08.12: it re-opened «王先生-0912…»)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "updated"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobthai] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def get(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def name(v):
    return v.get("name") if isinstance(v, dict) else None


def search(body):
    """The first `searchJobs` entry of the page's Apollo cache: (total, rows) — (None, None) if absent."""
    m = NEXT.search(body or "")
    if not m:
        return None, None
    try:
        root = json.loads(m.group(1))["props"]["apolloState"]["ROOT_QUERY"]
    except (ValueError, KeyError, TypeError):
        return None, None
    for k, v in root.items():
        if k.startswith("searchJobs(") and isinstance(v, dict) and isinstance(v.get("data"), dict):
            return v["data"].get("total"), v["data"].get("data")
    return None, None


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
    title, t1 = scrub(row.get("jobTitle"))
    employer, t2 = scrub(row.get("companyName"))
    took = sorted(set(t1 + t2))
    place = ", ".join(p for p in (name(row.get("district")), name(row.get("province"))) if p) or None
    r = {
        "source": "jobthai", "country": "TH", "ledger_id": f"jobthai:{row['id']}", "id": str(row["id"]),
        "url": f"{BASE}/th/job/{row['id']}",
        "title": title,
        "employer": employer,
        "place": place,
        "region": name(row.get("region")),
        "job_type": name(row.get("jobType")),
        "pay": row.get("salary") or None,
        "urgent": bool(row.get("urgent") and (row["urgent"] or {}).get("id")),
        "updated": (row.get("updatedAt") or "")[:10] or None,
    }
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    total, rows = search(body)
    if not isinstance(rows, list):
        die(f"{LIST}: HTTP 200 and no `searchJobs` in the page's state — the page changed shape.", EXIT_PARTIAL)
    kept, seen = [], set()
    for row in rows:
        if isinstance(row, dict) and "id" in row and row["id"] not in seen:
            seen.add(row["id"])
            kept.append(record(row))
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the one list page the server renders: **{len(kept)} job row(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + " — **A SAMPLE**: the next pages come only from api.jobthai.com, whose rules refuse everything.")
    if isinstance(total, int):
        note(f"the page's state gives `total` {total} — printed beside the {len(kept)} read, compared with nothing.")
    else:
        note("the page's state gave no total" + (", so a zero here has no witness." if not kept else "."))
    if not kept and total == 0:
        note(stated_zero("the page's state gives `total` 0"))   # #2366


def main():
    p = argparse.ArgumentParser(description="JobThai (Thailand) — the one list page its server renders, a declared sample; no advert page, no street.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the 20 newest rows")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
