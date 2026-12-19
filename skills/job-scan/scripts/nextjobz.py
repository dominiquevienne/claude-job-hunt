#!/usr/bin/env python3
"""NextJobz — a national Bangladeshi job board (`nextjobz.com.bd`).

  nextjobz.py jobs [--limit N] [--max-ads N] [--max-gov N]

OFF BY DEFAULT (#2175, `shared/setup.md` §5j)

The terms of use (§ 9) forbid to «Use automated scraping tools without written permission». By
the owner's rule of 2026-12-10/11 (Q46, Q48), the board runs only once the user has written
`boards.nextjobz.terms_acknowledged: true` in their own `config.yml`. Until then this script exits
7 before any request, `robots.txt` included, and says the clause.

THE ROUTE

`robots.txt` (2026-12-19) is `*` with `Allow: /` and refuses the account areas, `/search`,
`/job-search` and `/api/`; no `Crawl-delay`. It names `/sitemap-job-details.xml`, which listed
**1 171 adverts** on 2026-12-19: **1 071 under `/jobs/<slug>`, each with a `lastmod`, and 100 under
`/gov-jobs/<slug>`, with none.** Each advert page (about 300 KB) carries one schema.org `JobPosting`:
`identifier.value`, `datePosted`, `validThrough`, `hiringOrganization`, `jobLocation`.

**The list page `/jobs` is never read:** its HTML says «No jobs found», an empty shell filled by
script, not a zero.

**A run reads two SELECTIONS, each said in the summary line:** the `--max-ads` newest `/jobs/`
adverts by `lastmod` (60 by default), and the first `--max-gov` `/gov-jobs/` adverts in the
sitemap's own order (20 by default), since those carry no date. An advert is emitted while its
`validThrough` instant is still ahead; `closes` is the Dhaka date of the last second before it.

**Two traps.** The site's «vacancies» count posts, not adverts: one record is one advert page.
And the board holds test postings: on 2026-12-19 the oldest `/jobs/` advert, still open, was
published by an employer named «Test». An advert whose employer is exactly «Test» is counted and
not emitted.

PARTIAL (exit 6): an advert page that does not answer 200, or one with no readable `JobPosting`.
A sitemap with no advert is a misreading, never an empty board.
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

import _refusal
import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _ldjson import one, label, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

BOARD = "nextjobz"
HOST = "nextjobz.com.bd"
BASE = f"https://{HOST}"
SITEMAP = f"{BASE}/sitemap-job-details.xml"
MAX_ADS = 60
MAX_GOV = 20
SOURCE_NAME = "NextJobz"
# Measured 2026-12-19: a posting still open whose employer is this name, a test of the board itself.
TEST_EMPLOYERS = {"test"}
DHAKA = datetime.timezone(datetime.timedelta(hours=6))

REFUSED = {"board": "nextjobz", "host": "nextjobz.com.bd", "by": "terms", "clause": "§ 9",
           "says": "Use automated scraping tools without written permission",
           "at": "https://nextjobz.com.bd/terms-of-use", "read": "2026-12-10"}

URL_RE = re.compile(r"<url>\s*<loc>\s*(https://nextjobz\.com\.bd/(jobs|gov-jobs)/[^<\s/]+)\s*</loc>"
                    r"(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every advert
# emitted. **SCOPE: the `--max-ads` newest `/jobs/` adverts of `sitemap-job-details.xml` by
# `lastmod` (60 by default, of 1 071 on 2026-12-19) and its first `--max-gov` `/gov-jobs/` adverts
# (20 of 100), less those whose `validThrough` has passed and the test postings; and only once
# the user has written `boards.nextjobz.terms_acknowledged: true`.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nextjobz] {msg}", file=sys.stderr)


def gate(url):
    """The guard, under this board's name: only the user's key turns the written «no»."""
    _refusal.stop(REFUSED)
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
        "User-Agent": UA, "Accept": "text/html,application/xml", "Accept-Language": "en-BD,en;q=0.9"})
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


def instant(s):
    """An ISO 8601 instant → an aware datetime, or None."""
    try:
        t = datetime.datetime.fromisoformat(str(s or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def dhaka_day(t, last_second=False):
    if t is None:
        return None
    return (t - datetime.timedelta(seconds=1 if last_second else 0)).astimezone(DHAKA).date().isoformat()


def adverts(xml):
    """`(jobs, gov)`: the `/jobs/` URLs newest `lastmod` first, the `/gov-jobs/` URLs in the
    sitemap's order (they carry no date); each once."""
    seen, jobs, gov = set(), [], []
    for i, (u, kind, lm) in enumerate(URL_RE.findall(xml or "")):
        if u in seen:
            continue
        seen.add(u)
        if kind == "gov-jobs":
            gov.append(u)
        else:
            jobs.append((instant(lm) or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc), -i, u))
    return [u for _, _, u in sorted(jobs, reverse=True)], gov


def record(jp, url):
    """One `JobPosting` → a record, or None when it has no title."""
    title = scrub(label(jp.get("title")))
    if not title:
        return None
    ident = label(one(jp.get("identifier")), "value")
    key = ident if ident and re.fullmatch(r"[\w-]+", ident) else url.rsplit("/", 1)[-1]
    addr = one(one(jp.get("jobLocation")).get("address"))
    return declare({
        "source": BOARD, "country": "BD",
        "ledger_id": f"{BOARD}:{key}", "id": key,
        "url": url,
        "title": title,
        "employer": scrub(label(jp.get("hiringOrganization"))) or None,
        "location": scrub(label(addr.get("addressLocality"))) or None,
        "posted": dhaka_day(instant(jp.get("datePosted"))),
        "closes": dhaka_day(instant(jp.get("validThrough")), last_second=True),
        "published_by": SOURCE_NAME,
    }), instant(jp.get("validThrough"))


def cmd_jobs(a, get=fetch, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    code, body = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}")
    jobs, gov = adverts(body)
    if not jobs and not gov:
        die(f"{SITEMAP}: no advert listed — a misreading, not an empty board.", EXIT_PARTIAL)
    cap = a.max_ads if a.max_ads is not None else MAX_ADS
    gcap = a.max_gov if a.max_gov is not None else MAX_GOV
    chosen = jobs[:cap] + gov[:gcap]
    emitted, past, failed, unread, tests = 0, 0, 0, 0, 0
    for url in chosen:
        if a.limit and emitted >= a.limit:
            break
        code, page = get(url)
        if code != 200:
            failed += 1
            continue
        jp = next(iter(postings(page)), None)
        got = record(jp, url) if jp else None
        if got is None:
            unread += 1
            continue
        r, until = got
        if (r["employer"] or "").strip().lower() in TEST_EMPLOYERS:
            tests += 1
            continue
        if until is not None and until <= now:
            past += 1
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} advert(s) emitted. In the sitemap: {len(jobs)} under /jobs/, of which the {min(cap, len(jobs))} newest "
         f"selected (--max-ads {cap}), and {len(gov)} under /gov-jobs/, of which the first {min(gcap, len(gov))} selected "
         f"(--max-gov {gcap}); {len(jobs) + len(gov) - len(chosen)} left unread by that choice. {past} past their "
         f"`validThrough`, {tests} test posting(s) not emitted.")
    partial = []
    if failed:
        partial.append(f"{failed} advert page(s) did not answer 200")
    if unread:
        partial.append(f"{unread} advert page(s) with no readable JobPosting")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="NextJobz (Bangladesh): the newest adverts of its sitemap. Off by default.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the newest adverts whose deadline is still ahead")
    j.add_argument("--limit", type=int)
    j.add_argument("--max-ads", type=int, help=f"/jobs/ advert pages read, newest first (default {MAX_ADS})")
    j.add_argument("--max-gov", type=int, help=f"/gov-jobs/ advert pages read, in the sitemap's order (default {MAX_GOV})")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
