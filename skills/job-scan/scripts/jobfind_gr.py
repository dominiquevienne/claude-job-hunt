#!/usr/bin/env python3
"""Jobfind.gr (`www.jobfind.gr`, Greece): every category list the search page links, each walked
with the `?pageid=N` pager it writes, adverts deduplicated by uuid across categories.

  jobfind_gr.py list [--limit N]

THE RULES (#1972): Claude-User and ClaudeBot both fall under `*`, which allows the search page,
the category lists, `?pageid=N` and the adverts. Every URL is guarded with
`agents=("claude-user",)`.

THE ROUTE

`/JobAdsSearch/GR/Theseis_Ergasias` holds no adverts; it links the category lists
`/JobAds/<Category>/all/GR/Theseis_Ergasias`, each labelled with its count, «Marketing -
Διαφήμιση - Επικοινωνία (257)» (24 categories on 2026-12-09). Each list is server-rendered, 35
cards a page, and writes its pager `?pageid=N`; the walk follows it to the highest page the pages
name, and stops early on a page that adds no card. The area, country and language lists the same
page links are other cuts of the same adverts and are not walked.

**An advert can be filed under several categories**, so records are deduplicated by uuid and the
run line prints the emitted count next to the SUM of the stated category counts, with the repeats
counted. No JSON-LD; the record comes from the card: uuid, title, company (often blank on the
card), place as shown, employment type, posted day («DD/MM/YYYY»), category, URL. Adverts abroad
(Cyprus, Germany…) sit in the same lists; their place says so and `country` stays the board's,
`GR`. 2 s between requests.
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
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.jobfind.gr"
BASE = f"https://{HOST}"
SEARCH = "/JobAdsSearch/GR/Theseis_Ergasias"
CATEGORY = re.compile(r"""href=["'](/JobAds/([A-Za-z0-9_]+)/all/GR/Theseis_Ergasias)["'][^>]*>(.*?)</a>""", re.S)
COUNT = re.compile(r"\((\d+)\)\s*$")
CARD = re.compile(r'<div class="jobitem\s*">(.*?)(?=<div class="jobitem\s*">|\Z)', re.S)
TITLE = re.compile(r'<a href="(/JobAd/View/GR/Theseis_Ergasias/([0-9a-f-]{36})/)">(.*?)</a>', re.S)
POSTED = re.compile(r'<span class="datemob">(\d{2})/(\d{2})/(\d{4})</span>')
FIELD = lambda cls: re.compile(r'<div class="' + cls + r'">(.*?)</div>', re.S)
COMPANY, CITY, TYPE = FIELD("company"), FIELD("city"), FIELD("type")
CATNAME = re.compile(r'<span class="category">(.*?)</span>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "employment", "posted", "category")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "jobfind-gr", "host": "www.jobfind.gr", "by": "terms", "clause": "§ 4.2 (ε)",
           "says": "(ε) χρησιμοποιείτε bots, spiders, crawlers ή οποιοδήποτε παρεμφερές εργαλείο πρόγραμμα ή εφαρμογή, ή "
                   "προβείτε σε οποιαδήποτε ενέργεια που ενδέχεται να υποβάλει ασυνήθιστο ή δυσανάλογο βάρος στα "
                   "πληροφοριακά μας συστήματα",
           "means": "the licence does not include the right to use bots, spiders, crawlers or any similar tool, program or "
                   "application, or to do anything likely to put an unusual or disproportionate load on our systems",
           "at": "https://www.jobfind.gr/content/GR/Oroi_Hrisis", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobfind_gr] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "el,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def categories(page):
    """(path, slug, stated count) for each category list the search page links, each once."""
    out, seen = [], set()
    for path, slug, label in CATEGORY.findall(page):
        if path in seen:
            continue
        seen.add(path)
        m = COUNT.search(text(label))
        out.append((path, slug, int(m.group(1)) if m else None))
    return out


def pages_named(page, path):
    return {int(n) for n in re.findall(r"""href=["']""" + re.escape(path) + r"""\?pageid=(\d+)["']""", page)}


def cards(page):
    out = []
    for block in CARD.findall(page):
        t = TITLE.search(block)
        if not t:
            continue
        g = lambda rx: (text(rx.search(block).group(1)) if rx.search(block) else "") or None
        p = POSTED.search(block)
        out.append({"source": "jobfind_gr", "country": "GR", "ledger_id": f"jobfind_gr:{t.group(2)}", "id": t.group(2),
                    "url": BASE + t.group(1), "title": text(t.group(3)) or None, "employer": g(COMPANY), "place": g(CITY),
                    "employment": g(TYPE), "posted": f"{p.group(3)}-{p.group(2)}-{p.group(1)}" if p else None,
                    "category": g(CATNAME)})
    return out


def cmd_list(a, get=None):
    get = get or fetch
    code, search = get(BASE + SEARCH)
    cats = categories(search) if code == 200 else []
    if not cats:
        die(f"{BASE + SEARCH}: HTTP {code}, no category list linked — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    stated = sum(c or 0 for _, _, c in cats)
    uncounted = [s for _, s, c in cats if c is None]
    seen, emitted, appearances, unread, pages_read = set(), 0, 0, [], 0
    for path, slug, _ in cats:
        last, n = 1, 1
        while n <= last:
            url = BASE + path + ("" if n == 1 else f"?pageid={n}")
            code, page = get(url)
            got = cards(page) if code == 200 else []
            if code != 200 or (n == 1 and not got):
                unread.append(url)
                note(f"{url}: HTTP {code}, {len(got)} card(s) — not read, named here")
                break
            if not got:
                break
            pages_read += 1
            last = max([last] + list(pages_named(page, path)))
            for rec in got:
                appearances += 1
                if rec["id"] in seen:
                    continue
                seen.add(rec["id"])
                print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
                emitted += 1
                if a.limit and emitted >= a.limit:
                    break
            if a.limit and emitted >= a.limit:
                break
            n += 1
        if a.limit and emitted >= a.limit:
            break
    note(f"{len(cats)} category list(s) linked, stating {stated} in sum{f' ({len(uncounted)} without a count)' if uncounted else ''}; "
         f"{pages_read} page(s) read, {len(unread)} unread; {appearances} card appearance(s), "
         f"{appearances - len(seen)} of them an advert already met in another category; **{emitted} emitted** "
         f"next to the categories' {stated} — the sum counts an advert once per category it is filed under.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobfind.gr: every category list, deduplicated by advert uuid.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk every category list the search page links")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
