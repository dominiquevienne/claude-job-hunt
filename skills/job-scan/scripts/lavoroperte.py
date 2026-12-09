#!/usr/bin/env python3
"""Lavoro per te — the employment portal of the Emilia-Romagna region (Italy). Issue #1059.

  lavoroperte.py jobs [--limit N]

THE ROOT LEADS TO A LOGIN; THE OFFERS ARE PUBLIC ELSEWHERE

`/` is a meta-refresh to `/MyPortal/faces/secure/welcome`, which redirects to a CAS login
(`/MyCas/login`, measured 2026-12-09 12:12Z). That login page itself links to
`/offerte-lavoro`, a public search app («Cerca lavoro»), and nothing there asks for a session
beyond the cookie the page sets. The host's rules (122 B, 2026-12-09 12:12:15Z) refuse only
`/MyAccount/register/confirm/` — no `Crawl-delay`; 2 s are ours.

THE LIST IS THE PAGE'S OWN POSTBACKS

`/offerte-lavoro/vacancy/cerca` is JSF/PrimeFaces 6.2. Its grid is empty and hidden until the
search is submitted: the adapter sends what the page sends — the search button's
`PrimeFaces.ab` (source `searchForm:j_idt49`, read from the page on every run, empty keyword),
then the grid's page change as PrimeFaces 6.2's `DataGrid.handlePagination` builds it
(`<grid>_pagination`, `_first`, `_rows`), with the page's own `ViewState`. The answer states its
total («355 risultati», `rowCount:355`, 2026-12-09 12:16:05Z), five cards a page.

EACH CARD, THEN EACH ADVERT

The card gives the title, the advert's path `/offerte-lavoro/<province>/<slug>/<id>` (the id is
the ledger key), the employer, the place and its province code, the contract tags, the ISTAT
occupation and the update time. The advert page carries a `JobPosting`: `datePosted` and
`validThrough` are read from it, and so is «Scade il ( DD-MM-YYYY )» the page shows; **the
EARLIER of the two closes the advert, and an advert already closed is not emitted.**

NEVER EMITTED

The `JobPosting`'s `applicationContact` and `description`, the card's description excerpt, and
the application form. No contact can be carried because no free text is.

NOT ONLY THE REGION

The portal publishes offers placed elsewhere in Italy too (a card in Roma on 2026-12-09): the
place is emitted as written, and `region` is not inferred from the portal.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import http.cookiejar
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
from _gated import gated_opener  # #1607: redirects follow only where the rules allow the target
import _ldjson

HOST = "lavoroperte.regione.emilia-romagna.it"
BASE = f"https://{HOST}"
SEARCH = f"{BASE}/offerte-lavoro/vacancy/cerca?ref=home"
GRID = "vacancyResultsForm:vacancyResultsDataGrid"
VIEWSTATE = re.compile(r'name="javax\.faces\.ViewState"[^>]*value="([^"]+)"')
XML_VIEWSTATE = re.compile(r'<update id="[^"]*javax\.faces\.ViewState[^"]*"><!\[CDATA\[(.*?)\]\]></update>', re.S)
FORM_ACTION = re.compile(r'<form id="searchForm"[^>]*action="([^"]+)"')
SEARCH_SOURCE = re.compile(r'PrimeFaces\.ab\(\{s:"(searchForm:[^"]+)",f:"searchForm",p:"searchForm"')
STATED = re.compile(r"rowCount:(\d+)")
PAGE_ROWS = re.compile(r"paginator:\{[^}]*?rows:(\d+)")
CARD = re.compile(r'(?s)<div id="job-(\d+)" class="job-item">(.*?)<div class="job-controls">')
LINK = re.compile(r'(?s)<a href="(/offerte-lavoro/[^"]+/(\d+))"[^>]*class="job-link[^"]*">(.*?)</a>')
UPDATED = re.compile(r'<time class="timeago" datetime="(\d{4}-\d{2}-\d{2})')
COMPANY = re.compile(r'(?s)<div class="company-name">(.*?)</div>')
LOCATION = re.compile(r'(?s)<div class="job-location">(.*?)</div>')
ISTAT = re.compile(r'(?s)<div class="job-istat">\s*<span>[^<]*</span>\s*<span[^>]*>(.*?)</span>')
TAG = re.compile(r'(?s)<span class="job-tag"[^>]*>(.*?)</span>')
PLACE = re.compile(r"^(.*?)\s*\(([A-Z]{2})\)$")
SHOWN = re.compile(r"Scade il\s*\(\s*(\d{2})-(\d{2})-(\d{4})\s*\)")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working — measured LIVE on 2026-12-09 (see the card).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[lavoroperte] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)
_OPENER = gated_opener(None, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, form=None, ajax=False):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9",
               "Accept": "application/xml, text/xml, */*; q=0.01" if ajax else "text/html,application/xhtml+xml"}
    if ajax:
        headers.update({"Faces-Request": "partial/ajax", "X-Requested-With": "XMLHttpRequest",
                        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    try:
        with _OPENER.open(urllib.request.Request(wire_url(url), data=data, headers=headers), timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def cards_of(xml):
    out = []
    for oid, body in CARD.findall(xml):
        link = LINK.search(body)
        if not link or link.group(2) != oid or not text(link.group(3)):
            out.append(None)
            continue
        loc = text(LOCATION.search(body).group(1)).lstrip("- ").strip() if LOCATION.search(body) else ""
        place = PLACE.match(loc)
        upd = UPDATED.search(body)
        out.append({
            "source": "lavoroperte", "country": "IT",
            "ledger_id": f"lavoroperte:{oid}", "id": oid,
            "url": BASE + link.group(1),
            "title": text(link.group(3)),
            "company": text(COMPANY.search(body).group(1)) if COMPANY.search(body) else None,
            "location": (place.group(1) if place else loc) or None,
            "province": place.group(2) if place else None,
            "istat_occupation": text(ISTAT.search(body).group(1)) if ISTAT.search(body) else None,
            "tags": [t for t in (text(x) for x in TAG.findall(body)) if t] or None,
            "updated": upd.group(1) if upd else None,
        })
    return out


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", v or "")
    return m.group(1) if m else None


def closes(page):
    """(datePosted, validThrough, the date the page shows, the earlier of the two written)."""
    posts = _ldjson.postings(page)
    p = posts[0] if posts else {}
    valid = day(_ldjson.label(p.get("validThrough")))
    s = SHOWN.search(text(page))   # «Scade il ( DD-MM-YYYY )» is split by tags in the markup
    shown = f"{s.group(3)}-{s.group(2)}-{s.group(1)}" if s else None
    written = [d for d in (valid, shown) if d]
    return day(_ldjson.label(p.get("datePosted"))), valid, shown, (min(written) if written else None)


def postback(action, vs, fields, get=fetch):
    form = {"javax.faces.partial.ajax": "true"}
    form.update(fields)
    form["javax.faces.ViewState"] = vs
    code, xml = get(BASE + action, form, ajax=True)
    if code != 200 or "<partial-response" not in xml:
        return code, xml, vs
    m = XML_VIEWSTATE.search(xml)
    return code, xml, (m.group(1) if m else vs)


def cmd_jobs(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today().isoformat()
    code, page = get(SEARCH)
    if code != 200:
        die(f"{SEARCH}: HTTP {code}", EXIT_PARTIAL)
    vs, act, src = VIEWSTATE.search(page), FORM_ACTION.search(page), SEARCH_SOURCE.search(page)
    if not (vs and act and src):
        die(f"{SEARCH}: no ViewState, search form or search behaviour — the page changed; a misreading, not an empty board.")
    vs, action, source = html_mod.unescape(vs.group(1)), html_mod.unescape(act.group(1)), src.group(1)
    code, xml, vs = postback(action, vs, {
        "javax.faces.source": source, "javax.faces.partial.execute": "searchForm",
        "javax.faces.partial.render": "vacancyResultsForm:vacancyResultsGroup @(.ui-datatable) searchForm:keywordInput",
        source: source, "searchForm": "searchForm", "searchForm:keywordInput": ""}, get)
    s, r = STATED.search(xml), PAGE_ROWS.search(xml)
    if code != 200 or not s or not r:
        die(f"the search postback answered HTTP {code} without `rowCount` — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
    stated, rows = int(s.group(1)), int(r.group(1))
    seen, bad, pages, failed, twice = {}, 0, 0, None, 0
    first = 0
    while True:
        pages += 1
        got = cards_of(xml)
        if not got:
            failed = f"first={first}: no card"
            break
        for rec in got:
            if rec is None:
                bad += 1
            elif rec["id"] in seen:
                twice += 1          # the list moved under the walk: a newer offer pushed this one a page down
            else:
                seen[rec["id"]] = rec
        first += rows
        if first >= stated or (a.limit and len(seen) >= a.limit):
            break
        code, xml, vs = postback(action, vs, {
            "javax.faces.source": GRID, "javax.faces.partial.execute": GRID, "javax.faces.partial.render": GRID,
            "javax.faces.behavior.event": "page", "javax.faces.partial.event": "page",
            f"{GRID}_pagination": "true", f"{GRID}_first": str(first), f"{GRID}_rows": str(rows),
            "vacancyResultsForm": "vacancyResultsForm"}, get)
        if code != 200:
            failed = f"first={first}: HTTP {code}"
            break
    emitted = closed = undated = unread = 0
    for rec in list(seen.values())[: a.limit or None]:
        code, ad = get(rec["url"])
        if code != 200:
            unread += 1
            note(f"{rec['url']}: HTTP {code} — not emitted, named here")
            continue
        posted, valid, shown, end = closes(ad)
        if end and end < today:
            closed += 1
            continue
        if not end:
            undated += 1
        rec.update({"posted": posted, "closes": end, "valid_through_ldjson": valid, "closes_shown": shown})
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    short = stated - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {rows} read; the search states {stated}; {len(seen)} distinct, {twice} read twice, {bad} unreadable card(s); "
         f"{emitted} emitted, {closed} already closed by the earlier written date and not emitted, {undated} with no date written, "
         f"{unread} advert page(s) unread" + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the search states**" + (" — a card read twice is the list moving under the walk "
            "(sorted by publication: an offer published meanwhile lands on a page already read)" if twice else "") + "." if short > 0 else ".")
         + " Never emitted: the advert's applicationContact and description, the card's excerpt.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or unread or short > 0:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Emilia-Romagna's public-employment offers (Lavoro per te), from its public search.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the search states, page by page, each advert read for its closing date")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
