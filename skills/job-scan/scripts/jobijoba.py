#!/usr/bin/env python3
"""Jobijoba France (`www.jobijoba.com`) — the HelloWork group's aggregator, through the one path its rules open to us.

  jobijoba.py search [--what TEXT] [--where PLACE --where-type region|city] [--pages N]

THE RULES NAME US, AND OPEN EXACTLY ONE PATH

The 884-byte `robots.txt` (md5 `422073d59d0f`, 2026-12-08) has a group for
`ClaudeBot` and `Claude-User` that says `Allow: /fr/query/` and nothing else,
while `*` refuses `/fr/query/`, `/fr/redirect/`, `/fr/rss`. **We read
`/fr/query/` and its own pager, and nothing the `*` group closes**: the offers'
`/fr/redirect/offer/<editor>/<hash>` links are carried as the record's `url`
for a person to open, and never fetched. Some offers are hosted by Jobijoba
itself, `/fr/annonce/<editor>/<hash>` (`hosted: true`); they are not fetched
either — the card carries what is read.

THE BOARD IS NOT SWEPT

`/fr/query/` states «Filtrer parmi **2 894 978** offres d'emploi» (2026-12-08),
thirty a page — a search, not a list to exhaust. `search` asks the site's own
query fields, as the page's own links spell them (`what`, `where` with
`where_type`, `perimeter`), and reads `--pages` pages (3 by default).

**The next pages do NOT take the query's fields.** The «Voir les 30 offres
d'emploi suivantes» button (`/build/results.*.js`) calls `GET /fr/ajax_pagination`
with `getFormData()` (`/build/8298.*.js`) plus `page`, `editor_id`, `clean`,
`category` from its own `data-*`; `getFormData` sends `whats` and `whatUrls`
(JSON of the search tags by type — company, sector, jobtitle, unknown), `where`
and `where_type` (the place tag), `perimeter`, `period`, `contract_type`,
`remote_work_type`. Sent `what=Infirmier` instead, the pager answered the
UNFILTERED page 2 — all 30 ids of it (2026-12-08). The tags are read from the
page itself, which seeds them (`$("#form_what_input").tagsinput("add", {libelle,
url, type})`), so the pager is asked exactly what a browser would ask. The
period, contract and remote filters are not offered: their pager values were
not established.

EACH CARD

`<div class="offer" data-id="ad_<hash>">`: the title (`h3`), and features
tagged by their icon — place (`icon-map-marker`), contract (`icon-register`),
employer (`icon-apartment`), trade (`icon-resume-briefcase`), salary as written
(`icon-banknot`), remote work (`icon-home`) — the publication date as written
(«26 octobre», no year), and the «Sponsorisé» mark. The teaser is never
copied.

No `Crawl-delay` is written; 2 s are ours.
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

HOST = "www.jobijoba.com"
QUERY = f"https://{HOST}/fr/query/"
PAGER = f"https://{HOST}/fr/ajax_pagination"
TOTAL = re.compile(r"Filtrer parmi\s*(\d[\d\s.]*)\s*offres|\(sur\s*(\d[\d\s.]*)\)")
CARD_SPLIT = re.compile(r'<div class="offer" data-id="ad_([0-9a-f]+)">')
# two shapes (2026-12-08): `/fr/redirect/offer/<editor>/<hash>` (the partner's site, through a redirect `*` closes)
# and `/fr/annonce/<editor>/<hash>` (an advert page Jobijoba hosts itself) — 2 of 30 on a Bordeaux «comptable» page
LINK = re.compile(r'<a href="(https://www\.jobijoba\.com/fr/(redirect/offer|annonce)/(\d+)/[0-9a-f]+)"[^>]*class="offer-link"')
TITLE = re.compile(r'(?s)<h3 class="offer-header-title">(.*?)</h3>')
FEATURE = re.compile(r'(?s)<(?:span|div) class="feature">\s*<span class="iconwrap">\s*<span class="(icon-[a-z-]+)"></span>\s*</span>(.*?)</(?:span|div)>\s*(?=<(?:span|div) class="feature">|</div>)')
DATE = re.compile(r'(?s)<span class="text-primary publication_date">(.*?)</span>')
NEXT = re.compile(r'<div class="button-primary next[^"]*"([^>]*)>')
SEED = re.compile(r'#form_(what|where)_input"\)\.tagsinput\("add",\s*\{\s*libelle:\s*"([^"]*)",\s*url:\s*"([^"]*)",\s*type:\s*"([^"]*)"')
TAG_TYPES = ("company", "sector", "jobtitle", "unknown")   # getFormData's own keys, in its order
DATA = re.compile(r'data-([a-z-]+)="([^"]*)"')
ICONS = {"icon-map-marker": "location", "icon-register": "contract", "icon-apartment": "employer",
         "icon-resume-briefcase": "trade", "icon-banknot": "salary_text", "icon-home": "remote"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1106: what a `search` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every offer emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "jobijoba-fr", "host": "www.jobijoba.com", "by": "terms", "clause": "§ 8.2",
           "says": "l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier "
                   "le Contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» "
                   "notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite, à moins que "
                   "HELLOWORK n’ait conclu une convention de licence écrite…",
           "means": "using automated systems or software to extract data from the site (screen scraping, web scraping), for "
                   "any purpose, commercial or not, is strictly forbidden, unless HELLOWORK has signed a written licence",
           "at": "https://www.jobijoba.com/fr/cgu", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobijoba] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    if parts.path.startswith("/fr/redirect/"):
        die(f"{url}: `/fr/redirect/` is closed by the `*` group and is never fetched.", EXIT_REFUSED)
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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def query(a):
    q = [("what", a.what or "")]
    if a.where:
        q += [("where", a.where), ("where_type", a.where_type or "city")]
    q.append(("perimeter", "0"))
    return q


def form_data(page):
    """What `getFormData()` sends, from the tags the page seeds — or None if a tag has a type it does not know."""
    whats, urls = {k: [] for k in TAG_TYPES}, {k: [] for k in TAG_TYPES}
    where, where_type = "", ""
    for box, label, url, kind in SEED.findall(page):
        if box == "where":
            where, where_type = where or url, where_type or kind
            continue
        if kind not in whats:
            return None
        whats[kind].append(html_mod.unescape(label))
        urls[kind].append(html_mod.unescape(url))
    dump = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    return [("whats", dump(whats)), ("whatUrls", dump(urls)), ("where", where), ("where_type", where_type),
            ("perimeter", "0"), ("period", ""), ("contract_type", ""), ("remote_work_type", "")]


def cards(page):
    """[(hash, record or None)] for each offer card of a page or a pager answer."""
    out = []
    bits = CARD_SPLIT.split(page)
    for i in range(1, len(bits) - 1, 2):
        h, body = bits[i], bits[i + 1]
        link, title = LINK.search(body), TITLE.search(body)
        if not link or not title or not text(title.group(1)):
            out.append((h, None))
            continue
        rec = {"source": "jobijoba", "country": "FR", "ledger_id": f"jobijoba:{h}", "id": h,
               "url": link.group(1), "editor_id": link.group(3), "hosted": link.group(2) == "annonce",
               "title": text(title.group(1))}
        for icon, val in FEATURE.findall(body):
            if icon in ICONS and ICONS[icon] not in rec:
                rec[ICONS[icon]] = text(val) or None
        d = DATE.search(body)
        rec["posted_text"] = text(d.group(1)) if d else None
        rec["sponsored"] = 'class="sponsorised"' in body
        out.append((h, rec))
    return out


def next_button(page):
    m = NEXT.search(page)
    return dict(DATA.findall(m.group(1))) if m else None


def cmd_search(a):
    q = query(a)
    url = QUERY + "?" + urllib.parse.urlencode(q)
    code, page = fetch(url)
    if code != 200:
        die(f"{url}: HTTP {code}.")
    t = TOTAL.search(text(page))
    if not t:
        die(f"{url}: no «Filtrer parmi N offres» — the page changed; a misreading, not an empty search.", EXIT_PARTIAL)
    total = int(re.sub(r"\D", "", t.group(1) or t.group(2)))
    form = form_data(page)
    if form is None:
        die(f"{url}: a search tag of a type `getFormData` does not know — the page changed.", EXIT_PARTIAL)
    no_what_tag = json.loads(form[0][1]) == {k: [] for k in TAG_TYPES}
    if (a.what and no_what_tag) or (a.where and not form[2][1]):
        die(f"{url}: the page did not seed the tag the query names — its next pages would not be this search.", EXIT_PARTIAL)
    seen, emitted, bad, repeated, pages, failed = set(), 0, 0, 0, 0, None
    while True:
        pages += 1
        got = cards(page)
        if not got and total:
            failed = f"page {pages}: no card"
            break
        for h, rec in got:
            if rec is None:
                bad += 1
                continue
            if h in seen:
                repeated += 1
                continue
            seen.add(h)
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if pages >= a.pages or (a.limit and emitted >= a.limit):
            break
        nb = next_button(page)
        if not nb or not nb.get("next-page"):
            break
        url = PAGER + "?" + urllib.parse.urlencode(form + [("page", nb["next-page"]), ("editor_id", nb.get("editor-id", "")),
                                                           ("clean", nb.get("clean-url", "")), ("category", nb.get("category", ""))])
        code, page = fetch(url)
        if code != 200:
            failed = f"page {pages + 1}: HTTP {code}"
            break
    note(f"{pages} page(s) read of a search that states {total}; {len(seen)} distinct, {emitted} emitted, "
         f"{repeated} repeated across pages, {bad} card(s) unreadable" + (f"; FAILED at {failed}" if failed else "")
         + ". **A search, not a sweep**: the rest of the stated total is not read by design.")
    if not emitted and total:
        sys.exit(EXIT_BROKEN)
    if failed or bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Jobijoba France's search, on the one path its rules open to this project.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="the site's own query, a few pages of thirty")
    s.add_argument("--what", help="keywords, e.g. comptable")
    s.add_argument("--where", help="a town or a region, as the site spells it (Bordeaux, Ile-de-france)")
    s.add_argument("--where-type", choices=("city", "region"), help="what --where names (city by default)")
    s.add_argument("--pages", type=int, default=3)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_search)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
