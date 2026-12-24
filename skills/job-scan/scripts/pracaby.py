#!/usr/bin/env python3
"""Belarus, Praca.by — the newest vacancies its own sitemap lists, each read from its JobPosting (#1783).

  pracaby.py list [--ads N] [--limit N]

OFF BY DEFAULT: the publisher refuses automated reading in writing (§ 7.7, below). Nothing is sent, not even for the
rules, until the user writes `boards.praca-by.terms_acknowledged: true` in their own config (owner, 2026-12-10/11).

THE ROUTE: `robots.txt` refuses the board's lists (`/search/vacancies`, `/region/vacancies`, `/*?$`) and declares
`/sitemap.xml`. Its file `sitemap-card-vacancies.xml.gz` lists the current vacancy cards — 9 634 on 2026-12-23 at
15:45:03Z, each `https://praca.by/vacancy/<id>/` with a `lastmod`; the archive lives in other files. ONE request for
that file, then the newest cards by `lastmod`, one page each, up to `--ads` (default 40) at the host's pace. The bound
is said on every run against the count the sitemap lists. Only `/vacancy/<id>/` addresses are ever kept from the
sitemap: no résumé, organisation or catalogue page is asked.

THE RECORD, from the page's schema.org `JobPosting` (in an `@graph`, behind `//<!--`): id, address, title, employer
(the graph's `Organization` the posting names), place, country BY, posted and closing day, employment type, salary
and its currency. The description is not kept.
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
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

HOST = "praca.by"
SITEMAP = f"https://{HOST}/sitemap-card-vacancies.xml.gz"
ADS = 40

REFUSED = {"board": "praca-by", "host": "praca.by", "by": "terms", "clause": "§ 7.7",
           "says": "Не допускается использование программных средств (скриптов, роботов) для считывания или сбора "
                   "информации (данных) из Системы.",
           "means": "the use of software (scripts, robots) to read or collect information (data) from the System is "
                    "not allowed.",
           "note": "the user agreement says the same at § 5.1.11",
           "at": "https://praca.by/info/soglasheniye-ob-ispolzovanii-portala/", "read": "2026-12-10"}

VACANCY = re.compile(r"https://praca\.by/vacancy/(\d{1,9})/")
_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[praca-by] {msg}", file=sys.stderr)


def is_asked(url):
    """The only two shapes this script ever sends: the sitemap file and a vacancy card."""
    return url == SITEMAP or VACANCY.fullmatch(url or "") is not None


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
        die(f"{url}: neither the vacancy sitemap nor a vacancy card — never sent", EXIT_REFUSED)
    return a


def fetch(url, raw=False):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            data = r.read()
            return r.getcode(), (data if raw else decode_body(data, r.headers)[0])
    except urllib.error.HTTPError as e:
        return e.code, b"" if raw else ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def cards(data):
    """`(vacancy cards [(lastmod, id, url)] newest first, other addresses skipped)` from the sitemap file."""
    try:
        xml = decode_body(data)[0]      # un-gzips the `.gz` file itself
    except (OSError, EOFError, ValueError):
        return None, 0
    if "<urlset" not in xml:
        return None, 0
    out, other = [], 0
    for blk in re.findall(r"<url>(.*?)</url>", xml, re.S):
        loc = (re.search(r"<loc>\s*(\S+?)\s*</loc>", blk) or [0, ""])[1]
        m = VACANCY.fullmatch(loc)
        if not m:
            other += 1
            continue
        out.append(((re.search(r"<lastmod>\s*(\S+?)\s*</lastmod>", blk) or [0, ""])[1], m.group(1), loc))
    out.sort(key=lambda c: c[0], reverse=True)    # stable: the file's own order within a day
    return out, other


def posting(body):
    """`(JobPosting, {@id: node})` from the page's JSON-LD, or `(None, {})`."""
    for x in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', body or "", re.S):
        x = re.sub(r"^\s*//\s*<!--|//\s*-->\s*$", "", x.strip())
        try:
            j = json.loads(x)
        except ValueError:
            continue
        nodes = j.get("@graph", [j]) if isinstance(j, dict) else j if isinstance(j, list) else []
        nodes = [n for n in nodes if isinstance(n, dict)]
        for n in nodes:
            if n.get("@type") == "JobPosting":
                return n, {k.get("@id"): k for k in nodes if k.get("@id")}
    return None, {}


def text(s):
    if not isinstance(s, str):
        return None
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))).strip() or None


def day(s):
    return s[:10] if isinstance(s, str) and re.match(r"\d{4}-\d{2}-\d{2}", s) else None


def record(ident, url, body):
    jp, byid = posting(body)
    if jp is None or not text(jp.get("title")):
        return None
    org = jp.get("hiringOrganization") or {}
    org = byid.get(org.get("@id"), org) if isinstance(org, dict) else {}
    addr = ((jp.get("jobLocation") or {}).get("address") or {}) if isinstance(jp.get("jobLocation"), dict) else {}
    place = ", ".join(p for p in (text(addr.get("addressLocality")), text(addr.get("addressRegion"))) if p) or None
    pay = jp.get("baseSalary") if isinstance(jp.get("baseSalary"), dict) else {}
    v = pay.get("value") if isinstance(pay.get("value"), dict) else {}
    lo = v.get("minValue", v.get("value"))
    hi = v.get("maxValue", v.get("value"))
    lo, hi = (x if isinstance(x, (int, float)) and not isinstance(x, bool) else None for x in (lo, hi))
    numeric = lo is not None or hi is not None
    kind = jp.get("employmentType")
    return {
        "source": "praca-by", "ledger_id": f"praca-by:{ident}", "id": ident, "url": url,
        "title": text(jp.get("title")), "employer": text(org.get("name")), "place": place,
        "country": "BY", "posted": day(jp.get("datePosted")), "closes": day(jp.get("validThrough")),
        "employment": ", ".join(kind) if isinstance(kind, list) else kind,
        "salary_min": lo, "salary_max": hi,
        "salary_currency": pay.get("currency") if numeric else None,
        "salary_period": v.get("unitText") if numeric else None,
    }


def cmd_list(a, get=fetch, today=None):
    today = today or dt.datetime.now(dt.timezone.utc).date().isoformat()
    if a.ads < 1:
        die("--ads: at least 1.", EXIT_REFUSED)
    code, data = get(SITEMAP, raw=True)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}")
    listed, other = cards(data)
    if listed is None:
        die(f"{SITEMAP}: HTTP 200 and no readable sitemap — the file changed.")
    out, broken, closed, asked = [], 0, 0, 0
    for _lm, ident, url in listed[:a.ads]:
        asked += 1
        code, body = get(url)
        r = record(ident, url, body) if code == 200 else None
        if r is None:
            broken += 1
            continue
        if r["closes"] and r["closes"] < today:
            closed += 1
            continue
        out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the sitemap lists {len(listed)} vacancy card(s); the newest {asked} by lastmod were read (--ads {a.ads}), "
         f"{len(out)} emitted" + (f", {closed} past their closing day" if closed else "")
         + (f"; {other} other address(es) in the file, never asked" if other else "")
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (an HTTP error or no JobPosting with a title).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Belarus, Praca.by: the newest vacancies its sitemap lists.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest vacancy cards of the sitemap, read one by one up to --ads")
    s_.add_argument("--ads", type=int, default=ADS)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
