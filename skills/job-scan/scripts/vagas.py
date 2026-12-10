#!/usr/bin/env python3
"""Vagas.com (`www.vagas.com.br`, Brazil): a national job board. A search's adverts are
emitted only when the advert's own `validThrough` has not passed.

  vagas.py jobs --q "analista de sistemas" [--where "são paulo"] [--pages N] [--limit N]

THE LIST

A search is the board's own address `/vagas-de-<term>` or `/vagas-de-<term>-em-<city>`,
as the sitemap lists it (114 such addresses on 2026-12-08). The slug is the term lowercased,
accents removed, anything else joined by «-». The page is rendered server-side:
- its `<h1>` states the total («266 vagas de emprego para recepcionista»). The board may
  answer in Spanish to a client that does not ask for Portuguese: this one asks (`pt-BR`);
- each page has 40 cards;
- the next page is the board's own `<link rel='next' href='?pagina=N'>`.
A run reads `--pages` list pages (default 1, declared in the run line).

WHAT IS OPEN

A card shows a date, which is not a deadline. **Each advert page is read** for its JSON-LD
`JobPosting`. Only an advert whose `validThrough` is today or later is emitted. An advert
page with no readable `validThrough` is counted, never emitted. So a run of N cards is about
N advert requests, 2 s apart.

The rules (2026-12-08): `*` refuses `/auth/`, `/api/`, `/v1/`, `/vagas/pesquisas`, `/users/`
and seven more. None is asked: `/vagas-de-…`, `?pagina=N` and `/vagas/vN/<slug>` are
permitted. No `Crawl-delay`: 2 s are ours.

EACH ADVERT

From its card:
- the id (`data-id-vaga`) and address `/vagas/vN/<slug>`;
- the title, the employer as the card writes it, the level («Pleno», «Auxiliar/Operacional»…)
  and the city.

From its page:
- `datePosted` (`posted`) and `validThrough` (`closes`).

**The description is the employer's text and is not copied.**
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.vagas.com.br"
BASE = f"https://{HOST}"
DEFAULT_PAGES = 1
CARD = re.compile(r'(?s)<li class="vaga [^"]*">(.*?)</li>')
ID = re.compile(r'data-id-vaga="(\d+)"')
LINK = re.compile(r'href="(/vagas/v(\d+)/[^"#?]+)"')
TITLE = re.compile(r'(?s)<a class="link-detalhes-vaga"[^>]*\stitle="([^"]*)"')
EMPLOYER = re.compile(r'(?s)<span class="emprVaga">(.*?)</span>')
LEVEL = re.compile(r'(?s)<span class="nivelVaga">(.*?)</span>')
CITY = re.compile(r'(?s)<div class="vaga-local">\s*(?:<i [^>]*></i>)?([^<]*)<')
NEXT = re.compile(r"<link rel=['\"]next['\"] href=['\"]\?pagina=(\d+)['\"]")
STATED = re.compile(r"<h1[^>]*>\s*([\d.]+)\s")   # «266 vagas de emprego…» (pt), «266 anuncios…» (es)
LDJSON = re.compile(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every advert
# emitted. **SCOPE: the cards of --pages list pages of ONE search, each kept only when its own
# advert page states a validThrough of today or later.** Zero open is a run that held.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[vagas] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def slug(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def search_url(q, where=None, page=1):
    if not slug(q):
        die("--q has no letter or digit once accents are removed.")
    path = f"/vagas-de-{slug(q)}" + (f"-em-{slug(where)}" if where and slug(where) else "")
    return BASE + path + (f"?pagina={page}" if page > 1 else "")


def cards(page):
    """[(id, record or None)] in the page's order."""
    out = []
    for body in CARD.findall(page):
        i = ID.search(body)
        link = LINK.search(body)
        t = TITLE.search(body)
        if not (i and link and t and text(t.group(1))) or link.group(2) != i.group(1):
            out.append((i.group(1) if i else None, None))
            continue
        e, lv, c = EMPLOYER.search(body), LEVEL.search(body), CITY.search(body)
        out.append((i.group(1), {
            "source": "vagas", "country": "BR",
            "ledger_id": f"vagas:{i.group(1)}", "id": i.group(1), "url": BASE + link.group(1),
            "title": text(t.group(1)),
            "employer": (text(e.group(1)) or None) if e else None,
            "level": (text(lv.group(1)) or None) if lv else None,
            "location": (text(c.group(1)) or None) if c else None,
        }))
    return out


def posting(page):
    """The page's JobPosting (dict) or None."""
    for raw in LDJSON.findall(page or ""):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        for x in (d if isinstance(d, list) else [d]):
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def day(v):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(v or ""))
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    rep = {"stated": None, "pages": 0, "cards": 0, "expired": 0, "undated": 0, "unreadable": 0,
           "stopped": None}
    seen, emitted, n = set(), 0, 1
    while n <= a.pages:
        url = search_url(a.q, a.where, n)
        code, page = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}" + (" (the search has no page)" if code == 404 else ""))
            rep["stopped"] = f"list page {n}: HTTP {code}"
            break
        if n == 1:
            m = STATED.search(page)
            rep["stated"] = int(m.group(1).replace(".", "")) if m else None
        got = cards(page)
        if not got:
            if n == 1 and rep["stated"]:
                die(f"{url}: «{rep['stated']} vagas» and no card — the page changed.", EXIT_PARTIAL)
            if n == 1 and rep["stated"] is None:
                die(f"{url}: neither a stated total nor a card — a misreading, not an empty search.",
                    EXIT_PARTIAL)
            break
        rep["pages"] += 1
        for vid, rec in got:
            if vid in seen and vid is not None:
                continue
            seen.add(vid)
            rep["cards"] += 1
            if rec is None:
                rep["unreadable"] += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            ac, ap = get(rec["url"])
            jp = posting(ap) if ac == 200 else None
            if jp is None:
                rep["unreadable"] += 1
                continue
            closes = day(jp.get("validThrough"))
            if closes is None:
                rep["undated"] += 1
                continue
            if closes < today:
                rep["expired"] += 1
                continue
            rec["posted"] = day(jp.get("datePosted"))
            rec["closes"] = closes
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            rep["stopped"] = f"--limit {a.limit}"
            break
        nx = NEXT.search(page)
        if not nx:
            break
        n = int(nx.group(1))
    head = "0 open today" if not emitted else f"{emitted} open advert(s) emitted"
    note(f"{head}. Search {search_url(a.q, a.where)} states {rep['stated']} vagas; {rep['pages']} page(s) "
         f"read (--pages {a.pages}), {rep['cards']} card(s): {rep['expired']} past their own validThrough, "
         f"{rep['undated']} without one (not emitted), {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['stopped']}" if rep["stopped"] else "") + "."
         + (f" 0 open today among the {rep['expired'] + rep['undated']} read." if not emitted and rep["expired"] + rep["undated"] else ""))
    if rep["unreadable"] or (rep["stopped"] or "").startswith("list page"):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Vagas.com (Brazil): a search's adverts whose own validThrough has not passed.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the open adverts of one search, read from its list pages")
    j.add_argument("--q", required=True, help="the search term, as the board's /vagas-de-<term>")
    j.add_argument("--where", help="a city, as the board's -em-<city>")
    j.add_argument("--pages", type=int, default=DEFAULT_PAGES, help="list pages to read (40 cards each)")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
