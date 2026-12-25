#!/usr/bin/env python3
"""Advance Africa (`www.advance-africa.com`): a pan-African site of jobs and scholarships with one page per country,
read on that page alone — each job link states its own deadline. Issue #2825.

  advanceafrica.py list --country SS|ET|KE|MW|NG|RW|ZA|TZ|UG|ZM [--limit N]

THE RULES (`robots.txt`, 200, 1 754 B, 2026-12-23): the `*` group refuses `/cgi-bin/`, `/bin/`, `/dyn/`, `/objects/`,
`/help/` and PDFs; the country pages are open. The 30 s crawl delays are written for bingbot, msnbot and others, not
for `*`; 2 s is ours, and one page is read per run.

THE TERMS: the home page links no terms, conditions or legal page (`none-found`, 2026-12-23).

THE PAGE: the home page links `/Jobs-in-<Country>.html`. That page groups job links under «Daily Jobs in <Country> -
<weekday> <date>» and mixes them with scholarships, awards and grants. **A job link is one whose own text reads
«<title> Jobs[ in <Country>] - Apply by <day> <Month> <year>»**; a link without «Jobs» before «- Apply by» (an award, a
fellowship) is not a job and is not read as one. The deadline is the link's own; a job past it is counted and not
emitted. The job's own page is never fetched.

THE WITNESS: none is stated; the job links read are counted, with how many are past their deadline.

THE RECORD: the page slug (the ledger key), the job page, the title as the link writes it (without «Jobs in
<Country>»), the deadline, the country.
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

HOST = "www.advance-africa.com"
BASE = f"https://{HOST}"
COUNTRIES = {"SS": ("South-Sudan", "South Sudan"), "ET": ("Ethiopia", "Ethiopia"), "KE": ("Kenya", "Kenya"),
             "MW": ("Malawi", "Malawi"), "NG": ("Nigeria", "Nigeria"), "RW": ("Rwanda", "Rwanda"),
             "ZA": ("South-Africa", "South Africa"), "TZ": ("Tanzania", "Tanzania"), "UG": ("Uganda", "Uganda"),
             "ZM": ("Zambia", "Zambia")}
# the pages the home page links and a run read with >= 1 open job (2026-12-23); Ghana's read 2, both past: not declared
MONTHS = {m[:3].lower(): i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July",
                                                  "August", "September", "October", "November", "December"), 1)}
LINK_RE = re.compile(r'(?s)<a\b[^>]*href="(https://www\.advance-africa\.com/([a-z0-9][a-z0-9-]*)\.html)"[^>]*>(.*?)</a>')
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}
UNREAD = []   # the deadlines as written that did not read, named in the run's note


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[advanceafrica] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def page_url(cc):
    return f"{BASE}/Jobs-in-{COUNTRIES[cc][0]}.html"


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    if url not in {page_url(cc) for cc in COUNTRIES}:
        die(f"{url}: only a country page this adapter names is read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written for `*`; 2 s is ours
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


def job_re(name):
    return re.compile(r"^(.*?)\s+Jobs(?:\s+in\s+" + re.escape(name) + r")?\s*[-\u2013]\s*Apply by\s+(\d{1,2})(?:st|nd|rd|th)?"
                      r"\s+([A-Z][a-z]+)\s+(\d{4})$")


def deadline(day, month, year):
    """The month by its first three letters: the site writes «Janury» and «Janua» (Kenya, 2026-12-23). A word that is
    no month («Apply») does not read."""
    mon = MONTHS.get(month[:3].lower()) if len(month) >= 3 else None
    try:
        return dt.date(int(year), mon, int(day)).isoformat() if mon else None
    except ValueError:
        return None


def jobs(page, cc):
    rx, out = job_re(COUNTRIES[cc][1]), []
    for url, slug, inner in LINK_RE.findall(page or ""):
        m = rx.match(text(inner))
        if not m:
            continue
        stated = f"{m.group(2)} {m.group(3)} {m.group(4)}"
        closes = deadline(m.group(2), m.group(3), m.group(4))
        if closes is None:
            UNREAD.append(stated)
        out.append({"source": "advanceafrica", "country": cc, "ledger_id": f"advanceafrica:{slug}", "id": slug,
                    "url": url, "title": m.group(1).strip() or None, "closes": closes})
    return out


def cmd_list(a):
    cc = a.country.upper()
    if cc not in COUNTRIES:
        die(f"--country {a.country}: only {', '.join(COUNTRIES)} are exercised", EXIT_REFUSED)
    url, on = page_url(cc), today().isoformat()
    code, page = request(url)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL)
    found = jobs(page, cc)
    if not found:
        die(f"{url}: HTTP 200 but no «… Jobs - Apply by <date>» link — INDETERMINATE, not a zero.", EXIT_PARTIAL)
    seen, emitted, past, undated = set(), 0, 0, 0
    for r in found:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["closes"] is None:
            undated += 1
            continue
        if r["closes"] < on:
            past += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{url}: {len(seen)} job link(s) read — the page states no total; {emitted} emitted, {past} past their "
         f"deadline (not emitted), {undated} with a deadline that does not read")
    if undated:
        note(f"deadlines that do not read, as written: {', '.join(repr(x) for x in UNREAD[:5])}")
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Advance Africa — a country page's job links, by their own deadline. Issue #2825.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the country page's job links still open")
    s.add_argument("--country", required=True, help=" | ".join(COUNTRIES))
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
