#!/usr/bin/env python3
"""BJemploi (Benin) — the public list of offers on `www.bjemploi.com/emplois-annonces.html` (#2935).

  bjemploi.py jobs [--limit N]

THE LIST

One server-rendered page states «N annonces en ligne» and lists them all, each in a
`<div class="div_rz_ance_gnral …">` block: the offer link `annonce-details-<n>.html` around
`<span class="ance_titre">`, the recruiter (`<span title="Recruteur: …">`), the place
(`title="Lieu d'affectation"`), the contract category, the sector, the minimum diploma, «Publiée
le» as DD/MM/YYYY and the closing date as DD-MM-YYYY. No pager. No login, key or token.

Measured 2026-12-26 on the one page fetched while building this adapter: «14 annonces en ligne»,
14 blocks, 14 offer numbers, each with a recruiter, a place, a category and both dates. The
places named included Côte d'Ivoire: the board posts outside Benin too, so `country` is null and
the place is carried. **No adapter run was made against the host.**

An offer whose closing date is before today (UTC; Benin is UTC+1, so the day may lag by an hour)
is not emitted, and the summary counts it. The description is never read. An e-mail address or a
telephone number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a block with no link or no title, or fewer blocks than the page states. A page
with no block is a misreading, never an empty board.

The rules (2026-12-25): `robots.txt` refuses to `*` six back-office scripts and directories
(`/thsari.php`, `/wouri/`, `/sourori/`, …) and opens them to named link-preview bots;
`/emplois-annonces.html` is permitted with `certain: True`. No `Crawl-delay`, and a run makes
one request. Terms: `personal-use` (see the card).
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
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.bjemploi.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/emplois-annonces.html"
SOURCE_NAME = "BJemploi"

BLOCK = re.compile(r'<div class="div_rz_ance_gnral')
LINK = re.compile(r'<a href="(annonce-details-(\d+)\.html)"><span class="ance_titre">(.*?)</span></a>', re.S)
RECRUITER = re.compile(r'<span title="Recruteur:[^"]*">(.*?)</span>', re.S)
PLACE = re.compile(r'title="Lieu d\'affectation">(.*?)</a>', re.S)
CATEGORY = re.compile(r'title="Cat(?:é|&eacute;)gorie"></i>(?:&nbsp;|\s)*<a[^>]*>(.*?)</a>', re.S)
SECTOR = re.compile(r'title="Secteur">(.*?)</a>', re.S)
PUBLISHED = re.compile(r'title="Publi(?:é|&eacute;)e le"\s*></i>\s*(\d{2})/(\d{2})/(\d{4})')
CLOSES = re.compile(r'title="Date de cl(?:ô|&ocirc;)ture"></i>\s*<b>\s*(\d{2})-(\d{2})-(\d{4})')
STATED = re.compile(r'<h3 class="ttl_gr2">\s*(\d+)\s+annonces? en ligne')

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every offer the one list page states and lists, less those closed.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bjemploi] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-BJ,fr;q=0.9"})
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


def iso(m, order):
    """A match of (DD, MM, YYYY) → 'YYYY-MM-DD' when it is a real day, else None."""
    if not m:
        return None
    d, mo, y = (m.group(i) for i in order)
    try:
        return datetime.date(int(y), int(mo), int(d)).isoformat()
    except ValueError:
        return None


def blocks(html):
    """The offer blocks of the list, each cut where its second table closes."""
    out = []
    for b in BLOCK.split(html or "")[1:]:
        end = b.find("</table>", b.find("</table>") + 1)
        out.append(b[:end] if end > 0 else b)
    return out


def _opt(rx, b):
    m = rx.search(b)
    return (text(m.group(1)) or None) if m else None


def record(b):
    """One block → a record, or None when it has no link or no title."""
    m = LINK.search(b)
    if not m:
        return None
    path, num, title = m.group(1), m.group(2), scrub(text(m.group(3)))
    if not title:
        return None
    return declare({
        "source": "bjemploi",
        "country": None,
        "ledger_id": f"bjemploi:{num}", "id": num,
        "url": f"{BASE}/{path}",
        "title": title,
        "employer": _opt(RECRUITER, b),
        "location": _opt(PLACE, b),
        "contract": _opt(CATEGORY, b),
        "sector": _opt(SECTOR, b),
        "posted": iso(PUBLISHED.search(b), (1, 2, 3)),
        "closes": iso(CLOSES.search(b), (1, 2, 3)),
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    found = blocks(body)
    if not found:
        die(f"{LIST}: no offer block in {len(body or '')} characters — a misreading, not an empty "
            f"board.", EXIT_PARTIAL)
    m = STATED.search(body)
    stated = int(m.group(1)) if m else None
    partial, seen, unread, past, emitted = [], set(), 0, 0, 0
    for b in found:
        r = record(b)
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
    if unread:
        partial.append(f"{unread} block(s) with no link or no title")
    if stated is not None and len(found) < stated:
        partial.append(f"{len(found)} block(s) on the page against {stated} stated")
    note(f"{emitted} offer(s) emitted. {len(seen)} read against "
         f"{stated if stated is not None else 'no'} stated, {past} past their closing date "
         f"(today {today}, UTC).")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="BJemploi (Benin): the public list of offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer on the list whose closing date is not past")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
