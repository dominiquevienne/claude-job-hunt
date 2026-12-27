#!/usr/bin/env python3
"""Taf4All — the Congo-Brazzaville job list of a pan-African aggregator (`www.taf4all.fr`, #2947).

  taf4all.py jobs [--country congo-brazzaville] [--max-pages N] [--limit N]

THE LIST

`/emploi/<pays>` is a Next.js page rendered on the server. Its `__NEXT_DATA__` carries
`props.pageProps`: `total`, `page`, `nbPages` and `jobs`, 100 a page, each with `id`, `title`,
`company`, `city`, `country`, `published_at`, `scraped_at` and `expires_at`. Each job is linked
on the page as `/offre/<id>-<slug>`, and the page links its next pages as `?page=N`; the adapter
reads a next page only when the current one links it. No login, key or token.

Measured 2026-12-26 on `/emploi/congo-brazzaville`, with `/emploi` (the index of 27 countries)
the only other page fetched while building this adapter: `total` 349, `nbPages` 4, 100 jobs on
page 1, all 100 in Congo-Brazzaville, all 100 linked, all with a company and an `expires_at`;
published 2026-12-15 to 2026-12-24. The index said 331 for the same country at 02:16:50Z, the
page 349 at 02:17:10Z: two counters, not one. **No adapter run was made against the host.**

AN AGGREGATOR: every job carries `scraped_at`, so Taf4All collects adverts it did not receive.
The records say so (`aggregated: true`); the original source is not named on the list.

A job whose `expires_at` is before now (UTC) is not emitted, and the summary counts it. No
description is carried. An e-mail address or a telephone number in a title is withheld and
declared (`contacts_withheld`).

PARTIAL (exit 6): the page cap reached while a next page is still linked, a later page that did
not answer 200 or carried no job, a job with no title or no link on the page, or a walk that
ended more than one page (100) short of `total`. A first page with no job is a misreading, never
an empty board.

The rules (2026-12-25): `robots.txt` opens `/` to `*` and refuses `/api/` (but `/api/sitemap`)
and `/*?mode=test`; `/emploi/<pays>` and `?page=N` are permitted with `certain: True`. The
`Crawl-delay: 10` in the file is in the SemrushBot and AhrefsBot groups only; the 2 s are ours.
Terms: `no-clause` (see the card).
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.taf4all.fr"
BASE = f"https://{HOST}"
# Only the countries a reading has exercised (2026-12-26). The site lists 27.
COUNTRIES = {"congo-brazzaville": "CG"}
PAGE_CAP = 10
PER_PAGE = 100
SOURCE_NAME = "Taf4All"

NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every job emitted.
# **SCOPE: every job of every page the country's list links, up to PAGE_CAP, less the expired.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[taf4all] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr;q=0.9"})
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


def page_url(slug, n):
    return f"{BASE}/emploi/{slug}" + ("" if n == 1 else f"?page={n}")


def props(html):
    """`props.pageProps` from `__NEXT_DATA__`, or None."""
    m = NEXT_DATA.search(html or "")
    if not m:
        return None
    try:
        return json.loads(m.group(1))["props"]["pageProps"]
    except (ValueError, KeyError, TypeError):
        return None


def links(html):
    """{id: link} for every job the page links as `/offre/<id>-<slug>`."""
    out = {}
    for link, num in re.findall(r'href="(/offre/(\d+)-[^"/?#]*)"', html or ""):
        out.setdefault(num, link)
    return out


def links_page(html, slug, n):
    return f'href="/emploi/{slug}?page={n}"' in (html or "")


def instant(s):
    try:
        t = datetime.datetime.fromisoformat(str(s or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def _txt(v):
    return re.sub(r"\s+", " ", v).strip() or None if isinstance(v, str) else None


def record(job, linked, cc):
    """One job → a record, or None when it has no title or no link on the page."""
    num = str(job.get("id") or "")
    title = _txt(job.get("title"))
    if not title or not re.fullmatch(r"\d+", num) or num not in linked:
        return None
    pub, exp = instant(job.get("published_at")), instant(job.get("expires_at"))
    return declare({
        "source": "taf4all",
        "country": cc,
        "ledger_id": f"taf4all:{num}", "id": num,
        "url": BASE + linked[num],
        "title": scrub(title),
        "employer": scrub(_txt(job.get("company"))) or None,
        "location": _txt(job.get("city")),
        "posted": pub.astimezone(datetime.timezone.utc).date().isoformat() if pub else None,
        "closes": exp.astimezone(datetime.timezone.utc).date().isoformat() if exp else None,
        "aggregated": True,
        "published_by": SOURCE_NAME,
    }), exp


def cmd_jobs(a, get=fetch, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    slug = a.country
    cc = COUNTRIES[slug]
    cap = a.max_pages or PAGE_CAP
    seen, partial, total, unread, past, emitted, n = set(), [], None, 0, 0, 0, 1
    while True:
        url = page_url(slug, n)
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"list page {n} answered {code}")
            break
        pp = props(body)
        jobs = (pp or {}).get("jobs") or []
        if not jobs:
            if n == 1:
                die(f"{url}: no job in `__NEXT_DATA__` from {len(body or '')} characters — a misreading, "
                    f"not an empty board.", EXIT_PARTIAL)
            partial.append(f"list page {n} carried no job")
            break
        if total is None and isinstance(pp.get("total"), int):
            total = pp["total"]
        linked = links(body)
        for job in jobs:
            num = str(job.get("id") or "")
            if num in seen:
                continue
            seen.add(num)
            got = record(job, linked, cc)
            if got is None:
                unread += 1
                continue
            r, exp = got
            if exp and exp < now:
                past += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            break
        if not links_page(body, slug, n + 1):
            break
        if n >= cap:
            partial.append(f"page cap {cap} reached with page {n + 1} still linked")
            break
        n += 1
    if unread:
        partial.append(f"{unread} job(s) with no title or no link on the page")
    if not a.limit and not partial and isinstance(total, int) and total - len(seen) > PER_PAGE:
        partial.append(f"{len(seen)} jobs read against {total} stated")
    note(f"{emitted} job(s) emitted for {slug}. {len(seen)} read on {n} list page(s) against "
         f"{total if total is not None else 'no'} stated, {past} past their `expires_at`. "
         f"An aggregator: every record says `aggregated: true`.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Taf4All: one country's job list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every job on the country's list whose expiry is not past")
    j.add_argument("--country", default="congo-brazzaville", choices=sorted(COUNTRIES))
    j.add_argument("--max-pages", type=int, help=f"a safety budget (default {PAGE_CAP})")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
