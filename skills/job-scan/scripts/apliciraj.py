#!/usr/bin/env python3
"""Apliciraj.mk (`apliciraj.mk`, North Macedonia) — «Огласи за работа», the list of active ads
its server renders, walked through the pager's own links to the end.

  apliciraj.py list [--limit N]

THE RULES: `apliciraj.mk/robots.txt` withholds `/wp-json/` and `/?rest_route=` (2026-12-09);
`/oglasi/` and `/oglasi/page/N/` are open, no `Crawl-delay`.

THE PAGES: `/oglasi/` then `/oglasi/page/N/` — only when the page itself links page N (page 1
linked page 2, page 2 linked no page 3: 18 + 10 = 28 ads on 2026-12-09). The cards are the
`div.listing-box` of the section `oglasi-regular`, plus the «Премиум Огласи за работа» box of
the right sidebar — real cards, NOT in the regular list (3 of 3), emitted once with `premium:
true`. The sidebar's image banners (`a.gofollow`) also point at `/oglas/` and are NEVER read. No count is stated. NOT the route: the
`oglas-sitemap.xml` the rules name (808 ad URLs, none of the 28 listed — an archive), and the
location facet's `data-count` (a facet, not a count).

THE RECORD: link (`/oglas/<company>/<slug>/`, its slug pair the id), title and employer
(scrubbed of contacts), places, and `posted` from «N д.» (days) and the run's UTC date;
another form is kept as `posted_label`. The ad page is never opened; logos never leave.

Measured for #1856, 2026-12-09.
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

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "apliciraj.mk"
LIST = "https://apliciraj.mk/oglasi/"
MAX_PAGES = 60
RETRY_WAIT = 10
sleep = time.sleep
today = lambda: datetime.datetime.now(datetime.timezone.utc).date()  # noqa: E731
SECTION = re.compile(r'<section class="oglasi-regular">(.*?)</section>', re.S)
CARD = re.compile(r'<div class="listing-box\b[^"]*">')
TITLE = re.compile(r'<h3>\s*<a href="(https://apliciraj\.mk/oglas/([^/"]+)/([^/"]+)/)">(.*?)</a>', re.S)
AGO = re.compile(r">\s*(\d+)\s*д\.\s*<")
LABEL = re.compile(r'class="published-date[^"]*"[^>]*>(?:\s*<img[^>]*>)?\s*([^<]{1,20}?)\s*<')
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# MK: mobile «07X XXX XXX», fixed «02 XXX XXXX», +389 — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-/]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


REFUSED = {"board": "apliciraj", "host": "apliciraj.mk", "by": "terms", "clause": "0.2",
           "says": "Да користите било кој робот, пајак, или други автоматски уреди, процес, или средства за пристап кон "
                   "Услугата за било која намена, вклучувајќи следење или копирање на сите материјали за Услугата.",
           "means": "you agree not to use any robot, spider or other automatic device, process or means to access the "
                   "service for any purpose, monitoring or copying its material included",
           "at": "https://apliciraj.mk/uslovi-na-upotreba/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[apliciraj] {msg}", file=sys.stderr)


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


def _blocks(region):
    marks = list(CARD.finditer(region))
    return [region[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(region))] for k, m in enumerate(marks)]


def cards(body):
    """The list's cards — the `oglasi-regular` section — never the sidebar's image banners."""
    sec = SECTION.search(body or "")
    return _blocks(sec.group(1)) if sec else []


def premium_cards(body):
    """The «Премиум Огласи за работа» box of the right sidebar: real cards (a title in an `h3`),
    NOT in the regular list (3 of 3 on 2026-12-09), repeated on every page. Its region runs
    from `premium-box` on; the image banners there are not cards."""
    body = body or ""
    i = body.find('class="premium-box')
    if i < 0:
        return []
    return _blocks(body[i:])


def record(block):
    t = TITLE.search(block)
    if not t:
        return None
    title, t1 = scrub(text(t.group(4)))
    emp = re.search(r'<div class="company-name">(.*?)</div>', block, re.S)  # a `span.name` in the list, bare in the premium box
    employer, t2 = scrub(text(emp.group(1)) if emp else None)
    took = t1 + t2
    places = [text(x) for x in re.findall(r'<span class="loc-name">(.*?)</span>', block, re.S)]
    ident = f"{t.group(2)}/{t.group(3)}"
    r = {"source": "apliciraj", "country": "MK", "ledger_id": f"apliciraj:{ident}", "id": ident, "url": t.group(1),
         "title": title, "employer": employer or None, "place": ", ".join(places) or None, "posted": None}
    m = AGO.search(block)
    if m:
        r["posted"] = (today() - datetime.timedelta(days=int(m.group(1)))).isoformat()
    else:
        lab = LABEL.search(block)
        if lab and lab.group(1).strip():
            r["posted_label"] = lab.group(1).strip()
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    rows, pages, failed, stale, premium = {}, 0, [], 0, 0
    page, url = 1, LIST
    while url and page <= MAX_PAGES:
        code, body = get(url)
        found = cards(body) if code == 200 else []
        if code == 200 and not found and page == 1:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = cards(body) if code == 200 else []
        if code != 200:
            if page == 1:
                die(f"{url}: HTTP {code} — the list is the run's spine.")
            failed.append(f"page {page}: HTTP {code}")
            break
        if page == 1 and not found:
            die(f"{url}: no card in `oglasi-regular` — the page changed shape.")
        pages += 1
        new = 0
        for block in found:
            r = record(block)
            if r and r["id"] not in rows:
                rows[r["id"]] = r
                new += 1
        for block in premium_cards(body):
            r = record(block)
            if r and r["id"] not in rows:
                r["premium"] = True
                rows[r["id"]] = r
                premium += 1
        if not new:
            stale = page
            break
        nxt = f"{LIST}page/{page + 1}/"
        url = nxt if f'href="{nxt}"' in body else None  # only a page the page itself links
        page += 1
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) of «Огласи за работа», to the last the pager links: **{len(out)} distinct ad(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f", of which {premium} from the premium box, outside the list" if premium else "")
         + "; the page states no count" + (f"; page {stale} brought nothing new" if stale else "") + ".")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Apliciraj.mk (North Macedonia) — every page of its active-ads list, through the pager's own links; no ad page, no banner.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole active-ads list")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
