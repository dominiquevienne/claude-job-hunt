#!/usr/bin/env python3
"""ANPE Togo — the Agence nationale pour l'emploi's public list of job offers.

  anpetogo.py jobs [--limit N]

THE LIST (#2516)

`anpetogo.org/offres` is server-rendered HTML. Each card links `/offres/<slug>`, and the list
links its next page as `/offres?page=N`. On 2026-12-19 it showed «16 offres disponibles», 12 on
page 1 and 4 on page 2. No login, key or token is involved.

**Each offer page carries one schema.org `JobPosting`** (`identifier.value`, `datePosted`,
`validThrough`, `hiringOrganization`, `jobLocation.address.addressCountry`). The adapter reads
the list pages until no next page is linked (at most PAGE_CAP), then each offer's page, and emits
one record per `JobPosting` whose `validThrough` is not past. An offer with no `validThrough` (5 of
16 on 2026-12-19, posted in 2026-08 and 2026-09 and still listed) is emitted with `closes: null`:
the list still shows it, and the summary counts it. `addressCountry` is the site's own field. It
said «TG» for a post in Vienna, and «XX», never passed on, for an unset country. Togo keeps UTC all year, so
«today» is the UTC date.

`url` is the `anpetogo.org` page that was read. The `JobPosting`'s own `url` and the page's
canonical name `anpetogo.net`, a host this adapter never requests.

PARTIAL (exit 6): the page cap reached while a next page is still linked, a list or offer page
that did not answer 200, or an offer page with no readable `JobPosting`. A list page with no offer
at all is a misreading, never an empty board.

The rules: `robots.txt` is `*` with `Allow: /`, and refuses `/admin/`, `/api/`, `/recherche`,
`/*?q=`, `/*?*q=` and the two account areas (2026-12-19). `/offres`, `/offres?page=N` and
`/offres/<slug>` are permitted. No `Crawl-delay`: 2 s are ours. Terms: the legal notice
(`/p/mentions-legales`) forbids commercial reproduction without permission and allows quoting
«à des fins d'information, avec mention de la source». No clause names automation
(`personal-use`). Every record names its source, and no description is carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _ldjson import one, label, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "anpetogo.org"
BASE = f"https://{HOST}"
LIST = f"{BASE}/offres"
PAGE_CAP = 10
# The site writes `addressCountry: "XX"` when the post's country is not set (measured 2026-12-19
# on two UN postings). It is a placeholder, not a code, and is never passed on.
UNKNOWN_CC = {"XX", "ZZ"}
SOURCE_NAME = "ANPE Togo (Agence nationale pour l'emploi)"

OFFER_RE = re.compile(r'href="(?:https://anpetogo\.org)?/offres/([a-z0-9][a-z0-9-]*)"')

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every offer the public list links, across its pages up to PAGE_CAP, less
# those whose `validThrough` is past.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[anpetogo] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-TG,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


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


def offers(html):
    """The offer slugs a list page links, in page order, each once."""
    seen = []
    for s in OFFER_RE.findall(html or ""):
        if s not in seen:
            seen.append(s)
    return seen


def links_page(html, n):
    return f'href="/offres?page={n}"' in (html or "") or f'href="{LIST}?page={n}"' in (html or "")


def utc_day(s):
    """An ISO 8601 instant → its UTC date 'YYYY-MM-DD', or None."""
    try:
        t = datetime.datetime.fromisoformat(str(s or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    return t.astimezone(datetime.timezone.utc).date().isoformat()


def record(jp, slug):
    """One `JobPosting` → a record, or None when it has no title."""
    title = scrub(label(jp.get("title")))
    if not title:
        return None
    ident = label(one(jp.get("identifier")), "value") or label(jp.get("identifier"))
    key = ident if ident and re.fullmatch(r"[\w-]+", ident) else slug
    cc = label(one(one(jp.get("jobLocation")).get("address")), "addressCountry")
    return declare({
        "source": "anpetogo",
        "country": cc.upper() if cc and re.fullmatch(r"[A-Za-z]{2}", cc) and cc.upper() not in UNKNOWN_CC else None,
        "ledger_id": f"anpetogo:{key}", "id": key,
        "url": f"{LIST}/{slug}",
        "title": title,
        "employer": scrub(label(jp.get("hiringOrganization"))) or None,
        "posted": utc_day(jp.get("datePosted")),
        "closes": utc_day(jp.get("validThrough")),
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    slugs, partial, n = [], [], 1
    while True:
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"list page {n} answered {code}")
            break
        found = offers(body)
        if not found:
            die(f"{url}: no offer linked — a misreading, not an empty board.", EXIT_PARTIAL)
        slugs += [s for s in found if s not in slugs]
        if not links_page(body, n + 1):
            break
        if n >= PAGE_CAP:
            partial.append(f"page cap {PAGE_CAP} reached with page {n + 1} still linked")
            break
        n += 1
    emitted, past, failed, unread, undated = 0, 0, 0, 0, 0
    for slug in slugs:
        if a.limit and emitted >= a.limit:
            break
        code, body = get(f"{LIST}/{slug}")
        if code != 200:
            failed += 1
            continue
        jp = next(iter(postings(body)), None)
        r = record(jp, slug) if jp else None
        if r is None:
            unread += 1
            continue
        if r["closes"] and r["closes"] < today:
            past += 1
            continue
        undated += r["closes"] is None
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if failed:
        partial.append(f"{failed} offer page(s) did not answer 200")
    if unread:
        partial.append(f"{unread} offer page(s) with no readable JobPosting")
    note(f"{emitted} offer(s) emitted. {len(slugs)} linked on {n} list page(s), {past} past their "
         f"`validThrough` (today {today}, UTC), {undated} emitted with no `validThrough`.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="ANPE Togo: the public list of job offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer whose deadline is not past")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
