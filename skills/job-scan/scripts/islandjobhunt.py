#!/usr/bin/env python3
"""IslandJobHunt (`islandjobhunt.com`, the Caribbean): a job board for several islands, one list per country, read
over HTTP. Issue #2700.

  islandjobhunt.py list --country bahamas [--limit N]

THE RULES (`robots.txt`, 200, 688 B, 2026-12-22): `*` refuses only `/rss/` and asks for `Crawl-delay: 1`; fifteen
named crawlers are refused everything, neither of our names among them. Our `Pace` keeps 2 s, longer than the 1 s
asked. Claude-User.

THE TERMS: `/` links no terms, conditions or privacy page (footer: RSS, Jobs, Contact Us): `none-found`.

THE ROUTE: `/jobs/<country>` lists 50 jobs a page, each a `data-jobId` block with the job's page, title, employer,
contract, place and an age («3d ago»). The pager links `?page=N`; the adapter walks to the lowest-numbered page linked
and not yet read, and stops when every linked page is read. The board states no count, so the run states the pages
and the distinct jobs it read, never a total. A linked page that fails or holds no job makes the run partial. Only the
country slugs in COUNTRIES are read, never a composed one; no job page is requested.

THE RECORD: id, title, employer, contract, place, the age as the list prints it and the day it gives (`posted`, None
when the age is in months, «Nm», or years), and the job's page.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "islandjobhunt.com"
BASE = f"https://{HOST}"
# slug → ISO2, as `/` links them (2026-12-22); each one run before it enters `countries:` (#404).
# `dominican-republic` and `suriname` are linked too and were run (2026-12-22): 1 of 99 and 1 of 84 jobs placed in
# the country, the rest in the United States (keyword matches) — not a national list, so not read.
COUNTRIES = {"aruba": "AW", "bahamas": "BS", "barbados": "BB", "guyana": "GY", "jamaica": "JM",
             "st-kitts-nevis": "KN", "st-lucia": "LC", "trinidad-tobago": "TT"}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
ITEM_RE = re.compile(r'data-jobId="(\d+)"')
# «Nm» is MONTHS here: the list runs newest first and «1m ago» follows «4w ago» (measured 2026-12-22).
AGE_RE = re.compile(r"^(\d+)\s*(h|d|w|m|y)\s+ago$")
MAX_PAGES = 80
OLD_DAYS = 30
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[islandjobhunt] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if parts.path not in {f"/jobs/{s}" for s in COUNTRIES} or not re.fullmatch(r"(?:page=[1-9]\d*)?", parts.query):
        die(f"{url}: only a country list of the table and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # the host asks 1 s; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def posted(age, on):
    m = AGE_RE.match(age or "")
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2)
    days = {"h": n // 24, "d": n, "w": 7 * n}.get(unit)
    return None if days is None else (on - dt.timedelta(days=days)).isoformat()


def items(page):
    """The job blocks of a page: each from its `data-jobId` to the next one, the last to the pager."""
    cut = page.find('class="pagination')
    body = page if cut < 0 else page[:cut]
    st = [(m.start(), m.group(1)) for m in ITEM_RE.finditer(body)]
    return [(jid, body[s:(st[i + 1][0] if i + 1 < len(st) else len(body))]) for i, (s, jid) in enumerate(st)]


def record(jid, block, iso2, on):
    link = re.search(rf'<a class="job-details-link" href="(/jobs/{jid}[^"]*)"\s*>(.*?)</a>', block, re.S)
    if not link or not text(link.group(2)):
        return None
    links = [(re.search(r'href="([^"]*)"', tag), text(inner)) for tag, inner in
             re.findall(r'(<a\b[^>]*class="job-info-link-item[^"]*"[^>]*>)(.*?)</a>', block, re.S)]
    links = [(h.group(1) if h else "", t) for h, t in links if t]
    employer = next((t for h, t in links if h.startswith("/companies/")), None)
    info = [t for h, t in links if not h.startswith("/companies/")]
    place = next((x for x in info if re.search(r", [A-Z]{2}$", x)), None)
    kind = next((x for x in info if x != place), None)
    age = re.search(r'class="d-md-inline[^"]*"[^>]*>(.*?)<', block, re.S)
    age = text(age.group(1)) if age else None
    url = BASE + link.group(1)
    return {"source": "islandjobhunt", "country": iso2, "ledger_id": f"islandjobhunt:{jid}", "id": jid,
            "title": text(link.group(2)), "employer": employer, "contract": kind,
            "place": place, "age": age, "posted": posted(age, on), "url": url}


def cmd_list(a):
    if a.country not in COUNTRIES:
        die(f"--country {a.country}: not in the table ({', '.join(sorted(COUNTRIES))}) — never composed", EXIT_REFUSED)
    iso2, path, on = COUNTRIES[a.country], f"/jobs/{a.country}", today()
    linked, read, seen, failed = {1}, set(), set(), []
    emitted = bad = old = undated = 0
    while linked - read and len(read) < MAX_PAGES:
        n = min(linked - read)
        read.add(n)
        url = BASE + path + ("" if n == 1 else f"?page={n}")
        code, page = request(url)
        if code != 200:
            failed.append(f"page {n} ({code})")
            continue
        got = items(page)
        if not got:
            failed.append(f"page {n} (no job)")
            continue
        linked |= {int(x) for x in re.findall(rf'href="(?:{re.escape(BASE)})?{re.escape(path)}\?page=(\d+)"', page)}
        for jid, block in got:
            if jid in seen:
                continue
            seen.add(jid)
            r = record(jid, block, iso2, on)
            if r is None:
                bad += 1
                continue
            m = AGE_RE.match(r["age"] or "")
            if not m:
                undated += 1
            elif m.group(2) in ("m", "y") or (on - dt.date.fromisoformat(r["posted"])).days > OLD_DAYS:
                old += 1                                # «1mo ago» is a month at least: old, with no day
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    left = sorted(linked - read)
    note(f"{a.country}: {emitted} emitted, {bad} that do not read, {len(seen)} distinct over {len(read)} page(s); "
         "the board states no count")
    note(f"by date: {old} of {emitted + (len(seen) - emitted - bad)} posted more than {OLD_DAYS} days ago (an age in months "
         f"(«Nm») or years counts as old; it gives no day), {undated} with no age the adapter reads")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if left:
        note(f"stopped at {MAX_PAGES} pages; linked and not read: {left[:5]}…")
    if bad or failed or left:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="IslandJobHunt (Caribbean) — a country's list. Issue #2700.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="a country's list, every page its pager links")
    s.add_argument("--country", required=True, help=f"one of: {', '.join(sorted(COUNTRIES))}")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
