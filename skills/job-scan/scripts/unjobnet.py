#!/usr/bin/env python3
"""UNjobnet (`www.unjobnet.org`, worldwide): the vacancies of the UN system, the development banks, EU agencies
and international NGOs, filed under their duty station. One country's list, read over HTTP. Issue #2622.

  unjobnet.py countries
  unjobnet.py list --country <ISO2> [--limit N]

THE RULES: `*` refuses `/jd/`, `/salaryscale/` and `/go/` and nothing else; the file says in a comment «AI
assistants are ALLOWED (2026-08-26)». No crawl delay. The request goes out under Claude-User.

THE TERMS (`/terms`, read 2026-12-21): § 3 forbids «any robot, spider, scraper, crawler, or other automated
means to access, monitor, copy, or extract data from the Service, except for public search engines operating
within our published robots.txt directives». The same publisher's rules file allows AI assistants in words, and
the owner's rule (Q52) takes the more permissive of the two: `permitted-in-writing`, on by default.

THE ROUTE: `/countries` shows one card per country with jobs: its link (`/countries/<slug>`), its flag (ISO2), its
name and «N jobs». `countries` prints those cards; `list --country SO` takes the link from the card whose flag
is SO — a country the index does not show is refused, a path is never composed. Each
country page embeds its list as JSON (`jobs: [...]`, 20 a page) and a `pager` (`total`, `next`); `next` is
followed as the page writes it. Records are counted against `total`: a shortfall is exit 6.

THE RECORD: `JobID`, the title, the organisation, the places as written, the ISO2 codes of the flags the job
carries (a job may sit in several countries), grade, level, type, schedule, posted, closing date (UTC), remote.
No job page is read, and `/jd/` and `/go/` are never requested. A job the page marks expired or gone is set
aside and counted.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.unjobnet.org"
BASE = f"https://{HOST}"
INDEX = "/countries"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
CARD_RE = re.compile(r'(?s)<a href="/countries/([a-z0-9-]+)" class="country-card[^"]*">\s*<div class="fflag fflag-([A-Z]{2})\b'
                     r'.*?<div class="fw-bold[^"]*">([^<]*)</div>\s*<div class="small text-muted">([\d,]+) jobs?</div>')
JOBS_RE = re.compile(r"\bjobs\s*:\s*\[")
PAGER_RE = re.compile(r'\bpager\s*:\s*\{"')
FLAG_RE = re.compile(r"\bfflag-([A-Z]{2})\b")
MAX_PAGES = 100
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[unjobnet] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if not (parts.path == INDEX or parts.path.startswith(INDEX + "/")):
        die(f"{url}: only the country index and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no Crawl-delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def index(page):
    """The country index → {ISO2: (slug, name, stated count)}, in the page's order."""
    out = {}
    for slug, iso, name, n in CARD_RE.findall(page):
        out.setdefault(iso, (slug, htmlmod.unescape(name).strip(), int(n.replace(",", ""))))
    return out


def embedded(page, pattern, opener):
    m = pattern.search(page)
    if not m:
        return None
    start = page.index(opener, m.start())
    try:
        return json.JSONDecoder().raw_decode(page, start)[0]
    except ValueError:
        return None


def record(job):
    """One job of the embedded list → the record, or None when it cannot be named."""
    jid, title, url = str(job.get("JobID") or ""), (job.get("Title") or "").strip(), job.get("Url") or ""
    if not jid.isdigit() or not title or not url.startswith("/jobs/detail/"):
        return None
    flags = list(dict.fromkeys(FLAG_RE.findall(job.get("LocationFlags") or "")))
    closes = job.get("DeadlineUtc") or ""
    return {
        "source": "unjobnet", "country": flags[0] if flags else None, "countries": flags,
        "ledger_id": f"unjobnet:{jid}", "id": jid,
        "title": htmlmod.unescape(title), "employer": job.get("LongName") or job.get("ShortName"),
        "organisation": job.get("ShortName"), "places": job.get("CitiesCountries"),
        "grade": job.get("GradeLabel") or None, "level": job.get("Level"), "contract": job.get("AppType"),
        "schedule": job.get("WorkSchedule"),
        "posted": (job.get("DatePosted") or "")[:10] or None,
        "closes": closes[:10] if re.match(r"\d{4}-\d\d-\d\d", closes) else None,
        "remote": bool(job.get("IsRemote")), "url": BASE + url,
    }


def read_index():
    code, page = request(BASE + INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}")
    slugs = index(page)
    if not slugs:
        die(f"{INDEX}: no country link read — the page has changed")
    return slugs


def cmd_countries(a):
    slugs = read_index()
    for iso, (slug, name, n) in slugs.items():
        print(f"{iso}\t{slug}\t{name}\t{n}")
    note(f"{len(slugs)} countries linked by {INDEX}")


def cmd_list(a):
    slugs = read_index()
    iso = a.country.upper()
    if iso not in slugs:
        die(f"{a.country!r}: no card on {INDEX} today ({len(slugs)} countries; `countries` lists them)", EXIT_REFUSED)
    slug, name, stated = slugs[iso]
    url, seen, emitted, aside, bad, total, pages = f"{BASE}{INDEX}/{slug}", set(), 0, 0, 0, None, 0
    while url and pages < MAX_PAGES:
        code, page = request(url)
        pages += 1
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        jobs, pager = embedded(page, JOBS_RE, "["), embedded(page, PAGER_RE, "{")
        if jobs is None or not isinstance(pager, dict):
            die(f"{url}: no embedded list or pager — the page has changed", EXIT_PARTIAL)
        if total is None:
            total = pager.get("total")
        for job in jobs:
            r = record(job)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if job.get("IsExpired") or job.get("IsGone"):
                aside += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        url = pager.get("next") or None
    note(f"{iso} ({name}, index «{stated} jobs»): {emitted} emitted, {aside} expired or gone, {bad} that do not read, "
         f"{len(seen)} distinct over {pages} page(s); the page states {total}")
    note("the country's own page and its pager; no job page is read.")
    if bad or url or not isinstance(total, int) or len(seen) + bad != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="UNjobnet — one country's list of UN and international vacancies. Issue #2622.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("countries", help=f"the slugs {INDEX} links (1 request)")
    s.set_defaults(fn=cmd_countries)
    s = sub.add_parser("list", help="one country's list (1 request for the index, 1 per page of 20)")
    s.add_argument("--country", required=True, help="an ISO2 code that `countries` shows, e.g. SO")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
