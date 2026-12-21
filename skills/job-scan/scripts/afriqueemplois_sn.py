#!/usr/bin/env python3
"""Emplois Sénégal on `afriqueemplois.com/sn` — the Afrique Emplois network's Senegalese front (title «Emplois Sénégal»,
canonical `https://emploisenegal.sn/`, which redirects here). The same template as `emploisburkina.py` (#300). Issue #2619.

  afriqueemplois_sn.py list [--limit N]     the front's cards, then those of the category pages it links (1 + up to 5 requests)

OFF BY DEFAULT (Q46): the publisher refuses automated access in writing (§ 4.2, read 2026-12-13, `afriqueemplois.md`).
Until the user writes `boards.afriqueemplois-sn.terms_acknowledged: true`, nothing is sent.

MEASURED ONCE, NOT RUN AS AN ADAPTER: one Q56 read of `/sn` on 2026-12-20 at 18:06:47Z (200, 259 558 B). This reader was
built from that read, on invented fixtures in its form, with no second read. What the read showed:
  * «1102 offres» (and `numberOfItems: 1102`); fifteen `<article>` cards in `#posts-container`, each linking
    `https://afriqueemplois.com/sn/post/<id>` — **the «EXCLUSIF» cards too** (9 of the 15): unlike Emplois Burkina in
    September, they carry no `data-exclusive-offer`. They are emitted, marked `exclusive`, and never opened;
  * a level badge («Niveau BAC+5», «Non Précisé»…), the title in `<h3>`, and beside the calendar icon a date in the
    coming weeks («08 janv. 2027») — **a deadline, not a posting date** — or «Non spécifié»; no excerpt;
  * other `<article>`s on the page are users' reviews (a name, a country, stars): they link no post and are never read;
  * five category links `/sn/category/<n>`, taken from the page, never composed. Their pages were not read: this
    reader expects the front's template on them, as Emplois Burkina's had;
  * the rest of the list is behind `/api/load-more` — `/api/` refused in robots.txt, never sent.
So `list` prints the shortfall against the stated count, and says why. No post page is read; no description is carried.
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

HOST = "afriqueemplois.com"
FRONT = f"https://{HOST}/sn"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

REFUSED_RE = re.compile(r"^/(?:api|login|register|forgot-password|profile|subscription)(?:/|$)|^/talents/")
COUNT_RE = re.compile(r"(\d[\d  ]*)\s*offres")
ARTICLE_RE = re.compile(r"<article[^>]*>(.*?)</article>", re.S)
LINK_RE = re.compile(r'href="https://afriqueemplois\.com/sn/post/(\d+)"')
CATEGORY_RE = re.compile(r'href="(https://afriqueemplois\.com/sn/category/\d+)"')
H3_RE = re.compile(r"<h3[^>]*>(.*?)</h3>", re.S)
BADGE_RE = re.compile(r'<span class="inline-flex[^"]*">(.*?)</span>', re.S)
DATE_RE = re.compile(r'data-lucide="calendar"[^>]*></i>\s*([^<]*)')   # «08 janv. 2027»; «Non spécifié» sits in a span of its own, so nothing here
MONTHS_FR = {"janv.": 1, "févr.": 2, "mars": 3, "avr.": 4, "mai": 5, "juin": 6, "juil.": 7, "août": 8, "sept.": 9, "oct.": 10, "nov.": 11, "déc.": 12}

_PACE = Pace(HOST, own=3.0)   # Crawl-delay 1 written; 3 s is ours, as for Emplois Burkina on the same network

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "afriqueemplois-sn", "host": "afriqueemplois.com", "by": "terms",
           "clause": "§ 4.2 «Usages interdits»",
           "says": "Utiliser des systèmes automatisés pour accéder au Site",
           "means": "using automated systems to access the Site",
           "at": "https://afriqueemplois.com/conditions-utilisation", "read": "2026-12-13"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[afriqueemplois-sn] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.netloc != HOST or not (parts.path == "/sn" or parts.path.startswith("/sn/category/")):
        die(f"{url}: not the Senegalese front or one of its category pages — never sent", EXIT_REFUSED)
    if REFUSED_RE.search(parts.path):
        die(f"{url}: refused in writing — never sent", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9", "Accept-Language": "fr"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def th(n):
    return f"{n:,}".replace(",", " ")


def text(markup):
    markup = re.sub(r"<!--.*?-->", "", markup or "", flags=re.S)
    markup = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", markup)   # a script's JSON says «offres» too
    markup = re.sub(r"(?s)<[^>]+>", " ", markup)
    return re.sub(r"\s+", " ", htmlmod.unescape(markup)).strip()


def fr_date(s):
    """«08 janv. 2027» → 2027-01-08; «Non spécifié» or anything else → None."""
    m = re.match(r"\s*(\d{1,2})\s+([a-zéû.]+)\s+(\d{4})\s*$", s or "")
    if m and m.group(2) in MONTHS_FR:
        return f"{m.group(3)}-{MONTHS_FR[m.group(2)]:02d}-{int(m.group(1)):02d}"
    return None


def stated(body):
    """The page's own «N offres» — or None."""
    m = COUNT_RE.search(text(body)[:20000])
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cards(body):
    """The job cards: an `<article>` linking a post. A review (no post link) is never read."""
    out = []
    for a in ARTICLE_RE.findall(body or ""):
        m = LINK_RE.search(a)
        if not m:
            continue
        h3 = H3_RE.search(a)
        badges = [text(b) for b in BADGE_RE.findall(a)]
        d = DATE_RE.search(a)
        out.append({
            "source": "afriqueemplois-sn", "country": "SN", "ledger_id": f"afriqueemplois-sn:{m.group(1)}", "id": m.group(1),
            "url": f"https://{HOST}/sn/post/{m.group(1)}",
            "title": text(h3.group(1)) if h3 else None,
            "level": next((b for b in badges if b and b != "EXCLUSIF"), None),
            "deadline": fr_date(text(d.group(1))) if d else None,
            "exclusive": "EXCLUSIF" in a,
            "language": "fr",
        })
    return out


def cmd_list(a):
    code, body = request(FRONT)
    if code != 200:
        die(f"{FRONT}: HTTP {code}", EXIT_PARTIAL)
    total = stated(body)
    if total is None:
        die(f"{FRONT}: 200 and no «N offres» on the page — the template changed; not an empty market", EXIT_PARTIAL)
    rows, seen, pages = [], set(), 1
    first = cards(body)
    if not first:
        die(f"{FRONT}: 200 and not one card in the page — the template changed; not an empty market", EXIT_PARTIAL)
    for c in first:
        if c["id"] not in seen:
            seen.add(c["id"])
            rows.append(c)
    for url in dict.fromkeys(CATEGORY_RE.findall(body)):
        if a.limit and len(rows) >= a.limit:
            break
        code, page = request(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        pages += 1
        for c in cards(page):
            if c["id"] not in seen:
                seen.add(c["id"])
                c["category_page"] = url.rsplit("/", 1)[1]
                rows.append(c)
    if a.limit:
        rows = rows[:a.limit]
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    n = len(rows)
    verdict = "equal" if n == total else (f"{th(total - n)} short" if n < total else f"{th(n - total)} more emitted")
    note(f"{th(n)} emitted from {pages} page(s) ({th(sum(r['exclusive'] for r in rows))} marked «EXCLUSIF», never opened), the site states {th(total)} — {verdict}.")
    note("the rest of the list is behind /api/load-more, refused in robots.txt: the shortfall is the site's, printed and not filled.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Emplois Sénégal (afriqueemplois.com/sn) — the cards the front and its category pages serve, the stated count beside them. Off by default (Q46). Issue #2619.")
    sub = p.add_subparsers(dest="cmd", required=True)
    l_ = sub.add_parser("list", help="the front and the category pages it links (up to 6 requests)")
    l_.add_argument("--limit", type=int)
    l_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
