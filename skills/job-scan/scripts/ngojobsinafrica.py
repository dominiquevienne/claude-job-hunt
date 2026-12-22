#!/usr/bin/env python3
"""NGO Jobs in Africa (`ngojobsinafrica.com`, pan-African): non-governmental organisations' vacancies, one page per
country (`/job-location/<country>/`), read over HTTP. Issue #2711.

  ngojobsinafrica.py list --country central-african-republic [--limit N]

THE RULES (`robots.txt`, 200, 107 B, 2026-12-22): `*` refuses `/admin` and `/login` only; a sitemap is declared;
no crawl delay. 2 s is ours. Claude-User.

THE TERMS (`/terms-and-conditions/`, linked from `/`, 2026-12-22): nothing on robots, scraping, automated access or
AI; they let a subscriber redistribute the alerts. `no-clause`.

THE ROUTE: a country page lists its jobs as `<article class="loadmore-item noo_job …">` blocks, each with its job
page, title, organisation, contract, location and a `<time datetime>` that carries the posting and closing dates
(«December 21, 2026 - January 12, 2027»). The page states no count. The list is a WordPress «load more» list: when
more jobs exist than the page shows, the theme renders a load-more control, which this adapter does not follow — so
a page that renders one is a partial run (exit 6), never a full one. A job whose closing date has passed is counted
and not emitted; one with no closing date posted more than 60 days ago is emitted and counted as likely stale. Only the slugs in COUNTRIES are read, never a composed one; no job page is requested.

THE RECORD: the job page (also the id), title, organisation, contract, location, posted and closing dates.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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

HOST = "ngojobsinafrica.com"
BASE = f"https://{HOST}"
# slug → ISO2, as the site's own pages link them; each one run before it enters `countries:` (#404).
COUNTRIES = {"central-african-republic": "CF"}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
ART_RE = re.compile(r'(?s)<article class="loadmore-item[^"]*\bnoo_job\b[^"]*"[^>]*>(.*?)</article>')
MORE_RE = re.compile(r'class="[^"]*\bloadmore-action\b|class="[^"]*\bbtn-loadmore\b|>\s*Load [Mm]ore\s*<')
DATE_RE = re.compile(r"([A-Z][a-z]+ \d{1,2}, \d{4})")
STALE_DAYS = 60
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ngojobsinafrica] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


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
    if parts.query or parts.path not in {f"/job-location/{s}/" for s in COUNTRIES}:
        die(f"{url}: only a country page of the table is read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def day(s):
    try:
        return dt.datetime.strptime(s, "%B %d, %Y").date().isoformat()
    except ValueError:
        return None


def record(block, iso2):
    link = re.search(r'<h2 class="loop-item-title">\s*<a href="(https://ngojobsinafrica\.com/job/[^"]+)"[^>]*>(.*?)</a>',
                     block, re.S)
    if not link or not text(link.group(2)):
        return None

    def span(cls):
        m = re.search(rf'<span class="{cls}">(.*?)</span>\s*(?=<span class="|</p>|</div>)', block, re.S)
        return text(m.group(1)) or None if m else None
    when = re.search(r'<time class="entry-date"[^>]*>(.*?)</time>', block, re.S)
    dates = [day(d) for d in DATE_RE.findall(text(when.group(1)) if when else "")]
    return {"source": "ngojobsinafrica", "country": iso2, "ledger_id": f"ngojobsinafrica:{link.group(1)}",
            "id": link.group(1), "title": text(link.group(2)), "employer": span("job-company"),
            "contract": span("job-type"), "place": span("job-location"),
            "posted": dates[0] if dates else None, "closes": dates[1] if len(dates) > 1 else None, "url": link.group(1)}


def cmd_list(a):
    if a.country not in COUNTRIES:
        die(f"--country {a.country}: not in the table ({', '.join(sorted(COUNTRIES))}) — never composed", EXIT_REFUSED)
    iso2, url, on = COUNTRIES[a.country], f"{BASE}/job-location/{a.country}/", today().isoformat()
    code, page = request(url)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL)
    blocks = ART_RE.findall(page)
    if not blocks:
        size = f"{len(page):,}".replace(",", " ")
        die(f"{url}: HTTP 200, {size} characters, no job block — the page changed shape, or the country has no job; "
            "INDETERMINATE, not a zero.", EXIT_PARTIAL)
    seen, emitted, bad, closed, undated, stale = set(), 0, 0, 0, 0, 0
    for block in blocks:
        r = record(block, iso2)
        if r is None:
            bad += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["closes"] and r["closes"] < on:
            closed += 1
            continue
        if not r["closes"]:
            undated += 1
            if r["posted"] and (today() - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
                stale += 1                      # emitted all the same, and said: the pilote's rule for weak boards
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    more = bool(MORE_RE.search(page))
    note(f"{a.country}: {len(seen)} distinct on the page, {emitted} emitted, {closed} past their closing date (not "
         f"emitted), {undated} with no closing date ({stale} of them posted more than {STALE_DAYS} days ago, emitted and "
         f"likely stale), {bad} that do not read; the page states no count")
    if more:
        note("the page renders a «load more» control: more jobs exist than it shows, and they are not read")
    if bad or more:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="NGO Jobs in Africa — a country's page. Issue #2711.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="a country's page of NGO jobs")
    s.add_argument("--country", required=True, help=f"one of: {', '.join(sorted(COUNTRIES))}")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
