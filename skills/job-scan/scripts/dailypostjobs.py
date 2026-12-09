#!/usr/bin/env python3
"""Daily Post Jobs (`dailypostjobs.vu`, Vanuatu) — the Vanuatu Daily Post's board: its list,
against the count it states.

  dailypostjobs.py list [--limit N]

THE RULES: `dailypostjobs.vu/robots.txt` (2026-12-09): `*` — `Allow: /`, `Disallow: /admin`,
`Disallow: /application-document/`; `Sitemap: /sitemap.xml`. `/` is open (certain), no
`Crawl-delay`. The application documents are never asked for.

THE PAGE: the home page is the list — «<span data-result-count>36 vacancies</span>» and one
`<article class="job-card…" data-listing-card>` per ad, whose attributes carry `data-type`
(`full-time`, `other`…), `data-category`, `data-posted` (`2026-12-08T01:54:35`) and
`data-closing` (`2026-12-31`); inside, the title link `/vacancy/<slug>/`, `p.employer`, and a
first meta line that is the place. A card with `is-featured` is a paid placement, read like
the rest and marked. No pager at 36: the witness says whether the page held all it states.

THE RECORD: slug, url, title and employer (scrubbed of contacts), place, type, category,
`posted` (the date of `data-posted`), `closes` (`data-closing`), `featured`. Logos never leave.

AGAINST WOK I KIK (#1864, which links this board's ads as «Open DP»): on 2026-12-09 it carried
24 of the 36; the ads only here, and the posting date, type and category on every ad, are what
this script adds (#1866).

THE WITNESS: the distinct ads read against «N vacancies» — equal, short or over.

Measured for #1866, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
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

HOST = "dailypostjobs.vu"
BASE = "https://dailypostjobs.vu"
RETRY_WAIT = 10
sleep = time.sleep
CARD = re.compile(r'<article class="job-card([^"]*)" data-listing-card([^>]*)>')
ATTR = re.compile(r'data-(type|category|posted|closing)="([^"]*)"')
LINK = re.compile(r'<a class="job-card-link" href="(/vacancy/([^"/]+)/)">(.*?)</a>', re.S)
EMPLOYER = re.compile(r'<p class="employer">(.*?)</p>', re.S)
PLACE = re.compile(r'<span>(?:<svg.*?</svg>)?(.*?)</span>', re.S)  # the card's first span is its meta line's
STATED = re.compile(r'data-result-count>\s*(\d+)\s+vacanc(?:y|ies)\s*<')
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# VU: +678 and seven-digit numbers (ITU plan) — the common body, and a bare 7 (#1829)
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dailypostjobs] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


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


def cards(body):
    marks = list(CARD.finditer(body or ""))
    return [(m.group(1), m.group(2), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def day(value):
    m = DAY.match(value or "")
    return m.group(0) if m else None


def record(classes, attrs, block):
    link = LINK.search(block)
    if not link:
        return None
    a = dict(ATTR.findall(attrs))
    title, t1 = scrub(text(link.group(3)) or None)
    emp = EMPLOYER.search(block)
    employer, t2 = scrub(text(emp.group(1)) or None if emp else None)
    took = t1 + t2
    place = PLACE.search(block)
    r = {"source": "dailypostjobs", "country": "VU", "ledger_id": f"dailypostjobs:{link.group(2)}", "id": link.group(2),
         "url": BASE + link.group(1), "title": title, "employer": employer,
         "place": text(place.group(1)) or None if place else None,
         "type": a.get("type") or None, "category": a.get("category") or None,
         "posted": day(a.get("posted")), "closes": day(a.get("closing")),
         "featured": "is-featured" in classes.split()}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    url = BASE + "/"
    code, body = get(url)
    found = cards(body) if code == 200 else []
    if code == 200 and not found and not STATED.search(body or ""):
        sleep(RETRY_WAIT)
        code, body = get(url)
        found = cards(body) if code == 200 else []
    if code != 200:
        die(f"{url}: HTTP {code} — the page is the list.")
    m = STATED.search(body)
    stated = int(m.group(1)) if m else None
    if not found and stated != 0:
        die(f"{url}: no card and no stated zero — the page changed shape.")
    rows, unread = {}, 0
    for classes, attrs, block in found:
        r = record(classes, attrs, block)
        if r is None:
            unread += 1
        elif r["id"] not in rows:
            rows[r["id"]] = r
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    if stated is None:
        verdict = "the page states no count"
    elif len(out) == stated:
        verdict = f"the page states {stated} — equal"
    else:
        verdict = f"the page states {stated} — **{'short' if len(out) < stated else 'over'} by {abs(stated - len(out))}**"
    note(f"{len(found)} card(s), {len(out)} distinct ad(s) read"
         + (f", **{unread} card(s) unreadable**" if unread else "") + f"; {verdict}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if unread or (stated is not None and len(out) < stated):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Daily Post Jobs (Vanuatu) — the board's list against its stated count; no logo, no application document.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every ad on the list")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
