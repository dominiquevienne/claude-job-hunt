#!/usr/bin/env python3
"""Airswift (`www.airswift.com/jobs`) — a recruiter for energy, mining and infrastructure, worldwide.

  airswift.py list [--location PLACE] [--pages N] [--limit N]

THE LIST (#2783): `/jobs` is server-rendered, 24 cards a page, the pager `?page_num=N`, and the
page states its own count: «Found 795 jobs on 33 pages» (2026-12-23). Each card carries the
contract type, the day published, the place «City, Region, Country», the title and
`/jobs/<slug>-<numeric id>`.

THE FILTER: the page's search form is a GET with a free-text `location` (Q88: a GET form with no
side effect is a reading). `?location=Papua+New+Guinea` answered «Found 6 jobs on 1 page», all
in Port Moresby (2026-12-23 11:45:19Z): the filter reduces. **But an unrecognised place answers
«Found 0» too** (`zzqxv notaplace`, 11:46:46Z), so a zero under `--location` is not a witness
that the country has none, and the run says so. A card whose place does not contain the text
asked is counted and named; a filtered page where NO card matches is a filter that did not
filter, and the run stops.

WHERE IT STOPS: at the last page the site states, or at `--pages` (40 by default), said on the
run. Read to the end, the distinct ads are held against the stated count: fewer is partial.

THE RULES: `User-agent: *`, only HubSpot preview and form paths refused, read 2026-12-23. THE
TERMS: the root links none, only a privacy and cookie policy with no clause on automated access
(`none-found`, 2026-12-23).

THE RECORD: address `/jobs/<slug>-<id>` (never opened), title, place and the country read from
its last part, contract type, and the day published.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.airswift.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
MAX_PAGES = 40

FOUND = re.compile(r"Found\s+([\d,]+)\s+jobs?\s+on\s+([\d,]+)\s+pages?")
CARD = re.compile(r'<article class="c-card-job-item">(.*?)</article>', re.S)
HREF = re.compile(r'<p class="c-card-job-item__title">\s*<a href="/jobs/([a-z0-9-]+-(\d{5,9}))"\s*>(.*?)</a>', re.S)
PLACE = re.compile(r'<p class="c-card-job-item__location">(.*?)</p>', re.S)
DAY = re.compile(r'alt="Date Published"\s*/?>\s*([^<]+?)\s*</p>')
KIND = re.compile(r'alt="Employment Type"\s*/?>\s*([^<]+?)\s*</p>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place", "country", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[airswift] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(n, location=None):
    q = {}
    if location:
        q["location"] = location
    if n > 1:
        q["page_num"] = n
    return LIST + ("?" + urllib.parse.urlencode(q) if q else "")


def is_list_page(url):
    """True for `/jobs`, with at most `location` and `page_num`, and nothing else."""
    p = urllib.parse.urlsplit(url)
    if (p.scheme, p.netloc, p.path, p.fragment) != ("https", HOST, "/jobs", ""):
        return False
    q = urllib.parse.parse_qsl(p.query, keep_blank_values=True)
    keys = [k for k, _ in q]
    if len(keys) != len(set(keys)) or not set(keys) <= {"location", "page_num"}:
        return False
    return all(re.fullmatch(r"[2-9]|[1-9]\d{1,2}", v) for k, v in q if k == "page_num")


def fetch(url):
    if not is_list_page(url):
        die(f"{url}: not a page of the jobs list — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def place(raw):
    """«Port Moresby, National Capital District, Papua New Guinea» from the card, spaces before commas removed."""
    t = text(raw)
    return re.sub(r"\s+,", ",", t) if t else None


def day(raw):
    try:
        return datetime.datetime.strptime((raw or "").strip(), "%d %b %Y").date()
    except ValueError:
        return None


def stated(body):
    """`(jobs, pages)` the page states, or None."""
    m = FOUND.search(body or "")
    return (int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))) if m else None


def cards(body):
    """`[record or None]` of the page, in order: None for a card that does not read."""
    out = []
    for c in CARD.findall(body or ""):
        h, p, d, k = HREF.search(c), PLACE.search(c), DAY.search(c), KIND.search(c)
        where = place(p.group(1)) if p else None
        posted = day(d.group(1)) if d else None
        title = text(h.group(3)) if h else None
        if not (h and title and where and posted):
            out.append(None)
            continue
        out.append(record(h.group(1), h.group(2), title, where, posted, text(k.group(1)) if k else None))
    return out


def record(slug, ident, title, where, posted, kind):
    return {
        "source": "airswift", "ledger_id": f"airswift:{ident}", "id": ident,
        "url": f"{BASE}/jobs/{slug}", "title": title, "employer": None, "agency": "Airswift",
        "place": where, "country": where.rsplit(",", 1)[-1].strip(),
        "employment_type": kind, "posted": posted.isoformat(),
    }


def cmd_list(a, get=fetch):
    loc = (a.location or "").strip() or None
    out, seen, broken, outside, n = [], set(), 0, [], 0
    total = pages = None
    for n in range(1, a.pages + 1):
        url = page_url(n, loc)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        s = stated(body)
        if s is None:
            die(f"{url}: HTTP 200 and no «Found N jobs on P pages» — the page changed.")
        if n == 1:
            total, pages = s
        found = cards(body)
        if not found:
            if total:
                die(f"{url}: the site states {total} job(s) and the page shows no card — the cards changed shape.")
            break
        page_rows = [r for r in found if r]
        broken += len(found) - len(page_rows)
        if loc:
            far = [r for r in page_rows if loc.casefold() not in r["place"].casefold()]
            if page_rows and len(far) == len(page_rows):
                die(f"{url}: filtered on {loc!r} and none of its {len(page_rows)} card(s) is there "
                    f"({far[0]['place']!r} first) — the filter did not filter.")
            outside += [r["place"] for r in far]
        for r in page_rows:
            if r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        if n >= pages:
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    where = f" in {loc!r}" if loc else ""
    note(f"{len(out)} job(s) read{where} on {n} page(s); the site states {total} on {pages} page(s)"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if loc and total == 0:
        note(f"the site answers «Found 0» for {loc!r} — and it answers 0 for a place it does not know too "
             f"(measured 2026-12-23), so this zero does not show that {loc!r} has no job.")
    if outside:
        note(f"{len(outside)} card(s) outside {loc!r} kept, as the site matched them: {sorted(set(outside))[:3]}.")
    if broken:
        note(f"{broken} card(s) did not read (no address, title, place or day).")
        sys.exit(EXIT_PARTIAL)
    if pages and n < pages:
        note(f"stopped at the --pages bound ({a.pages}) of {pages}: partial by design, said.")
        return
    if total is not None and len(out) < total:
        note(f"{len(out)} read of the {total} the site states: {total - len(out)} missing.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Airswift: the jobs list, whole or filtered by place.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the jobs list, against the count it states")
    s_.add_argument("--location", help="the site's own free-text place filter, e.g. «Papua New Guinea»")
    s_.add_argument("--pages", type=int, default=MAX_PAGES, help=f"page bound (default {MAX_PAGES})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        die("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
