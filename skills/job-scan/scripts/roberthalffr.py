#!/usr/bin/env python3
"""Robert Half France (`www.roberthalf.com/fr/fr/`) — the recruitment firm's French adverts,
through the list its own site renders.

  roberthalffr.py jobs [--limit N]

THE BOARD MOVED

`www.roberthalf.fr` redirects to `www.roberthalf.com/fr/fr/…` (2026-12-08). The old host
answered 403 (CloudFront) to the declared client that morning; the new one serves its rules
(200, `User-agent: *`, the French lines refuse only `/fr/fr/search?param=*` and `/fr/fr/c/*`)
and its list.

THE LIST STATES ITS TOTAL

`/fr/fr/offres-emploi` is rendered server-side: 25 `<rhcl-job-card>` a page, the site's own
pager `?pagenumber=N` (also written as `<link rel="next">`), and, in the page's own settings
(`aemSettings.rh_job_search.initialResults`), the count the search found — `found: "135"` on
2026-12-08 for France, 25 a page. `jobs` walks the pages until that total is reached or a page
brings nothing new, and reports what it read against it.

EACH CARD

`job-id` (`000514458-frfr`), the headline link (title and address), and named slots: `location`,
`worksite` (remote / onsite / hybrid), `type` (Intérim, CDI…), the salary range and its
currency and period, and `date` (published, ISO). The `copy` slot is the description, written by
the recruiter: it is **counted** (`description_chars`), never copied, so no contact can be
carried; it also embeds a tracking pixel, which is never requested.

No `Crawl-delay` is declared; 2 s are ours. The sitemap the rules declare for French jobs
(`roberthalf.sitemap.fr-external-job-details-sitemap.xml`) answers 403 and is not used.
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

HOST = "www.roberthalf.com"
LIST = f"https://{HOST}/fr/fr/offres-emploi"
PAGE_SIZE = 25                       # `pagesize` in the page's own search payload
CARD = re.compile(r'(?s)<rhcl-job-card\b[^>]*\bjob-id="([^"]+)"[^>]*>(.*?)</rhcl-job-card>')
HEADLINE = re.compile(r'(?s)<a\b[^>]*\bhref="(https://www\.roberthalf\.com/fr/fr/emploi/[^"]+)"[^>]*'
                      r'\bslot="headline"[^>]*>(.*?)</a>')
# An `<li>` slot and a `<span>` slot are closed by their OWN tag: the salary `<li>` holds the
# `<span>` slots, and one pattern for both would end the `<li>` at the first `</span>`.
SLOT_LI = re.compile(r'(?s)<li\b[^>]*\bdata-subslot="([a-z-]+)"[^>]*>(.*?)</li>')
SLOT_SPAN = re.compile(r'(?s)<span\b[^>]*\bdata-subslot="([a-z-]+)"[^>]*>(.*?)</span>')
# The total the search found, in the page's settings; the value is quoted ("135") and the JSON
# sits in a JS string, so its quotes are written \x22.
FOUND = re.compile(r'(?:\\x22|")found(?:\\x22|")\s*:\s*(?:\\x22|")?(\d+)')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1111: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "roberthalf-fr", "host": "www.roberthalf.com", "by": "terms", "clause": "§ 5 (f)",
           "says": "utiliserait tout appareil, procédé ou mécanisme, tel que des robots, pour contrôler, récupérer, "
                   "rechercher ou accéder au Site ou à quelque produit que ce soit sans l'accord exprès écrit et préalable "
                   "de RHI",
           "means": "the user may not use any device, process or mechanism, such as robots, to monitor, retrieve, search or "
                   "access the site without the prior, express and written agreement of RHI",
           "at": "https://www.roberthalf.com/fr/fr/conditions-utilisation", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[roberthalffr] {msg}", file=sys.stderr)


def gate(url):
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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    return LIST if n == 1 else f"{LIST}?pagenumber={n}"


def found(page):
    m = FOUND.search(page)
    return int(m.group(1)) if m else None


def num(s):
    try:
        return float(s) if "." in s else int(s)
    except (TypeError, ValueError):
        return None


def cards(page):
    """[(job id, record or None)] in the page's order."""
    out = []
    for jid, body in CARD.findall(page):
        head = HEADLINE.search(body)
        title = text(head.group(2)) if head else ""
        if not head or not title:
            out.append((jid, None))
            continue
        slots = dict(SLOT_LI.findall(body))
        slots.update(SLOT_SPAN.findall(body))
        posted = text(slots.get("date"))
        out.append((jid, {
            "source": "roberthalffr", "country": "FR",
            "ledger_id": f"roberthalffr:{jid}", "id": jid,
            "url": head.group(1),
            "title": title,
            "location": text(slots.get("location")) or None,
            "worksite": text(slots.get("worksite")) or None,
            "contract": text(slots.get("type")) or None,
            "salary_min": num(text(slots.get("salary-min"))),
            "salary_max": num(text(slots.get("salary-max"))),
            "salary_currency": text(slots.get("salary-currency")) or None,
            "salary_period": text(slots.get("salary-period")) or None,
            "posted": posted[:10] if re.match(r"\d{4}-\d{2}-\d{2}", posted) else None,
            # the description is the recruiter's free text: counted, never copied
            "description_chars": len(text(html_mod.unescape(slots.get("copy") or ""))),
        }))
    return out


def cmd_jobs(a, get=fetch):
    seen, emitted, bad, pages, total, failed = set(), 0, 0, 0, None, None
    n = 1
    while True:
        url = page_url(n)
        code, page = get(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if total is None:
            total = found(page)
            if total is None:
                die(f"{url}: no `found` in the page's search settings — the page changed; a "
                    f"misreading, not an empty board.", EXIT_PARTIAL)
        pages += 1
        got = cards(page)
        if not got:
            if n == 1 and total:
                die(f"{url}: the page says {total} found and carries no `<rhcl-job-card>` — the "
                    f"page changed.", EXIT_PARTIAL)
            break
        new = 0
        for jid, rec in got:
            if rec is None:
                bad += 1
                continue
            if jid in seen:
                continue
            seen.add(jid)
            new += 1
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if not new or n * PAGE_SIZE >= total or (a.limit and emitted >= a.limit):
            break
        n += 1
    short = (total or 0) - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read; the search states {total} found; {len(seen)} "
         f"distinct, {emitted} emitted, {bad} card(s) unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the search states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Robert Half France's adverts, through the list its own site renders.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list states, page by page, against its total")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
