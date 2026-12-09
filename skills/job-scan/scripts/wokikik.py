#!/usr/bin/env python3
"""Wok i Kik (`wokikik.com`, Vanuatu) — «All the jobs in Vanuatu»: the current jobs, page by page
through the site's own «Next jobs» link, each with the closing date and the board it comes from.

  wokikik.py list [--pages N] [--limit N]

THE RULES: `wokikik.com/robots.txt` (2026-12-09): `*` carries `Allow: /` and
`Content-Signal: search=yes,ai-train=no,use=reference`; about thirty named tokens are refused
`/`, `ClaudeBot`, `anthropic-ai` and `Claude-Web` among them — `Claude-User` is NOT named, so
`*` binds it and `/` is open (certain; a named refusal of ClaudeBot does not bind Claude-User).
`ai-train=no` refuses a use this project does not make (`shared/robots-policy.md`): rows from
this host are never training data. No `Crawl-delay`, no `Sitemap`.

THE PAGES: the home page is the list's first page, rendered by the server — `<article class="job-card"
data-publication-id="job_<hex>">`, each with a link (to the source board, or the site's own
`/jobs/job_<hex>`), an `h2` title, the organisation, `<time class="job-card__closing"
datetime="…">`, and a source tag («Open DP ↗» = dailypostjobs.vu, «Open LinkPS ↗», «Open VW ↗»
= vanuatuwok.vu, «Open advert ↗»), soonest closing first. Each page ends with
`<a href="/?page=N">Next jobs</a>` while more remain; the walk follows that link and nothing
else (`feed-scroll.js` only posts usage events, which this script never sends; `/jobs-index/`
is a page of statistics, not the list). The filter counts overlap — one ad sits under several
categories — so the site states no total.

THE RECORD: id, url, title and organisation (scrubbed of contacts), `closes` — the `datetime`
read in Pacific/Efate, where `…T12:59:59.999Z` is the closing day's last second — and `via`,
the source tag («DP», «LinkPS», «VW», «advert», or `wokikik` for an ad posted on the site
itself). Logos never leave.

THE WITNESS: the pages walked until no «Next jobs» link remains, and the distinct ads read; there
is no stated total to compare against.

Measured for #1864, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "wokikik.com"
BASE = "https://wokikik.com"
TZ = datetime.timezone(datetime.timedelta(hours=11))  # Pacific/Efate, UTC+11, no summer time
MAX_PAGES = 40
NEXT = re.compile(r'<a[^>]*href="(/\?page=(\d+))"[^>]*>\s*Next jobs\s*</a>')
RETRY_WAIT = 10
sleep = time.sleep
CARD = re.compile(r'<article class="job-card[^"]*" data-publication-id="(job_[0-9a-f]+)">')
LINK = re.compile(r'<a class="job-card__link" href="([^"]+)"')
TITLE = re.compile(r'<h2 class="job-card__title">(.*?)</h2>', re.S)
ORG = re.compile(r'<span class="job-card__organisation">(.*?)</span>', re.S)
CLOSES = re.compile(r'<time class="job-card__closing" datetime="([^"]+)"')
SOURCE = re.compile(r'<small class="job-card__source"[^>]*>\s*Open\s+(.*?)\s*↗\s*</small>', re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# VU: +678 and seven-digit numbers («555 1234», ITU plan) — the common body, and a bare 7 (#1829)
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[wokikik] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def cards(body):
    marks = list(CARD.finditer(body or ""))
    return [(m.group(1), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def closing_day(stamp):
    try:
        when = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    return when.astimezone(TZ).date().isoformat() if when.tzinfo else None


def record(pid, block):
    link, title = LINK.search(block), TITLE.search(block)
    if not link or not title:
        return None
    url = urllib.parse.urljoin(BASE + "/", html.unescape(link.group(1)))
    title, t1 = scrub(text(title.group(1)) or None)
    org = ORG.search(block)
    employer, t2 = scrub(text(org.group(1)) or None if org else None)
    took = t1 + t2
    closes = CLOSES.search(block)
    source = SOURCE.search(block)
    r = {"source": "wokikik", "country": "VU", "ledger_id": f"wokikik:{pid}", "id": pid, "url": url,
         "title": title, "employer": employer, "closes": closing_day(closes.group(1)) if closes else None,
         "via": text(source.group(1)) if source else "wokikik"}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    rows, pages, failed, unread, cards_seen = {}, 0, [], 0, 0
    last = min(a.pages, MAX_PAGES) if a.pages else MAX_PAGES
    url, more = BASE + "/", None
    while url and pages < last:
        code, body = get(url)
        found = cards(body) if code == 200 else []
        if code == 200 and not found and pages == 0:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = cards(body) if code == 200 else []
        if code != 200 or not found:
            why = f"HTTP {code}" if code != 200 else "no job card — the page changed shape"
            if pages == 0:
                die(f"{url}: {why} — the first page is the run's spine.")
            failed.append(f"page {pages + 1}: {why}")
            break
        pages += 1
        cards_seen += len(found)
        new = 0
        for pid, block in found:
            r = record(pid, block)
            if r is None:
                unread += 1
            elif r["id"] not in rows:
                rows[r["id"]] = r
                new += 1
        if not new:
            failed.append(f"page {pages}: nothing new")
            break
        nxt = NEXT.search(body)
        more = nxt is not None
        url = BASE + html.unescape(nxt.group(1)) if nxt else None
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    via = {}
    for r in out:
        via[r["via"]] = via.get(r["via"], 0) + 1
    end = ("a SAMPLE: the walk stopped under --pages while a «Next jobs» link remained" if more and a.pages
           else "no «Next jobs» link remains" if not more and not failed else "the walk stopped early")
    note(f"{pages} page(s), {cards_seen} card(s), {len(out)} distinct ad(s) read"
         + (f", **{unread} card(s) unreadable**" if unread else "")
         + f"; {end} — the site states no total; by source: " + ", ".join(f"{k} {n}" for k, n in sorted(via.items()))
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if failed or unread:
        if failed:
            note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Wok i Kik (Vanuatu) — the current jobs, every page, with closing date and source board; no logo, no event.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, through its own «Next jobs» link")
    s_.add_argument("--pages", type=int, help="a declared sample: the first N pages only")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
