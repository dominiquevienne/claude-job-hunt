#!/usr/bin/env python3
"""SeneJobs (Senegal) — the offers of `senejobs.com`, read category by category (#2922).

  senejobs.py jobs [--limit N]

A SMALL BOARD WITH NO LIST OF ALL OFFERS

The site links no page of every offer. `/recherche-par-categories.html` indexes 16 categories
(`categorie-<name>-<n>.html`), each a server-rendered page whose offers are
`<div class="job-wrap">`: the link `emploi-<slug>-<id>.html`, the title in
`<h3 class="… results-job-title">`, «Publié le DD-MM-YYYY», the place and the contract in two
`<strong>`, and a description excerpt (not carried). The page's «Localité» facet counts its
offers by place («Dakar (1)»). A run reads the index, then every top-level category it links
(sub-categories `categorie-<name>-<n>-<m>.html` hold the same offers), and keeps each offer once.

Measured 2026-12-26: the index (02:23:09Z) links the 16 categories with no counts; one category
page (`categorie-service-commercial-vente-3.html`, 03:23:18Z) holds **one** offer, published
2026-10-21, against «Dakar (1)». The board is near-empty: the home page read on 2026-12-25 showed
one offer. A run makes 17 requests. **No adapter run was made against the host.**

`employer` is null (no company on the card). An e-mail address or a telephone number in a title
is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a category page that fails, a card with no link or no title, or a category page
whose cards fall short of its «Localité» counts. An index with no category is a misreading.

The rules (2026-12-25): `robots.txt` answers 404 — no rules, with certainty. No `Crawl-delay`;
the adapter paces itself at 2 s. Terms: `no-clause` (see the card).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.senejobs.com"
BASE = f"https://{HOST}/"
INDEX = urllib.parse.urljoin(BASE, "recherche-par-categories.html")
SOURCE_NAME = "SeneJobs"

CATEGORY = re.compile(r'href="(categorie-[^"/?#]+?-\d+\.html)"')
SUBCATEGORY = re.compile(r"-\d+-\d+\.html$")
WRAP = re.compile(r'(?=<div class="job-wrap">)')
TITLE = re.compile(r'<a class="results-job-title-link[^"]*" href="(emploi-[^"/?#]+-(\d+)\.html)">\s*'
                   r'<h3 class="[^"]*results-job-title">(.*?)</h3>', re.S)
POSTED = re.compile(r"Publié le\s*(\d{2})-(\d{2})-(\d{4})")
STRONGS = re.compile(r'<div class="row results-highlight">(.*?)<div class="results-job-description">', re.S)
# The «Localité» block: `<h4 class="aside-header"> Localité </h4>` then one link per place, «Dakar (1)».
FACET = re.compile(r'<h4 class="aside-header">\s*Localité\s*</h4>(.*?)</div>\s*<br/>\s*</div>', re.S)
FACET_N = re.compile(r'class="custom-color aside-link">[^<(]*\((\d+)\)\s*</a>')

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every offer of every top-level category the index links.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[senejobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _pace.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-SN,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def categories(html):
    """The top-level category pages the index links, each once, in page order."""
    return [urllib.parse.urljoin(BASE, urllib.parse.quote(p)) for p in dict.fromkeys(CATEGORY.findall(html or ""))
            if not SUBCATEGORY.search(p)]


def facet_total(html):
    """The offers the page counts in its «Localité» facet, or None when it has none."""
    m = FACET.search(html or "")
    return sum(int(n) for n in FACET_N.findall(m.group(1))) if m else None


def record(card):
    """One card → a record, or None when it has no link or no title."""
    m = TITLE.search(card)
    if not m:
        return None
    title = scrub(text(m.group(3)))
    if not title:
        return None
    pm, sm = POSTED.search(card), STRONGS.search(card)
    strongs = [text(s) for s in re.findall(r"<strong>(.*?)</strong>", sm.group(1), re.S)] if sm else []
    try:
        posted = datetime.date(int(pm.group(3)), int(pm.group(2)), int(pm.group(1))).isoformat() if pm else None
    except ValueError:
        posted = None
    return declare({
        "source": "senejobs",
        "country": "SN",
        "ledger_id": f"senejobs:{m.group(2)}", "id": m.group(2),
        "url": urllib.parse.urljoin(BASE, urllib.parse.quote(m.group(1))),
        "title": title,
        "employer": None,
        "location": strongs[0] if strongs else None,
        "contract": strongs[1] if len(strongs) > 1 else None,
        "posted": posted,
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    code, index = get(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}")
    cats = categories(index)
    if not cats:
        die(f"{INDEX}: no category link in {len(index or '')} characters — a misreading.", EXIT_PARTIAL)
    partial, seen, unread, emitted = [], set(), 0, 0
    for url in cats:
        code, body = get(url)
        if code != 200:
            partial.append(f"{url} answered HTTP {code}")
            continue
        cards = WRAP.split(body or "")[1:]
        want = facet_total(body)
        if want is not None and len(cards) < want:
            partial.append(f"{url}: {len(cards)} card(s) against its own «Localité» count of {want}")
        for c in cards:
            r = record(c)
            if r is None:
                unread += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    if unread:
        partial.append(f"{unread} card(s) with no link or no title")
    note(f"{emitted} offer(s) emitted. {len(seen)} distinct offer(s) on {len(cats)} category page(s); "
         f"the board states no total.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="SeneJobs (Senegal): every offer, category by category.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer of every category the index links")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
