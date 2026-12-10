#!/usr/bin/env python3
"""elempleo.com (`www.elempleo.com`): Colombia's list `/co/ofertas-empleo/` and the pages its own
pager helper writes, a declared sample by default and every page under `--full`; Costa Rica's list,
page 1 only, because its pager writes no address.

  elempleo.py list --country CO [--max-pages N | --full] [--limit N]
  elempleo.py list --country CO,CR

THE RULES (#2003): both tokens fall under `*`, which allows the lists and the adverts. Every URL is
guarded with `agents=("claude-user",)`. Never asked: `/co/iniciar-sesion`, `GetLoginUrlForOffer`,
the alert form (its reCAPTCHA is never touched), CV pages, and **the search request** — a POST
carrying an anti-forgery token (`__RequestVerificationToken`), the stop rule of 08.12. 2 s between
requests.

THE ROUTE, CO: the page carries its state in `data-pagination` (`pageIndex`, `pageResultSize`,
`totalPages`, `totalRecords`) and renders its pager client-side with the Handlebars helper
`newPage`, defined in the page's own `ResultJobOffers.min.js` (read 2026-12-09): it takes the
list's path, drops a trailing `/N`, appends `/<N>` clamped to [1, `totalPages`], and returns the bare
path for page 1. So page N is `/co/ofertas-empleo/N` **as the helper writes it**, N ≤ `totalPages`.
Each page server-renders 20 cards. 1 193 pages on 2026-12-09, so the default reads a declared
SAMPLE (`--max-pages`, 5) and `--full` reads them all.

THE ROUTE, CR: a different front end (other scripts). Its `ResultJobOffers.min.js` registers no
`newPage`, and every pager click calls the search request; **so CR writes no page-2 address**, and
only page 1 is read (50 of 445 on 2026-12-09), declared on the run line.

REPEATS: the list is sorted newest first and moves while it is read; a card met again on a later
page (11 of 20 on page 2, ab, 16:34Z) is dropped and counted. The record comes from the visible card
— title, employer, place, salary, contract and modality (CO), and the posting date as shown — never
from the `data-ga4-offerdata` analytics. The board writes no close date, so an advert
posted more than `--max-age` days ago (60 by default) is counted apart and not emitted; «Hace N semanas» is
read as 7N days, its most recent reading. No advert page is opened.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.elempleo.com"
BASE = f"https://{HOST}"
LISTS = {"CO": "/co/ofertas-empleo/", "CR": "/cr/ofertas-empleo/"}
PAGED = {"CO"}                # instances whose own pager helper writes page addresses
WALL_AFTER = 3          # consecutive server errors that stop a walk (#2003: no page past 500 served)
SAMPLE_PAGES = 5
NEVER = ("/co/iniciar-sesion", "/cr/iniciar-sesion", "GetLoginUrlForOffer", "/hoja-de-vida", "/alertas")
MONTHS = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6, "jul": 7, "ago": 8, "sep": 9, "set": 9,
          "oct": 10, "nov": 11, "dic": 12}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "salary_as_shown",
        "contract_as_shown", "modality_as_shown", "posted_as_shown", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "elempleo", "host": "www.elempleo.com", "by": "robots-comment", "clause": "comment in robots.txt",
           "says": "Use of any device, tool, or process designed to data mine or scrape the content, using automated means, "
                   "it is prohibited without prior written permission from ELEMPLEO",
           "at": "https://www.elempleo.com/robots.txt", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[elempleo] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    if any(x in url for x in NEVER):
        die(f"{url}: never asked (#2003)", EXIT_REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "es"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def state(page):
    m = re.search(r'data-pagination="([^"]+)"', page)
    if not m:
        return {}
    try:
        return json.loads(htmlmod.unescape(m.group(1)))
    except ValueError:
        return {}


def posted(shown, today):
    s = (shown or "").strip().lower().replace("publicado", "").strip()
    if s == "hoy":
        return today
    if s == "ayer":
        return today - datetime.timedelta(days=1)
    m = re.fullmatch(r"hace\s+(\d+)\s+d[ií]as?", s)
    if m:
        return today - datetime.timedelta(days=int(m.group(1)))
    m = re.fullmatch(r"(\d{1,2})\s+(?:de\s+)?([a-z]{3})[a-z.]*\s+(?:de\s+)?(\d{4})", s)
    if m and m.group(2) in MONTHS:
        try:
            return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            return None
    return None


def age_days(shown, today):
    """Days since the advert was posted, by its most recent reading: «Hace 2 semanas» → 14. None when nothing reads."""
    d = posted(shown, today)
    if d is not None:
        return (today - d).days
    m = re.fullmatch(r"hace\s+(\d+)\s+(semana|mes)(?:e?s)?", (shown or "").strip().lower().replace("publicado", "").strip())
    if not m:
        return None
    return 7 * int(m.group(1)) if m.group(2) == "semana" else 30 * int(m.group(1)) + 29


def _labelled(seg, label):
    m = re.search(r'<div class="text-blue-petrol-dark">\s*([^<]*?)\s*</div>\s*<div class="small-text[^"]*">\s*'
                  + label + r'\s*</div>', seg)
    return text(m.group(1)) or None if m else None


def cards_co(page, today):
    out, seen = [], set()
    starts = [m.start() for m in re.finditer(r'<a class="[^"]*js-offer-title[^"]*"\s+href="/co/ofertas-trabajo/', page)]
    for k, i in enumerate(starts):
        seg = page[i:starts[k + 1] if k + 1 < len(starts) else len(page)]
        seg = seg.split('<div class="hover-box', 1)[0]
        t = re.match(r'<a [^>]*href="(/co/ofertas-trabajo/[^"]*?-(\d+))"[^>]*>(.*?)</a>', seg, re.S)
        if not t:
            out.append(None)
            continue
        if t.group(2) in seen:
            continue                      # the same card's hover copy
        seen.add(t.group(2))
        emp = re.search(r'js-offer-company[^"]*">(.*?)</span>', seg, re.S)
        date = re.search(r'js-offer-date[^"]*">\s*(?:<i[^>]*></i>)?(.*?)</span>', seg, re.S)
        city = re.search(r'js-offer-city[^"]*">(.*?)</span>', seg, re.S)
        shown = text(date.group(1)) if date else None
        d = posted(shown, today)
        out.append({"id": t.group(2), "url": BASE + t.group(1), "title": text(t.group(3)) or None,
                    "employer": text(emp.group(1)) if emp else None, "location": text(city.group(1)) if city else None,
                    "salary_as_shown": _labelled(seg, "Salario"), "contract_as_shown": _labelled(seg, "Tipo de contrato"),
                    "modality_as_shown": _labelled(seg, "Modalidad laboral"), "posted_as_shown": shown,
                    "posted": d.isoformat() if d else None})
    return out


def cards_cr(page, today):
    out = []
    for path, block in re.findall(r'<div[^>]*data-url="(/cr/ofertas-trabajo/[^"]+)"[^>]*>(.*?)(?=<div[^>]*data-url="/cr/|\Z)', page, re.S):
        t = re.search(r'<h2[^>]*>\s*<a [^>]*href="' + re.escape(path) + r'"[^>]*>(.*?)</a>', block, re.S)
        if not t:
            out.append(None)
            continue
        emp = re.search(r'<h3[^>]*>.*?<span[^>]*>\s*<span[^>]*>(.*?)</span>', block, re.S)
        sal = re.search(r'<span[^>]*data-ws="[^"]*"[^>]*>(.*?)</span>', block, re.S)
        city = re.search(r'<i[^>]*></i>\s*([^<]+?)\s*</span>\s*<span[^>]*>\s*country', block)
        pub = re.search(r'(Publicado[^<]*)</span>', block)
        shown = text(pub.group(1)) if pub else None
        d = posted(shown, today)
        out.append({"id": path.rstrip("/").rsplit("/", 1)[1], "url": BASE + path, "title": text(t.group(1)) or None,
                    "employer": text(emp.group(1)) if emp else None, "location": text(city.group(1)) if city else None,
                    "salary_as_shown": text(sal.group(1)) if sal else None, "contract_as_shown": None,
                    "modality_as_shown": None, "posted_as_shown": shown, "posted": d.isoformat() if d else None})
    return out


def walk(country, a, get, today):
    first = BASE + LISTS[country]
    read = cards_co if country == "CO" else cards_cr
    seen, emitted, dup, missed, unread, undated, n, last = set(), 0, 0, 0, [], 0, 1, 1
    st = {}
    failing, wall, weeks, old = 0, None, 0, 0
    while n <= last:
        url = first if n == 1 else first.rstrip("/") + f"/{n}"
        code, page = get(url)
        got = read(page, today) if code == 200 else []
        if not got:
            if n == 1:
                note(f"{country}: {url}: HTTP {code}, no card — the markup changed; a misreading, not an empty board.")
                return "partial"
            unread.append(url)
            note(f"{country}: {url}: HTTP {code}, no card — not read, named here")
            failing = failing + 1 if code >= 500 else 0
            if failing >= WALL_AFTER and n < last:
                # measured 2026-12-09 (CO, `--full`): every page from 501 to 1 193 answered 500 or 504 while
                # the pager wrote them all — the server serves no page past 500. Not asked any further.
                wall = (n - WALL_AFTER + 1, n + 1, last)
                note(f"{country}: {WALL_AFTER} pages in a row answered a server error from page {wall[0]}: pages "
                     f"{wall[1]}–{last} are NOT ASKED ({last - n} page(s)), counted unread")
                break
            n += 1
            continue
        failing = 0
        if n == 1:
            st = state(page)
            total_pages = int(st.get("totalPages") or 1)
            if country in PAGED:
                last = total_pages if a.full else min(total_pages, a.max_pages or SAMPLE_PAGES)
        for c in got:
            if c is None:
                missed += 1
                continue
            if c["id"] in seen:
                dup += 1
                continue
            seen.add(c["id"])
            age = age_days(c["posted_as_shown"], today)
            if age is not None and age > a.max_age:
                old += 1
                continue
            if c["posted"] is None:
                undated += age is None
                weeks += bool(re.fullmatch(r"(?i)hace\s+\d+\s+semanas?", (c.get("posted_as_shown") or "").strip()))
            if a.limit and emitted >= a.limit:
                continue
            rec = dict(c, source="elempleo", country=country, ledger_id=f"elempleo:{country.lower()}:{c['id']}")
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
        n += 1
    tp, tr = st.get("totalPages"), st.get("totalRecords")
    if country in PAGED:
        scope = (f"{last} page(s) of {tp}" + ("" if a.full or last == tp else
                 f" — a SAMPLE (`--full` reads all {tp}, about {round(int(tp or 0) * _PACE.delay / 60)} min at {_PACE.source()})"))
    else:
        scope = (f"page 1 of {tp} — the only page this instance's pager gives an ADDRESS to (its helper writes none; "
                 f"every click calls the search request, never asked)")
    note(f"{country}: {scope}, {len(unread) + (wall[2] - wall[1] + 1 if wall else 0)} unread; {len(seen)} distinct ({dup} repeated, dropped), {missed} card(s) "
         f"that do not read, {old} posted more than {a.max_age} days ago, set aside; {weeks} shown only in weeks (emitted, `posted` null: a week is "
         f"not a day), {undated} with no readable age (emitted); **{emitted} emitted**; "
         f"the page states `totalRecords` {tr}.")
    if unread or missed or wall:
        return "partial"
    return "ok" if emitted else "empty"


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    asked = [c.strip().upper() for c in a.country.split(",") if c.strip()]
    bad = [c for c in asked if c not in LISTS]
    if bad:
        die(f"unknown instance(s) {', '.join(bad)}; exercised: {', '.join(LISTS)}")
    results = [walk(c, a, get, today) for c in asked]
    if all(r == "empty" for r in results):
        sys.exit(EXIT_BROKEN)
    if any(r in ("partial", "empty") for r in results):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="elempleo.com: CO's list and the pages its pager writes; CR's page 1.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the list of each instance")
    s_.add_argument("--country", default="CO", help=f"one or more of {','.join(LISTS)}, comma-separated")
    s_.add_argument("--max-pages", type=int, help=f"CO sample size in pages (default {SAMPLE_PAGES})")
    s_.add_argument("--full", action="store_true", help="CO: read every page the pager writes")
    s_.add_argument("--max-age", type=int, default=60, help="the board writes no close date: adverts posted more than N days ago are counted, not emitted (60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
