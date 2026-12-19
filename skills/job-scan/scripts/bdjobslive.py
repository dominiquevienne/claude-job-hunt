#!/usr/bin/env python3
"""BDJobs Live — a national Bangladeshi job board (`www.bdjobslive.com`, not `bdjobs.com`).

  bdjobslive.py jobs [--limit N] [--max-ads N]

OFF BY DEFAULT (#2176, `shared/setup.md` §5j)

The terms of use (§ 2) forbid to «Use any automated means to access the site or collect data from
the site». By the owner's rule of 2026-12-10/11 (Q46, Q48), the board runs only once the user has
written `boards.bdjobslive.terms_acknowledged: true` in their own `config.yml`. Until then this
script exits 7 before any request, `robots.txt` included, and says the clause.

THE ROUTE

`robots.txt` (2026-12-19) names one group, `*`, with no rule and no `Crawl-delay`, and a sitemap
index at `/sitemap.xml`. Its `/sitemap-jobs.xml` listed **559 adverts** on 2026-12-19, every one
under `/bdjobs-details/<slug>`, with a `lastmod`. Each advert page (about 1 MB) carries one
schema.org `JobPosting`: `identifier.value`, `datePosted`, `validThrough`, `hiringOrganization`,
`jobLocation`.

**The run reads the sitemap, then the advert pages in order of `lastmod`, newest first, at most
`--max-ads` (default 60).** That is a SELECTION, and the summary line says how many of the sitemap's
adverts it left unread. An advert is emitted while its `validThrough` instant is still ahead.
`validThrough` is midnight in Dhaka (`18:00:00Z`, UTC+6), so `closes` is the Dhaka date of the
last second before it.

**The trap on the card:** the site's «vacancies» count posts, not adverts. One record is one
advert page, whatever number of posts it offers.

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

BOARD = "bdjobslive"
HOST = "www.bdjobslive.com"
BASE = f"https://{HOST}"
SITEMAP = f"{BASE}/sitemap-jobs.xml"
MAX_ADS = 60
SOURCE_NAME = "BDJobs Live"
DHAKA = datetime.timezone(datetime.timedelta(hours=6))

REFUSED = {"board": "bdjobslive", "host": "www.bdjobslive.com", "by": "terms", "clause": "§ 2, Prohibited uses",
           "says": "Use any automated means to access the site or collect data from the site",
           "at": "https://www.bdjobslive.com/cms/Terms-Conditions", "read": "2026-12-10"}

URL_RE = re.compile(r"<url>\s*<loc>\s*(https://www\.bdjobslive\.com/bdjobs-details/[^<\s]+)\s*</loc>"
                    r"(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every advert
# emitted. **SCOPE: the `--max-ads` newest adverts of `sitemap-jobs.xml` by `lastmod` (60 by
# default, of 559 on 2026-12-19), less those whose `validThrough` has passed; and only once the
# user has written `boards.bdjobslive.terms_acknowledged: true`.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bdjobslive] {msg}", file=sys.stderr)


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
    """The sitemap's advert URLs, newest `lastmod` first, each once."""
    seen, rows = set(), []
    for i, (u, lm) in enumerate(URL_RE.findall(xml or "")):
        if u not in seen:
            seen.add(u)
            rows.append((instant(lm) or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc), -i, u))
    return [u for _, _, u in sorted(rows, reverse=True)]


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
    urls = adverts(body)
    if not urls:
        die(f"{SITEMAP}: no advert listed — a misreading, not an empty board.", EXIT_PARTIAL)
    cap = a.max_ads if a.max_ads is not None else MAX_ADS
    chosen = urls[:cap]
    emitted, past, failed, unread = 0, 0, 0, 0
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
        if until is not None and until <= now:
            past += 1
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} advert(s) emitted. {len(urls)} in the sitemap, the {len(chosen)} newest selected "
         f"(--max-ads {cap}), {len(urls) - len(chosen)} left unread by that choice; {past} past their `validThrough`.")
    partial = []
    if failed:
        partial.append(f"{failed} advert page(s) did not answer 200")
    if unread:
        partial.append(f"{unread} advert page(s) with no readable JobPosting")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="BDJobs Live (Bangladesh): the newest adverts of its sitemap. Off by default.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the newest adverts whose deadline is still ahead")
    j.add_argument("--limit", type=int)
    j.add_argument("--max-ads", type=int, help=f"advert pages read, newest first (default {MAX_ADS})")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
