#!/usr/bin/env python3
"""Hosco (`www.hosco.com`) — the hospitality industry's board, worldwide, read on its own job directory, page after page, to the last page its pager links.

  hosco.py list [--max-pages N] [--limit N]

THE DIRECTORY, IN THE REACT SERVER COMPONENTS PAYLOAD

`/en/jobs?page=N` is a Next.js App Router page (2026-12-08 01:00 UTC): the
`__NEXT_DATA__` measured on 2026-10-05 (#1001, «count: 3689») is gone, and no
count is stated anywhere on the page any more. Each page carries 10 jobs as
`"tile"` objects inside the `self.__next_f.push` chunks, and a pager whose last
link names the last page (435 at the time of measuring). The walk follows
`?page=N` to that page. Two traps of that payload, both read here:
`"$undefined"` stands for an empty field, and a value that begins with a `$`
is escaped as `$$` («$$18-$20 USD per hour» is «$18-$20 USD per hour»); any
other value starting with `$` is a reference, never a value.

THE PACE IS THE HOST'S: the `*` group writes `Crawl-delay: 10`, and its own
comment names ClaudeBot among those who honour it. `Pace` reads and honours it
— a full walk is about 435 pages, some 75 minutes; `--max-pages` bounds it.

THE ADDRESS: each tile's `clicked.url` names `web-hoscov2.web.svc.cluster.local`,
Kubernetes' internal service domain, which cannot resolve publicly. **It is
never followed**: the address is `https://www.hosco.com/en/jobs/<slug>`, the
link the page itself carries for each tile.

THE WITNESS: the pages walked against the last page the pager links, and the
distinct ids read; no count is stated.

THE RECORD, FROM THE TILE: id, title, address, company, location as written
(and whether the job has several), the job types, the posting date, the pay
range as written when one is filled. An email address in any text field is cut
(one employer was named by its own address); no job page is opened; no job page is
fetched. Requests go through `_gated` (#1607).

Measured for #1001, 2026-12-08 00:58–01:05 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.hosco.com"
BASE = "https://www.hosco.com"
FIRST = BASE + "/en/jobs"
PAGE = BASE + "/en/jobs?page={n}"
JOB = BASE + "/en/jobs/{slug}"
MAX_PAGES = 600
CHUNK = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
LAST = re.compile(r'href="/en/jobs\?page=(\d+)"')

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the tiles of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "location", "posted"), "sweep": ("list",)}


REFUSED = {"board": "hosco", "host": "www.hosco.com", "by": "terms", "clause": "§ 4",
           "says": "Use any data mining or similar data gathering and extraction methods in connection with the Services. "
                   "Access or attempt to access the Services by any means other than the interface we provided or "
                   "authorized.",
           "at": "https://www.hosco.com/en/terms-and-conditions", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hosco] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)  # the rules' Crawl-delay (10) is read and honoured by Pace


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def payload(body):
    out = []
    for c in CHUNK.findall(body or ""):
        try:
            out.append(json.loads('"' + c + '"'))
        except ValueError:
            continue
    return "".join(out)


def value(v):
    """An RSC string as the page means it: `$undefined` and references are nothing, `$$` is a literal `$`."""
    if not isinstance(v, str):
        return v
    if v.startswith("$$"):
        v = v[1:]
    elif v.startswith("$"):
        return None
    return v.strip() or None


# An employer once named itself by its email address (1 of 4 343 on 2026-12-08): an address is a
# contact, cut from every text field; a field left with no letter or digit («-», 13 pay ranges) is empty.
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def clean(v):
    v = value(v)
    if v is None:
        return None
    v = re.sub(r"\s+", " ", EMAIL.sub("", v)).strip(" -–,;:")
    return v if re.search(r"\w", v) else None


def tiles(rsc):
    dec, out, i = json.JSONDecoder(), [], 0
    while True:
        i = rsc.find('"tile":{"id":', i)
        if i < 0:
            return out
        try:
            t, end = dec.raw_decode(rsc, i + len('"tile":'))
        except ValueError:
            i += 1
            continue
        out.append(t)
        i = end


def record(t):
    slug = value(t.get("slug"))
    types = [value(x) for x in (t.get("types") or []) if value(x)] if isinstance(t.get("types"), list) else []
    posted = value(t.get("postedDate"))
    return {
        "source": "hosco", "country": None, "ledger_id": f"hosco:{t['id']}", "id": str(t["id"]),
        "url": JOB.format(slug=slug) if slug else None,
        "title": clean(t.get("title")),
        "employer": clean(t.get("companyName")),
        "location": clean(t.get("location")),
        "several_locations": bool(t.get("hasMultipleLocations")),
        "job_type": ", ".join(types) or None,
        "posted": posted[:10] if posted and re.match(r"\d{4}-\d{2}-\d{2}", posted) else None,
        "pay_range": clean(t.get("payRange")),
    }


def cmd_list(a):
    rows, seen, raw, page, last = [], set(), 0, 1, None
    while True:
        url = FIRST if page == 1 else PAGE.format(n=page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        links = [int(x) for x in LAST.findall(body)]
        if links:
            last = max([last or 0] + links)
        found = [t for t in tiles(payload(body)) if isinstance(t.get("id"), int)]
        if not found:
            if page == 1:
                die(f"{url}: HTTP 200 and no job tile — the page changed shape.", EXIT_PARTIAL)
            break
        raw += len(found)
        for t in found:
            if t["id"] in seen:
                continue
            seen.add(t["id"])
            rows.append(record(t))
        if last is None or page >= last or page >= a.max_pages:
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    paid = sum(1 for r in rows if r["pay_range"])
    note(f"the job directory, {page} of the {last} page(s) its pager links; **{len(rows)} distinct job(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {raw - len(rows)} repeat(s) met — the directory moves while it is walked" if raw != len(rows) else "")
         + f"; a pay range on {paid}. No count is stated by the board.")
    if last and page < last:
        why = f"--max-pages {a.max_pages}" if page >= a.max_pages else "a page without job"
        note(f"the walk stopped at page {page} ({why}), short of the {last} linked.")


def main():
    p = argparse.ArgumentParser(description="Hosco — its job directory to the last page its pager links, under the rules' Crawl-delay of 10 s; tiles read from the page's RSC payload.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job of the directory")
    s.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
