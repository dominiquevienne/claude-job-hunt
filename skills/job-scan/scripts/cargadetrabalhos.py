#!/usr/bin/env python3
"""Carga de Trabalhos (`cargadetrabalhos.pt`, Portugal): communication, design and audiovisual jobs, read from its own
list and pager. Issue #2141.

  cargadetrabalhos.py list [--limit N]

OFF BY DEFAULT: the terms say «É proibido o uso de robôs, bots ou qualquer ferramenta automatizada para aceder ou manipular
o site» (`REFUSED`, #2273). Nothing is sent, not even for `robots.txt`, until the user writes
`boards.cargadetrabalhos.terms_acknowledged: true` (owner, Q48, 2026-12-11).

THE RULES (`robots.txt`, 2026-12-23): `*` allows `/` and refuses `/wp-admin/`. No `Crawl-delay`: 3 s of our own.

THE LIST: `/ofertas/` states «1–20 de 114 ofertas» (2026-12-23), 20 adverts a page; its pager is written
`https://cargadetrabalhos.pt/ofertas/page/N/`, and each page is read from the link the previous one writes, to the end.
The jobs sitemap listed 124: featured adverts sit outside the stated count. Every run says both.

AN ADVERT: an `<article class="… noo_job …">` (the Noo JobMonster theme) with `<h3 class="loop-item-title">` the title and
its address, `job-company`, `job-type`, `job-location`, `<time datetime=…>` and `job-date__posted` / `job-date__closing`
written «23 de Dezembro, 2026» and « - 23 de Janeiro, 2027». A post whose closing day is past is still shown on the site:
it is counted apart, never emitted.

THE RECORD: `cargadetrabalhos:<slug>`, the advert's address, title, employer, place, type, category, posted, closes.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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

HOST = "cargadetrabalhos.pt"
BASE = f"https://{HOST}"
LIST = "/ofertas/"
PAGE = re.compile(r"^/ofertas/page/(\d{1,3})/$")
ARTICLE = re.compile(r'<article\b[^>]*class="([^"]*\bnoo_job\b[^"]*)"[^>]*>(.*?)</article>', re.S)
TITLE = re.compile(r'<h3 class="loop-item-title"[^>]*>\s*<a\b[^>]*?\bhref="(https://cargadetrabalhos\.pt/ofertas/([a-z0-9][a-z0-9-]*)/)"'
                   r'[^>]*>(.*?)</a>', re.S)
SPAN = {k: re.compile(r'<span[^>]*class="%s"[^>]*>(.*?)</span>\s*(?=<span|</p>|$)' % k, re.S)
        for k in ("job-company", "job-type", "job-location", "job-category")}
POSTED = re.compile(r'<span class="job-date__posted"\s*>(.*?)</span>', re.S)
CLOSING = re.compile(r'<span class="job-date__closing"\s*>(.*?)</span>', re.S)
STATED = re.compile(r"(\d+)\s*[–-]\s*(\d+) de (\d+) ofertas")
DAY = re.compile(r"^-?\s*(\d{1,2}) de ([A-Za-zçÇ]+),? (\d{4})$")
MONTHS = {m: i for i, m in enumerate(("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
                                      "setembro", "outubro", "novembro", "dezembro"), 1)}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "type", "category", "posted", "closes")
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "cargadetrabalhos", "host": "cargadetrabalhos.pt", "by": "terms", "clause": "the terms and conditions",
           "says": "É proibido o uso de robôs, bots ou qualquer ferramenta automatizada para aceder ou manipular o site.",
           "means": "the use of robots, bots or any automated tool to access or manipulate the site is forbidden",
           "at": "https://cargadetrabalhos.pt/termos-e-condicoes/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cargadetrabalhos] {msg}", file=sys.stderr)


def addressed(url):
    """Only `/ofertas/` and `/ofertas/page/N/` on this host, over https, without a query."""
    u = urllib.parse.urlsplit(url)
    return (u.scheme == "https" and u.netloc == HOST and (u.path == LIST or bool(PAGE.match(u.path)))
            and not u.query and not u.fragment)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url):
    """(code, body). No refusal is retried."""
    if not addressed(url):
        die(f"{url}: not the list or its pager — refused before sending", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


def day(s):
    m = DAY.match(text(s) or "")
    if not m or m.group(2).lower() not in MONTHS:
        return None
    try:
        return dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
    except ValueError:
        return None


def adverts(page):
    """[(record, None) | (None, what does not read)] for each advert of the page."""
    out = []
    for _cls, body in ARTICLE.findall(page or ""):
        t = TITLE.search(body)
        p, c = POSTED.search(body), CLOSING.search(body)
        posted, closes = day(p.group(1)) if p else None, day(c.group(1)) if c else None
        if not t or not text(t.group(3)) or not posted or (c and text(c.group(1)) and not closes):
            out.append((None, (t.group(1) if t else text(body) or "")[:120]))
            continue
        f = {k: (text(m.group(1)) if (m := rx.search(body)) else None) for k, rx in SPAN.items()}
        out.append(({"source": "cargadetrabalhos", "country": "PT", "ledger_id": f"cargadetrabalhos:{t.group(2)}",
                     "id": t.group(2), "url": t.group(1), "title": text(t.group(3)), "employer": f["job-company"],
                     "place": f["job-location"], "type": f["job-type"], "category": f["job-category"],
                     "posted": posted.isoformat(), "closes": closes.isoformat() if closes else None}, None))
    return out


def next_page(page, n):
    for href in re.findall(r'href="([^"#]+)"', page or ""):
        href = htmlmod.unescape(href)
        if href in (f"{BASE}/ofertas/page/{n}/", f"/ofertas/page/{n}/"):
            return f"{BASE}/ofertas/page/{n}/"
    return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or dt.date.today()
    url, n, read, stated, seen, unread, unreadable = BASE + LIST, 1, 0, None, set(), [], []
    expired = emitted = 0
    while url:
        code, page = get(url)
        got = adverts(page) if code == 200 else []
        if not got:
            unread.append(url)
            note(f"{url}: HTTP {code}, no advert — not read, named here")
            break
        read += 1
        m = STATED.search(text(page) or "")
        stated = stated or (int(m.group(3)) if m else None)
        for r, bad in got:
            if r is None:
                unreadable.append(bad)
            elif r["id"] not in seen:
                seen.add(r["id"])
                if r["closes"] and r["closes"] < today.isoformat():
                    expired += 1
                elif not (a.limit and emitted >= a.limit):
                    print(json.dumps({k: r[k] for k in KEEP}, ensure_ascii=False))
                    emitted += 1
        n += 1
        url = next_page(page, n)
    note(f"{read} page(s) read{'' if unread else ', to the end of the pager'}; {len(seen)} advert(s) of the {stated} the site states (its jobs "
         f"sitemap listed 124 on 2026-12-23: featured adverts sit outside the count). Counted apart, not emitted: "
         f"{expired} past their closing day. **{emitted} emitted.**")
    for bad in unreadable:
        note(f"an advert that does not read, named here: {bad}")
    if not seen and not unreadable:
        sys.exit(EXIT_BROKEN)
    if unread or unreadable or (stated is not None and len(seen) < stated):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Carga de Trabalhos — communication, design and audiovisual jobs in Portugal. "
                                            "Issue #2141. Off until boards.cargadetrabalhos.terms_acknowledged: true.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every page of /ofertas/; posts past their closing day counted apart")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
