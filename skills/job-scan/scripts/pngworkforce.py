#!/usr/bin/env python3
"""PNGworkForce.com (`www.pngworkforce.com`, Papua New Guinea) — the 150 latest vacancies and the
96 category pages its server renders, merged on the vacancy id, checked against themselves.

  pngworkforce.py list [--limit N]

THE RULES: `/robots.txt` answers 200 with an HTML page (52 787 B on 2026-12-08): no rules can
be read, `certain: False` — `_robots` says so on every request and the card says it too.

THE PAGES: `/jobs/view-latest-jobs` — 150 cards, newest first: title, «Date advertised», «<employer>
- <region>», a summary (never emitted). `/jobs/category/<n>/<slug>` — the 96 links of the home
page, served by a Funnelback search: title, employer, category and region links, a summary
(never emitted); the card's link is `/s/redirect?…&url=<the vacancy's address>&…`, which is
NEVER requested — the id is read from its `url` parameter. A category's `pager` is followed only
through the links the page writes.

THE RECORD: id, link (the vacancy's address — never opened), title, employer, region, posted
(from «latest» only), categories (from the category pages only). Title and employer are scrubbed
of e-mail addresses and telephone numbers. Requests go through `_gated`, two seconds apart.

THE WITNESS: no total is stated anywhere. Every id of «latest» must be found in the union of the
categories: the run prints how many are, how many are not, and how many rows are older than
«latest» (found in a category only).

Measured for #1844, 2026-12-08 22:06–22:08 UTC.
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

HOST = "www.pngworkforce.com"
BASE = "https://www.pngworkforce.com"
HOME = BASE + "/"
LATEST = BASE + "/jobs/view-latest-jobs"
CATEGORY = re.compile(r'href="(/jobs/category/\d+/[\w-]+)"')
CARD = re.compile(r'<div class="job-result[^"]*">(.*?)<div class="more">', re.S)
VIEW = re.compile(r"/jobs/view/([\w-]+)/(\d+)")
PAGER = re.compile(r'<div class="pager">(.*?)</div>', re.S)
MAX_CATEGORY_PAGES = 20
RETRY_WAIT = 10
sleep = time.sleep
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# #1829: a PG fixed or VoIP number has SEVEN digits («304 xxxx», ITU plan T02020000A40011,
# NICTA, 31.VIII.2026), a mobile eight — `seven=True`
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[pngworkforce] {msg}", file=sys.stderr)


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
    if "/s/redirect" in url:
        raise ValueError(f"{url}: the search engine's redirect is never requested")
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
    """Contacts out of a card's text, and the names of what left (#1238/#1321)."""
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


def day(s):
    try:
        return datetime.datetime.strptime((s or "").strip(), "%d %b %Y").date().isoformat()
    except ValueError:
        return None


def target(href):
    """The vacancy's own address and id from a card link — read from `url=` when the link is the
    search engine's redirect, which is never requested."""
    href = html.unescape(href)
    if "/s/redirect" in href:
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(href).query).get("url", [""])[0]
        href = q
    m = VIEW.search(href)
    return (BASE + m.group(0), m.group(2)) if m else (None, None)


def card(block):
    """One card, either form. None if it carries no vacancy link."""
    h = re.search(r'<h4 class="t2">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
    if not h:
        return None
    url, jid = target(h.group(1))
    if not jid:
        return None
    title, t1 = scrub(text(h.group(2)) or None)
    posted, employer, place, cats = None, None, None, []
    d = re.search(r"Date advertised:\s*<strong>(.*?)</strong>", block, re.S)
    if d:  # «latest»: «<strong>Employer - Region</strong>»
        posted = day(text(d.group(1)))
        er = re.search(r"<br\s*/?>\s*<strong>(.*?)</strong>", block, re.S)
        if er:
            employer, _, place = text(er.group(1)).rpartition(" - ")
            employer = employer.strip() or None
            place = place.strip() or None
    else:  # a category page: «<strong>Employer</strong>», then category and region links
        e = re.search(r"<p>\s*<strong>(.*?)</strong>", block, re.S)
        employer = text(e.group(1)) if e else None
        for href, label in re.findall(r'<a class="link" href="([^"]+)"[^>]*>(.*?)</a>', block, re.S):
            q = urllib.parse.parse_qs(urllib.parse.urlsplit(html.unescape(href)).query)
            if q.get("meta_R", [""])[0]:
                place = text(label) or None
            elif q.get("meta_C", [""])[0]:
                cats.append(text(label))
    employer, t2 = scrub(employer)
    r = {"source": "pngworkforce", "country": "PG", "ledger_id": f"pngworkforce:{jid}", "id": jid, "url": url,
         "title": title, "employer": employer, "place": place, "posted": posted, "categories": cats}
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def read(url):
    """(code, cards, pager links, body) of a list page."""
    code, body = get(url)
    cards = [c for c in (card(b) for b in CARD.findall(body or "")) if c]
    pager = PAGER.search(body or "")
    links = [urllib.parse.urljoin(BASE, html.unescape(h)) for h in re.findall(r'href="([^"]+)"', pager.group(1))
             if not h.startswith("javascript")] if pager else []
    return code, cards, links, body


def cmd_list(a):
    code, home = get(HOME)
    cats = list(dict.fromkeys(CATEGORY.findall(home or "")))
    if code != 200 or not cats:
        die(f"{HOME}: HTTP {code}, {len(cats)} category link(s) — the page changed shape or refused.")
    code, latest, _, body = read(LATEST)
    if code == 200 and not latest:
        sleep(RETRY_WAIT)
        code, latest, _, body = read(LATEST)
    if code != 200 or not latest:
        die(f"{LATEST}: HTTP {code}, {len(latest)} card(s) — the list of the latest is the run's spine.")
    rows = {r["id"]: r for r in latest}
    in_cats, failed, pages = set(), [], 0
    for path in cats:
        todo, seen_pages = [BASE + path], set()
        while todo and len(seen_pages) < MAX_CATEGORY_PAGES:
            url = todo.pop(0)
            if url in seen_pages:
                continue
            seen_pages.add(url)
            code, found, links, _ = read(url)
            pages += 1
            if code != 200:
                failed.append(f"{path}: HTTP {code}")
                break
            for r in found:
                in_cats.add(r["id"])
                if r["id"] in rows:
                    old = rows[r["id"]]
                    old["categories"] = sorted(set(old["categories"]) | set(r["categories"]))
                    old["place"] = old["place"] or r["place"]
                    old["employer"] = old["employer"] or r["employer"]
                else:
                    rows[r["id"]] = r
            todo += [l for l in links if l not in seen_pages and l.startswith(BASE + "/jobs/category/")]
    out = sorted(rows.values(), key=lambda r: -int(r["id"]))
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    lat = {r["id"] for r in latest}
    older = [r for r in out if r["id"] not in lat]
    note(f"«latest» {len(lat)} + {len(cats)} categories ({pages} page(s)): **{len(out)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + f"; {len(older)} found in a category only (older than «latest»).")
    missing = sorted(lat - in_cats, key=int)
    note(f"the witness — no total is stated: {len(lat) - len(missing)} of the {len(lat)} «latest» are in the union of the categories"
         + (f"; **{len(missing)} {'is' if len(missing) == 1 else 'are'} not**: " + ", ".join(missing[:20]) + (" …" if len(missing) > 20 else "") if missing else " — all of them") + ".")
    if failed:
        note(f"**{len(failed)} category page(s) failed** — " + "; ".join(failed[:10]) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="PNGworkForce.com (Papua New Guinea) — the latest and every category page its server renders, merged on the id; no vacancy page, no summary, no redirect.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the latest and the category pages show")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
