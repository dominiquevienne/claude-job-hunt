#!/usr/bin/env python3
"""LesOpportunités (`www.lesopportunites.com`, «Opportunités du Monde», Chad): a WordPress site that publishes
recruitment notices, mostly Chadian. Its recruitment list, the pages the list links and the feed the list names,
read over HTTP. Issue #2629.

  lesopportunites.py list [--pages N] [--limit N]

THE RULES: `robots.txt` is a Yoast block whose `*` group has an empty `Disallow:` (2026-12-21): nothing is
refused. The request goes out under Claude-User.

THE TERMS (`/conditions-generales-dutilisation/`, read 2026-12-21): «Toute reproduction partielle ou totale des
pages de ce site web est strictement interdite». Nothing names robots, scraping or automatic means: `no-clause`.
The reproduction ban is read as Kalibrr's (`shared/reading-terms.md`): the record keeps the title, the country and
the address, never the text of a notice, and no notice page is read.

THE ROUTE: `/` links the recruitment list `/type/avis-de-recrutement/`. The list writes ten cards a page, links
pages `…/page/<n>/` (the last one about 3 844 on 2026-12-21: the archive goes back years) and names its RSS feed
`…/feed/` as `rel="alternate"`. The next page read is the lowest-numbered page linked and not yet read, up to
`--pages` (default 3); no path is composed. The list carries no date: the feed gives `pubDate` for the newest ten,
and only those records have `posted`. A page with other than ten cards before the last page is exit 6.

THE RECORD: the title, the address `/opportunite/<pays>/avis-de-recrutement/<domaine>/<slug>/` (the slug is the
id), the domain from the address, the country name the card writes, and its ISO2 code from the table below
(null for a name not in the table, which is said in the run's note).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import email.utils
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

HOST = "www.lesopportunites.com"
BASE = f"https://{HOST}"
LIST = "/type/avis-de-recrutement/"
PER_PAGE = 10
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
LIST_LINK = f'href="{BASE}{LIST}"'
PAGE_RE = re.compile(r'href="https://www\.lesopportunites\.com/type/avis-de-recrutement/page/(\d+)/"')
FEED_RE = re.compile(r'<link rel="alternate" type="application/rss\+xml"[^>]*href="(https://www\.lesopportunites\.com'
                     r'/type/avis-de-recrutement/feed/)"')
CARD_SPLIT = '<div class="banner row bg-grey m-bottom-2">'
TITLE_RE = re.compile(r'(?s)<h3 class="title text-primary"><a href="(https://www\.lesopportunites\.com/opportunite/'
                      r'([a-z0-9-]+)/avis-de-recrutement/([a-z0-9-]+)/([a-z0-9-]+)/)">(.*?)</a></h3>')
PAYS_RE = re.compile(r'(?s)<div class="post-pays[^"]*">.*?<i>([^<]+)</i>')
ITEM_RE = re.compile(r'(?s)<item>(.*?)</item>')
# The country names the cards wrote on 2026-12-21, and their neighbours; «Afrique» is a region, not a country.
ISO2 = {"Tchad": "TD", "Cameroun": "CM", "Niger": "NE", "Nigeria": "NG", "Soudan": "SD", "Centrafrique": "CF",
        "République Centrafricaine": "CF", "Libye": "LY", "Suisse": "CH", "France": "FR", "Sénégal": "SN"}
REGION = {"Afrique", "International", "Monde"}
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[lesopportunites] {msg}", file=sys.stderr)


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
    if parts.query or not (parts.path == "/" or re.fullmatch(re.escape(LIST) + r"(?:page/\d+/|feed/)?", parts.path)):
        die(f"{url}: only the root, the recruitment list, its pages and its feed are read — never sent", EXIT_REFUSED)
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def cards(page):
    return page.split(CARD_SPLIT)[1:]


def record(block, dates):
    """One card → the record, or None when it cannot be named."""
    m = TITLE_RE.search(block)
    if not m or not text(m.group(5)):
        return None
    url, slug = m.group(1), m.group(4)
    p = PAYS_RE.search(block)
    pays = text(p.group(1)) if p else None
    return {
        "source": "lesopportunites", "country": ISO2.get(pays), "pays": pays,
        "ledger_id": f"lesopportunites:{slug}", "id": slug,
        "title": text(m.group(5)), "employer": None, "domain": m.group(3),
        "posted": dates.get(url), "url": url,
    }


def feed_dates(xml):
    """The feed's item address (its tracking query dropped) → the day of its `pubDate`."""
    out = {}
    for item in ITEM_RE.findall(xml):
        link, day = re.search(r"<link>([^<]+)</link>", item), re.search(r"<pubDate>([^<]+)</pubDate>", item)
        if not link or not day:
            continue
        try:
            when = email.utils.parsedate_to_datetime(day.group(1).strip())
        except (TypeError, ValueError):
            continue
        out[htmlmod.unescape(link.group(1)).split("?", 1)[0]] = when.date().isoformat()
    return out


def cmd_list(a):
    code, root = request(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}", EXIT_PARTIAL)
    if LIST_LINK not in root:
        die(f"{BASE}/ no longer links {LIST} — the page has changed", EXIT_PARTIAL)
    url, current, read, linked = BASE + LIST, 1, set(), set()
    seen, emitted, bad, short, pages, dates, last = set(), 0, 0, [], 0, None, None
    unknown = set()
    while url and pages < a.pages:
        code, page = request(url)
        pages += 1
        read.add(current)
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        if dates is None:
            f = FEED_RE.search(page)
            if not f:
                die(f"{url}: names no feed — the page has changed", EXIT_PARTIAL)
            fcode, xml = request(f.group(1))
            dates = feed_dates(xml) if fcode == 200 else {}
            if not dates:
                die(f"{f.group(1)}: HTTP {fcode}, no dated item — the feed has changed", EXIT_PARTIAL)
        linked |= {int(n) for n in PAGE_RE.findall(page)}
        last = max(linked | {current})
        blocks = cards(page)
        if len(blocks) != PER_PAGE and current != last:
            short.append(f"page {current}: {len(blocks)} cards")
        for block in blocks:
            r = record(block, dates)
            if r is None:
                bad += 1
                continue
            if r["pays"] and r["pays"] not in ISO2 and r["pays"] not in REGION:
                unknown.add(r["pays"])
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        left = sorted(linked - read)
        url, current = (f"{BASE}{LIST}page/{left[0]}/", left[0]) if left else (None, None)
    dated = len(dates or {})
    note(f"{emitted} emitted, {bad} that do not read, {len(seen)} distinct over {pages} page(s) of the {last} the list "
         f"links; the feed dates its newest {dated}")
    if unknown:
        note(f"country names with no ISO2 here (kept in `pays`): {', '.join(sorted(unknown))}")
    note("the list, the pages it links and its feed; no notice page is read, and the cards carry no employer and no date.")
    if bad or short or not seen:
        if short:
            note("; ".join(short))
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="LesOpportunités (Chad) — the recruitment list and its feed. Issue #2629.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list (1 request a page of 10, plus the root and the feed)")
    s.add_argument("--pages", type=int, default=3, help="read at most N pages of the list (default 3)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
