#!/usr/bin/env python3
"""Delucru.md (`www.delucru.md`, Moldova) — the NEWEST page only: the rest of the list is refused in writing.

  delucru.py jobs

THE FIRST PAGE, AND WHY NOT THE OTHERS

`/jobs` is rendered server-side, newest first, and the front states «Astăzi
pe site: 14430 Locuri de muncă» (2026-12-08). Its pager writes `?page=2` …
`?page=79`, and the host's rules refuse every query string in writing
(`Disallow: /*?page*`, `/*?*`): **that refusal is honoured**. No path-shaped
pagination exists, and the list is never rebuilt from the first pages of its
facets (city, category, company), which would be a permutation of the same
refused walk. So this adapter reads page 1 of `/jobs` and nothing else.

On 2026-12-08 that page held 118 adverts, 115 «Publicat azi» and 3 «Ieri»;
31 carried the VIP badge. **SCOPE: the newest page, of the N the front
states** — a run made late in the day sees that day's newest, not the board.

EACH CARD

The link `/job/<id>` (open to `*`), the title, the date the title attribute
writes («poziție vacantă de la 08.12.2026»), the place, the salary AS WRITTEN
(`650 EUR`), the employer named by the logo, and whether it is VIP. Nothing
behind `/jobs/form/` (refused) is read. No `Crawl-delay` addresses `*`; one
page is two requests, and 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.delucru.md"
ROOT = f"https://{HOST}"
LIST = f"{ROOT}/jobs"
STATED = re.compile(r"Astăzi pe site:\s*([\d\s.]+?)\s*Locuri de muncă")
ITEM_SPLIT = re.compile(r'<div\s+class="job-item')
ADVERT = re.compile(r'<a\s+class="link-job"\s+href="https://www\.delucru\.md/job/(\d+)"(?:\s+title="([^"]*)")?[^>]*>(.*?)</a>', re.S)
LOGO_ALT = re.compile(r'<div\s+class="job-compny-logo[^"]*">.*?<img[^>]*\balt="([^"]*)"', re.S)
SALARY = re.compile(r'<span\s+class="text-success-2">\s*<i[^>]*></i>\s*(.*?)</span>', re.S)
PLACE = re.compile(r'<i\s+class="ci ci-location_outline"></i>\s*(.*?)</span>', re.S)
SINCE = re.compile(r"de la (\d{2})\.(\d{2})\.(\d{4})\s*$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1501: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted. **SCOPE: the newest page of the N the
# front states; every further page is a query string the host's rules refuse (`/*?page*`).**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "delucru", "host": "www.delucru.md", "by": "terms", "clause": "the section on the platform's security",
           "says": "să utilizeze roboți, crawlere, scripturi, instrumente automate sau alte mijloace tehnice pentru "
                   "colectarea, copierea, indexarea sau extragerea datelor fără acordul scris al operatorului",
           "means": "users are forbidden to use robots, crawlers, scripts, automated tools or other technical means to "
                   "collect, copy, index or extract data without the operator's written agreement",
           "at": "https://www.delucru.md/terms-conditions", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[delucru] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    # Asked first, then refused even where the rules would open it: `/*?*` is their intent.
    if parts.query or "?" in url:
        die(f"{url}: a query string — the host's rules refuse every one (`Disallow: /*?*`).", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "ro-RO,ro;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def cards(page):
    """[record or None] for each card of the list (`#jobs-list`)."""
    i = page.find('id="jobs-list"')
    if i < 0:
        return None
    out = []
    for it in ITEM_SPLIT.split(page[i:])[1:]:
        links = ADVERT.findall(it)
        titled = next(((aid, t, body) for aid, t, body in links if text(body)), None)
        if not titled:
            out.append(None)
            continue
        aid, attr, body = titled
        since = SINCE.search(html_mod.unescape(attr or ""))
        logo, sal, place = LOGO_ALT.search(it), SALARY.search(it), PLACE.search(it)
        out.append({
            "source": "delucru", "country": "MD",
            "ledger_id": f"delucru:{aid}", "id": aid, "url": f"{ROOT}/job/{aid}",
            "title": text(body),
            "employer": text(logo.group(1)) or None if logo else None,
            "location": text(place.group(1)) or None if place else None,
            "salary_text": text(sal.group(1)) or None if sal else None,
            "posted": f"{since.group(3)}-{since.group(2)}-{since.group(1)}" if since else None,
            "vip": "badge-vip" in it,
        })
    return out


def cmd_jobs(a):
    code, page = fetch(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}.")
    got = cards(page)
    if got is None:
        die(f"{LIST}: no `#jobs-list` — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
    m = STATED.search(text(page))
    stated = int(re.sub(r"\D", "", m.group(1))) if m else None
    seen, emitted, bad = set(), 0, 0
    for rec in got:
        if rec is None:
            bad += 1
            continue
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        rec["listing_scope"] = (f"newest page only, of {stated} stated; every further page is a query string "
                                f"the host's robots.txt refuses")
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} advert(s) read — the newest page of the {stated} the front states; {bad} card(s) unreadable. "
         f"**The rest is not read: every further page is `?page=N`, which the host's robots.txt refuses.**")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or stated is None:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Delucru.md's newest page of adverts — the rest is behind a pager its robots.txt refuses.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the newest page of adverts, against the total the front states")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
