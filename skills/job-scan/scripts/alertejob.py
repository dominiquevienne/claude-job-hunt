#!/usr/bin/env python3
"""Alerte Job (`alertejob.org`, West Africa): a job-offer platform run from Ouagadougou, with jobs in Burkina Faso,
Senegal, Côte d'Ivoire, Togo and their neighbours. Its list and the pager the list writes, read over HTTP. Issue #2624.

  alertejob.py list [--limit N]

THE RULES: `robots.txt` answers 200 with an empty body (2026-12-21): no rules. The request goes out under
Claude-User.

THE TERMS (`/terms/`, read 2026-12-21): the four sections are lorem ipsum, the theme's placeholder. Read, and no
clause: `no-clause`.

THE ROUTE: `/job-list/` states «Showing 1 – 10 of N results» and links pages `/job-list/page/<n>/`. Each page's
own links name the pages; the next one read is the lowest-numbered page linked and not yet read, so no path is
composed. The distinct jobs are counted against N: a shortfall is exit 6.

THE RECORD: each card (`<article id="post-<id>" … job_listing …>`) gives the title, the job page (`/job/<id>/` or
`/job/<slug>/`), the categories, the locations («Burkina Faso», «Sénégal»… and «AFRIQUE»), the contract type. No
employer name and no date are on the card, and no job page is read. `countries` holds the ISO2 codes of the location
names below; `country` is the code when there is exactly one, else null. A name not in the table stays in
`locations` and is said in the run's note.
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

HOST = "alertejob.org"
BASE = f"https://{HOST}"
LIST = "/job-list/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
ARTICLE_RE = re.compile(r'(?s)<article id="post-(\d+)" class="[^"]*\bjob_listing\b[^"]*"[^>]*>(.*?)</article>')
TITLE_RE = re.compile(r'(?s)<h2 class="job-title"><a href="(https://alertejob\.org/job/[^"/?#]+/)"[^>]*>(.*?)</a>')
# The location names the list used on 2026-12-21; «AFRIQUE» is the site's catch-all, not a country.
ISO2 = {"Burkina Faso": "BF", "Sénégal": "SN", "Côte d'Ivoire": "CI", "Togo": "TG", "Niger": "NE", "Mali": "ML",
        "Bénin": "BJ", "Éthiopie": "ET"}
REGION = {"AFRIQUE"}
TOTAL_RE = re.compile(r'class="results-count">.*?\bof\s+([\d,]+)\s+results?', re.S)
PAGE_RE = re.compile(r'href="https://alertejob\.org/job-list/page/(\d+)/"')
MAX_PAGES = 200
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[alertejob] {msg}", file=sys.stderr)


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
    if not parts.path.startswith(LIST):
        die(f"{url}: only the list and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no rules at all; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def links_in(block, cls):
    """The anchor texts inside the `<div class="<cls> …">` of a card."""
    m = re.search(rf'(?s)<div class="{cls}\b[^"]*">(.*?)</div>', block)
    return [text(a) for a in re.findall(r"(?s)<a [^>]*>(.*?)</a>", m.group(1))] if m else []


def record(pid, block):
    """One card → the record, or None when it cannot be named."""
    m = TITLE_RE.search(block)
    if not m or not text(m.group(2)):
        return None
    locations = links_in(block, "job-location")
    codes = [ISO2[n] for n in locations if n in ISO2]
    t = re.search(r'(?s)<a class="type-job"[^>]*>(.*?)</a>', block)
    return {
        "source": "alertejob", "country": codes[0] if len(codes) == 1 else None, "countries": codes,
        "ledger_id": f"alertejob:{pid}", "id": pid,
        "title": text(m.group(2)), "employer": None,
        "categories": links_in(block, "job-category"), "locations": locations,
        "contract": text(t.group(1)) if t else None,
        "url": m.group(1),
    }


def cmd_list(a):
    url, read, linked, seen, emitted, bad, total, pages = BASE + LIST, set(), set(), set(), 0, 0, None, 0
    unknown = set()
    current = 1
    while url and pages < MAX_PAGES:
        code, page = request(url)
        pages += 1
        read.add(current)
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        if total is None:
            m = TOTAL_RE.search(page)
            if not m:
                die(f"{url}: no «of N results» — the page has changed", EXIT_PARTIAL)
            total = int(m.group(1).replace(",", ""))
        for pid, block in ARTICLE_RE.findall(page):
            r = record(pid, block)
            if r is None:
                bad += 1
                continue
            unknown.update(n for n in r["locations"] if n not in ISO2 and n not in REGION)
            if pid in seen:
                continue
            seen.add(pid)
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        linked |= {int(n) for n in PAGE_RE.findall(page)}
        left = sorted(linked - read)
        url, current = (f"{BASE}{LIST}page/{left[0]}/", left[0]) if left else (None, None)
    note(f"{emitted} emitted, {bad} that do not read, {len(seen)} distinct over {pages} page(s); the list states {total}")
    if unknown:
        note(f"location names with no ISO2 here (kept in `locations`): {', '.join(sorted(unknown))}")
    note("the list and the pages it links; no job page is read, and the cards carry no employer name and no date.")
    if bad or url or len(seen) != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Alerte Job (Burkina Faso) — the list and the pages it links. Issue #2624.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list (1 request a page of 10)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
