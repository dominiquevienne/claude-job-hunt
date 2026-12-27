#!/usr/bin/env python3
"""Malipages (Mali) — the job offers of `malipages.com`, read through the contract-type pages its
declared sitemap names (#2940).

  malipages.py jobs [--pages N] [--limit N]

THE WAY IN

The site links no main job list (2026-12-26). `robots.txt` declares `sitemap_index.xml` (Yoast),
which names `job_listing_type-sitemap.xml`: the contract-type pages of the WP Job Manager offers,
`/type-emplois/<type>/` (pilot's ruling of 2026-12-26, Q-d: the declared sitemap index first).
Each type page is a server-rendered list: «N offres trouvées», ten
`<li class="list-item … job_listing … status-<status> …">` a page, `page/N/` linked.

Each card: the title link `/emplois/<slug>/`, the contract badge, the company
(`list-item-company`), the place (`list-item-location`), «Publié le» with
`<time datetime="YYYY-MM-DD">`, and «Date limite: DD/MM/YYYY». The list **includes expired
offers** (`status-expired`), which are never emitted.

Measured 2026-12-26: the type sitemap (03:47:04Z) names three types — `avis-de-formation`
(training notices, not job offers: never read), `cdd` and `stage`. `/type-emplois/cdd/`
(03:47:18Z, 86 004 B): «2275 offres trouvées», 10 cards, the first `status-publish`, the next two
`status-expired`, a link to `page/2/`. **No adapter run was made against the host.**

A DECLARED SAMPLE: the stated totals count expired offers, so a run reads `--pages` pages of each
type (default 3, newest first) and says so; it is never the board. `country` is ML. An e-mail
address or a telephone number in a title or a company is withheld and declared.

PARTIAL (exit 6): a type page that fails, or a card with no title link. A type sitemap that names
no type, or a first type page with no card, is a misreading.

The rules (2026-12-25): `robots.txt` opens `/` to both our tokens; no `Crawl-delay`; the adapter
paces itself at 2 s. Terms: `no-clause` (see the card).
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

HOST = "www.malipages.com"
BASE = f"https://{HOST}"
INDEX = f"{BASE}/sitemap_index.xml"     # as `robots.txt` declares it
SOURCE_NAME = "Malipages"
DEFAULT_PAGES = 3
NOT_JOBS = {"avis-de-formation"}        # training notices, not job offers

LOC = re.compile(r"<loc>\s*([^<]+?)\s*</loc>")
TYPE_MAP = re.compile(r"^https://www\.malipages\.com/job_listing_type-sitemap\d*\.xml$")
TYPE_PAGE = re.compile(r"^https://www\.malipages\.com/type-emplois/([a-z0-9-]+)/$")
CARD = re.compile(r'<li class="list-item[^"]*\bjob_listing\b[^"]*\bstatus-([a-z]+)\b[^"]*"[^>]*>(.*?)</li>', re.S)
TITLE = re.compile(r'<p class="list-item-title">\s*<a href="(https://www\.malipages\.com/emplois/([^"/?#]+)/)">(.*?)</a>', re.S)
COMPANY = re.compile(r'<span class="list-item-company">(.*?)</span>', re.S)
PLACE = re.compile(r'<p class="list-item-location">(.*?)</p>', re.S)
BADGE = re.compile(r'<span class="list-item-tag item-badge[^"]*">(.*?)</span>', re.S)
POSTED = re.compile(r'<time datetime="(\d{4}-\d{2}-\d{2})">')
DEADLINE = re.compile(r"Date limite:\s*(\d{2})/(\d{2})/(\d{4})")
STATED = re.compile(r"(\d+)\s+offres? trouvées?")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: a declared sample — `--pages` pages of each contract type, expired left out.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[malipages] {msg}", file=sys.stderr)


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
    _pace.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml", "Accept-Language": "fr-ML,fr;q=0.9"})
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


def next_page(html, type_url, n):
    url = f"{type_url}page/{n + 1}/"
    return url if f'href="{url}"' in (html or "") else None


def record(body):
    """One card's inside → a record, or None when it has no title link."""
    m = TITLE.search(body)
    if not m:
        return None
    title = scrub(text(m.group(3)))
    if not title:
        return None
    cm, pm, bm, dm, lm = (COMPANY.search(body), PLACE.search(body), BADGE.search(body),
                          POSTED.search(body), DEADLINE.search(body))
    try:
        closes = datetime.date(int(lm.group(3)), int(lm.group(2)), int(lm.group(1))).isoformat() if lm else None
    except ValueError:
        closes = None
    return declare({
        "source": "malipages",
        "country": "ML",
        "ledger_id": f"malipages:{m.group(2)}", "id": m.group(2),
        "url": m.group(1),
        "title": title,
        "employer": (scrub(text(cm.group(1))) or None) if cm else None,
        "location": text(pm.group(1)) or None if pm else None,
        "contract": text(bm.group(1)) or None if bm else None,
        "posted": dm.group(1) if dm else None,
        "closes": closes,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    pages = a.pages if a.pages and a.pages > 0 else DEFAULT_PAGES
    code, index = get(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}")
    maps = [u for u in dict.fromkeys(LOC.findall(index or "")) if TYPE_MAP.match(u)]
    types = []
    for url in maps:
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        types += [u for u in LOC.findall(body or "") if TYPE_PAGE.match(u)]
    types = [u for u in dict.fromkeys(types) if TYPE_PAGE.match(u).group(1) not in NOT_JOBS]
    if not types:
        die(f"{INDEX}: no contract-type page named — a misreading.", EXIT_PARTIAL)
    partial, seen, unread, expired, emitted, stated = [], set(), 0, 0, 0, {}
    for type_url in types:
        url, n = type_url, 1
        while url and n <= pages:
            code, body = get(url)
            if code != 200:
                partial.append(f"{url} answered HTTP {code}")
                break
            cards = CARD.findall(body or "")
            if n == 1:
                if not cards:
                    partial.append(f"{type_url}: no card on the first page — a misreading")
                    break
                sm = STATED.search(text(body))
                stated[TYPE_PAGE.match(type_url).group(1)] = int(sm.group(1)) if sm else None
            for status, inner in cards:
                r = record(inner)
                if r is None:
                    unread += 1
                    continue
                if r["id"] in seen:
                    continue
                seen.add(r["id"])
                if status != "publish" or (r["closes"] and r["closes"] < today.isoformat()):
                    expired += 1
                    continue
                if a.limit and emitted >= a.limit:
                    continue
                print(json.dumps(r, ensure_ascii=False))
                emitted += 1
            url = next_page(body, type_url, n)
            n += 1
    if unread:
        partial.append(f"{unread} card(s) with no title link")
    said = ", ".join(f"{k} {v if v is not None else '?'}" for k, v in stated.items())
    note(f"{emitted} offer(s) emitted. {len(seen)} read on at most {pages} page(s) of each type ({said} stated, "
         f"expired included), {expired} expired or past their deadline — a declared sample, never the board.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Malipages (Mali): job offers by contract type, a declared sample.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help=f"the first --pages pages of each contract type (default {DEFAULT_PAGES})")
    j.add_argument("--pages", type=int, default=DEFAULT_PAGES)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
