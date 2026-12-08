#!/usr/bin/env python3
"""JobMaster (`www.jobmaster.co.il`) — Israel's third national generalist, read as a SAMPLE: the first page of each region its front page links, the only part it serves without an account.

  jobmaster.py list [--limit N]

A SAMPLE, NEVER THE LIST — THE PAGINATION IS BEHIND A LOGIN

The bare `/jobs/` serves an empty result box; query, category and region pages
(`/jobs/l-<region>/`) are served whole with their count («נמצאו 2,198 משרות»
for the north on 2026-12-08 00:04 UTC) and **10 regular cards, plus up to 3
promoted ones**. `?currPage=2` answers **302 towards `account.jobmaster.co.il`**,
the login, whose rules write `Disallow: /` — the redirect is never followed
(`_gated`), and this project creates no account. So a run reads page 1 of each
region the front page links (27 on 2026-12-07) and says, region by region, how
many it read against how many the page announces. No keyword or filter is
permuted to rebuild the list (pilot's decision, 2026-12-08, under the owner's
rule of 2026-09-03 that every identified board deserves its adapter).

AN ANONYMOUS QUOTA: on 2026-12-07 23:32–23:33 UTC even page 1 turned into the
same 302 after about a dozen requests (`cd`, #1528 comment 7499576025), and was
served again by 00:04. **The run stops at the first redirect to the login**,
never retries it, and says which regions it did not reach. One request every
three seconds.

THE RULES (336 bytes): `*` allows `/` but `/api/`. `/jobs/checknum.asp` (the
posting page) is refused only in the group naming Googlebot, ChatGPT-User and
others; it is not fetched here, only given as the posting's address.

THE RECORD, FROM THE CARD (`<article id="misra<n>">`, promoted `Mekudam<n>`):
the posting number, title, address, employer (`CompanyNameLink`, or the
`ByTitle` line; «חסוי», confidential, gives none), the places, the job type,
the posting age as written («פורסם לפני 2 שעות») and whether it was promoted.
The short description is not kept. Requests go through `_gated` (#1607).

Measured for #1528 (opened under #1374), 2026-12-07 23:31 (`cd`) and
2026-12-08 00:04–00:20 UTC (`ab`).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.jobmaster.co.il"
BASE = "https://www.jobmaster.co.il"
FRONT = BASE + "/"
REGION_RE = re.compile(r'href="(https://www\.jobmaster\.co\.il/jobs/l-[^"/]+/)"')
CARD_SPLIT = re.compile(r'<article\s+id="(misra|Mekudam)(\d+)"')
CONFIDENTIAL = "חסוי"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the run of
# 2026-12-08 00:07 UTC. A SAMPLE (pilot, 2026-12-08): « échantillon : page 1 de chaque région, N lues sur
# M annoncées, pagination derrière connexion » — the contract module reads only `fields` and `sweep`,
# so the sample is said here and in every run's notes, not as a key.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "places"), "sweep": ("list",)}


class LoginWall(Exception):
    pass


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobmaster] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "he,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except _gated.RedirectRefused as e:
        if "account.jobmaster.co.il" in (e.target or ""):
            raise LoginWall(e.target)
        raise
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def regions(front):
    seen, out = set(), []
    for u in REGION_RE.findall(front or ""):
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def announced(body):
    m = re.search(r'getTotalQuestions"[^>]*>\s*([\d,]+)', body or "")
    return int(m.group(1).replace(",", "")) if m else None


def cards(body):
    out = []
    parts = CARD_SPLIT.split(body or "")
    for kind, n, block in zip(parts[1::3], parts[2::3], parts[3::3]):
        block = block.split("</article>", 1)[0]
        title = re.search(r'class="CardHeader[^"]*"[^>]*>(.*?)</(?:a|div)>', block, re.S)
        emp = re.search(r'class="[^"]*CompanyNameLink[^"]*"[^>]*>(.*?)</a>', block, re.S) \
            or re.search(r'class="[^"]*ByTitle[^"]*"[^>]*>(.*?)</span>', block, re.S)
        employer = text(emp.group(1)) if emp else None
        loc = re.search(r'<li[^>]*class="jobLocation"[^>]*>(.*?)</li>', block, re.S)
        jt = re.search(r'<li[^>]*class="jobType"[^>]*>(.*?)</li>', block, re.S)
        age = re.search(r'<span class="Gray">\s*(פורסם[^<]*?)\s*</span>', block, re.S)
        out.append({
            "source": "jobmaster", "country": "IL", "ledger_id": f"jobmaster:{n}", "id": n,
            "url": f"{BASE}/jobs/checknum.asp?key={n}",
            "title": text(title.group(1)) if title else None,
            "employer": None if employer in (None, CONFIDENTIAL) else employer,
            "places": [t for t in (text(a) for a in re.findall(r"<a[^>]*>(.*?)</a>", loc.group(1), re.S)) if t] if loc else [],
            "job_type": text(jt.group(1)) if jt else None,
            "posted_as_written": text(age.group(1)) if age else None,
            "promoted": kind == "Mekudam",
        })
    return out


def cmd_list(a):
    try:
        code, front = get(FRONT)
    except LoginWall as e:
        die(f"{FRONT}: 302 towards the login ({e}) — nothing public now; the anonymous quota, not retried.", EXIT_PARTIAL)
    if code != 200:
        die(f"{FRONT}: HTTP {code}")
    regs = regions(front)
    if not regs:
        die(f"{FRONT}: HTTP 200 and no region link — the front changed shape.", EXIT_PARTIAL)
    rows, seen, per, wall = [], set(), [], None
    for u in regs:
        try:
            code, body = get(u)
        except LoginWall as e:
            wall = (u, str(e))
            break
        if code != 200:
            per.append((u, None, None, f"HTTP {code}"))
            continue
        found = cards(body)
        new = 0
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
            new += 1
        per.append((u, len(found), announced(body), new))
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    reached = len(per)
    note(f"A SAMPLE, never the list: page 1 of {reached} of the {len(regs)} region(s) the front links; "
         f"**{len(rows)} distinct posting(s) emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + "; every next page is behind a login.")
    for u, n, m, new in per:
        name = urllib.parse.unquote(u.rstrip("/").rsplit("/l-", 1)[-1])
        note(f"  {name}: " + (new if isinstance(new, str) else f"{n} read of {m} announced, {new} new"))
    if wall:
        note(f"stopped at {urllib.parse.unquote(wall[0])}: 302 towards the login — the anonymous quota; "
             f"{len(regs) - reached} region(s) not reached, not retried.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="JobMaster — a sample: page 1 of each region the front links; the pagination is behind a login and is never crossed.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="page 1 of each region, N read against M announced")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
