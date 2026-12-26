#!/usr/bin/env python3
"""WiiJob — the public list of job offers on `wiijob.com/offres-emploi/` (#2948).

  wiijob.py jobs [--limit N]

THE LIST

`/offres-emploi/` is a WordPress page (Superio theme, WP Job Manager post type `job_listing`).
It states «Afficher 1 – 10 des N résultats» and renders each offer as
`<article id="post-<id>" class="… job_listing …">`: the title link `/offre-emploi/<slug>/`, the
trade (`category-job`), the place (`job-location`) and the contract (`type-job`). The next page
`/offres-emploi/page/N/` is followed only when the page links it. No login, key or token.

Measured 2026-12-26 on the one page fetched while building this adapter: «1 – 10 des 18
résultats», 10 articles, a link to `page/2/`; every offer in **Dakar**, with WiiJob's own icon as
the logo and no employer named on the card. The Atlas had placed the board under DR Congo; the
offers read are in Senegal, so `country` is SN when the place is a Senegalese city the adapter
knows, and null otherwise (the place is carried). **No adapter run was made against the host.**

The employer is not on the card, so `employer` is null. No description is carried. An e-mail
address or a telephone number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): an article with no title link, a linked page that fails, a page cap reached
with a next page still linked, or fewer offers than the first page states. A first page with no
article is a misreading, never an empty board.

The rules (2026-12-25): `robots.txt` is Yoast's open block (`Disallow:` empty) for `*`. No
`Crawl-delay`; the adapter paces itself at 2 s.
Terms: `no-clause` (see the card).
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "wiijob.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/offres-emploi/"
SOURCE_NAME = "WiiJob"
PAGE_CAP = 20

ARTICLE = re.compile(r'<article id="post-(\d+)" class="[^"]*\bjob_listing\b[^"]*"[^>]*>(.*?)</article>', re.S)
TITLE = re.compile(r'<h2 class="job-title"><a href="(https://wiijob\.com/offre-emploi/[^"?#]+)"[^>]*>(.*?)</a>', re.S)
# Bounded by the div: a block with no link must not borrow the next block's.
CATEGORY = re.compile(r'<div class="category-job">(?:(?!</div>).)*?<a [^>]*>(.*?)</a>', re.S)
PLACE = re.compile(r'<div class="job-location">(?:(?!</div>).)*?<a [^>]*>(.*?)</a>', re.S)
CONTRACT = re.compile(r'<a class="type-job"[^>]*>(.*?)</a>', re.S)
STATED = re.compile(r"des\s+(\d+)\s+résultats?")
NEXT = re.compile(r'href="(https://wiijob\.com/offres-emploi/page/(\d+)/)"')
# The places read on 2026-12-26 were all Dakar; the other cities are Senegal's regional capitals.
SN_PLACES = {"dakar", "thiès", "thies", "saint-louis", "kaolack", "ziguinchor", "touba", "mbour",
             "rufisque", "diourbel", "louga", "tambacounda", "kolda", "matam", "fatick", "kaffrine",
             "kédougou", "kedougou", "sédhiou", "sedhiou"}

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every article of the list and of each page it links, up to PAGE_CAP.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[wiijob] {msg}", file=sys.stderr)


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


def stated(html):
    m = STATED.search(text(html))
    return int(m.group(1)) if m else None


def next_page(html, n):
    """The link to page n+1 when the page carries it, else None."""
    for url, k in NEXT.findall(html or ""):
        if int(k) == n + 1:
            return url
    return None


def record(post_id, body):
    """One article → a record, or None when it has no title link."""
    m = TITLE.search(body)
    if not m:
        return None
    title = scrub(text(m.group(2)))
    if not title:
        return None
    cat, place, contract = CATEGORY.search(body), PLACE.search(body), CONTRACT.search(body)
    place = text(place.group(1)) if place else None
    return declare({
        "source": "wiijob",
        "country": "SN" if place and place.lower() in SN_PLACES else None,
        "ledger_id": f"wiijob:{post_id}", "id": post_id,
        "url": m.group(1),
        "title": title,
        "employer": None, "employer_named": False,
        "location": place,
        "trade": text(cat.group(1)) if cat else None,
        "contract": text(contract.group(1)) if contract else None,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    url, n, total, partial, pages = LIST, 1, None, [], 0
    seen, unread, emitted = set(), 0, 0
    while url:
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"page {n} ({url}) answered HTTP {code}")
            break
        pages += 1
        arts = ARTICLE.findall(body or "")
        if n == 1:
            if not arts:
                die(f"{url}: no offer article in {len(body or '')} characters — a misreading, not an "
                    f"empty board.", EXIT_PARTIAL)
            total = stated(body)
        for post_id, art in arts:
            if post_id in seen:
                continue
            seen.add(post_id)
            r = record(post_id, art)
            if r is None:
                unread += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        url = next_page(body, n)
        if url and n >= PAGE_CAP:
            partial.append(f"stopped at the page cap ({PAGE_CAP}) with page {n + 1} still linked")
            break
        n += 1
    if unread:
        partial.append(f"{unread} article(s) with no title link")
    if total is not None and len(seen) < total and not partial:
        partial.append(f"{len(seen)} offer(s) read against {total} stated")
    note(f"{emitted} offer(s) emitted. {len(seen)} read on {pages} page(s) against "
         f"{total if total is not None else 'no'} stated.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="WiiJob: the public list of job offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer on the list and the pages it links")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
