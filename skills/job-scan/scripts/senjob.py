#!/usr/bin/env python3
"""Senjob (Senegal) — the public list of current job offers on `senjob.com/sn/` (#2921).

  senjob.py jobs [--max-pages N] [--limit N]

THE LIST

`/sn/offres-d-emploi.php` («Offres en cours») is server-rendered HTML. Each offer is a table row
`<tr style="height:70px; …">` holding the offer link (`/sn/jobseekers/<slug>_e_<n>.html`, the
title inside it), the place, and two hidden ISO dates the page prints beside its short ones:
`<span style="display:none;">2026-12-24</span>24 Déc.` after «Publié:», and the same for
«Expire:». The pager links `/sn/offres-d-emploi.php?page=N`; the adapter reads a next page only
when the current page links it. No login, key or token.

Measured 2026-12-26 on ONE list page, the only page fetched while building this adapter: 40
rows, each with its link, title, place and both ISO dates (published 2026-12-01 to 12-25,
expiring 2026-12-26 to 2027-01-20); a pager linking pages 2 to 6 and 8. **The site states no
total**, so a run says how many it read on how many pages. A block «À LA UNE» above the list
repeats three promoted offers, one of them on page 1; it is not read, the list carries them.
**No adapter run was made against the host.**

An offer whose expiry is before today (UTC, Senegal's time all year) is not emitted; the list is
«en cours», so this should be rare, and the summary counts it. The employer is not on the list
and is not read; no description is carried. An e-mail address or a telephone number in a title
is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): the page cap reached while a next page is still linked, a list page after the
first that did not answer 200 or carried no row, or a row with no link or no title. A first page
with no row is a misreading, never an empty board.

The rules (2026-12-25): `robots.txt` groups `*` and `googlebot`; `*` refuses CV areas, account
and confirmation pages, and `/abonnes/prix.html`, and nothing on `/sn/offres-d-emploi.php` (with
or without `?page=N`), which is permitted with `certain: True`. No `Crawl-delay`: the 2 s are
ours. Terms: `no-clause` (see the card).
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "senjob.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/sn/offres-d-emploi.php"
PAGE_CAP = 20
SOURCE_NAME = "Senjob"

ROW_SPLIT = re.compile(r'<tr style="height:70px;')
LINK = re.compile(r'<a href="(https://senjob\.com/sn/jobseekers/[^"]+_e_(\d+)\.html)"[^>]*>(.*?)</a>', re.S)
PLACE = re.compile(r'glyphicon-map-marker[^>]*></span>(.*?)</span>', re.S)
PUBLISHED = re.compile(r'Publi(?:&eacute;|é):\s*</span>\s*<span style="display:none;">\s*(\d{4}-\d{2}-\d{2})\s*</span>')
EXPIRES = re.compile(r'<span style="display:none;">\s*(\d{4}-\d{2}-\d{2})\s*</span>\s*<span[^>]*>\s*Expire:')

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every row of every list page the pager links, up to PAGE_CAP, less those
# whose expiry is past.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[senjob] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-SN,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def links_page(html, n):
    return f'href="/sn/offres-d-emploi.php?page={n}"' in (html or "")


def rows(html):
    """The offer rows of a list page, each cut at its `</tr>`."""
    return [r.split("</tr>")[0] for r in ROW_SPLIT.split(html or "")[1:]]


def record(row):
    """One row → a record, or None when it has no link or no title."""
    m = LINK.search(row)
    if not m:
        return None
    url, num, title = m.group(1), m.group(2), scrub(text(m.group(3)))
    if not title:
        return None
    pm, em, lm = PUBLISHED.search(row), EXPIRES.search(row), PLACE.search(row)
    return declare({
        "source": "senjob",
        "country": "SN",
        "ledger_id": f"senjob:{num}", "id": num,
        "url": url,
        "title": title,
        "employer": None,
        "location": (text(lm.group(1)) or None) if lm else None,
        "posted": pm.group(1) if pm else None,
        "closes": em.group(1) if em else None,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    cap = a.max_pages or PAGE_CAP
    seen, partial, unread, past, emitted, n = set(), [], 0, 0, 0, 1
    while True:
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"list page {n} answered {code}")
            break
        found = rows(body)
        if not found:
            if n == 1:
                die(f"{url}: no offer row in {len(body or '')} characters — a misreading, not an "
                    f"empty board.", EXIT_PARTIAL)
            partial.append(f"list page {n} carried no row")
            break
        for row in found:
            r = record(row)
            if r is None:
                unread += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if r["closes"] and r["closes"] < today:
                past += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            break
        if not links_page(body, n + 1):
            break
        if n >= cap:
            partial.append(f"page cap {cap} reached with page {n + 1} still linked")
            break
        n += 1
    if unread:
        partial.append(f"{unread} row(s) with no link or no title")
    note(f"{emitted} offer(s) emitted. {len(seen)} read on {n} list page(s), {past} past their "
         f"expiry (today {today}, UTC); the site states no total.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Senjob (Senegal): the public list of current offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every current offer on the list")
    j.add_argument("--max-pages", type=int, help=f"a safety budget (default {PAGE_CAP})")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
