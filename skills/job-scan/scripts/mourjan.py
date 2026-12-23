#!/usr/bin/env python3
"""Mourjan (`www.mourjan.com`), Yemen section: the job offers of a multi-country classifieds site, read from its own list.
Issue #2505.

  mourjan.py list [--pages N] [--limit N]

OFF BY DEFAULT: the terms (`/terms/`, in Arabic) forbid «any robot, spider, scraper or other automated means» to access
the site and collect content «for any purpose» without written permission (`REFUSED`, #2273). Nothing is sent, not even
for `robots.txt`, until the user writes `boards.mourjan.terms_acknowledged: true` (owner, Q48, 2026-12-11).

THE RULES (`robots.txt`, 2026-12-23): `*` refuses `/api/`, `/search/`, `/detail/`, `/post/`, `/ajax*` and every path
whose second segment starts with a digit, then opens `/*/*/2/` … `/*/*/100/` again. `/ye/jobs/vacancies/` and its
pages are open, certain. No `Crawl-delay`: 3 s of our own.

THE LIST: `/ye/jobs/vacancies/` («فرص عمل», job offers) states its count beside its own name, «فرص عمل (6)» on
2026-12-23, and serves its adverts as `<article class="al">`. A second page is read only from a link the page writes
(`/ye/jobs/vacancies/N/`). The neighbouring «يطلب عمل» (`/seeking-work/`) holds people's own CVs: never addressed.

AN ADVERT: `<h3><a href="/ye/<place>/<category>/vacancies/<id>/">` the title, a snippet, `<time datetime=…>`. **The
snippet is not emitted**: posters write their phone numbers in it. The poster's account number (`data-uid`) is not
emitted either. An advert of the «شراكة» category (business partnership, investment) is counted apart, not emitted.

THE RECORD: `mourjan:<id>`, the advert's address, title, the place and category as the address writes them, posted.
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

HOST = "www.mourjan.com"
BASE = f"https://{HOST}"
LIST = "/ye/jobs/vacancies/"
DEFAULT_PAGES = 5
ARTICLE = re.compile(r'<article class="al"[^>]*>(.*?)</article>', re.S)
LINK = re.compile(r'<h3>\s*<a\b[^>]*\bhref="(/ye/([a-z0-9-]+)/([a-z0-9-]+)/vacancies/(\d+)/)"[^>]*>(.*?)</a>', re.S)
TIME = re.compile(r'<time datetime="(\d{4}-\d{2}-\d{2})T[0-9:]+Z?"')
PARTNERSHIP = re.compile(r'href="/ye/(?:[a-z0-9-]+/)?partnership/vacancies/')
STATED = re.compile(r"<b>فرص عمل<small>&nbsp;\((\d+)\)</small>")
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "place", "category", "posted")
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

REFUSED = {"board": "mourjan", "host": "www.mourjan.com", "by": "terms", "clause": "the prohibited uses",
           "says": "استخدام أي روبوت أو عنكبوت إلكتروني (Spider) أو مكشطة (Scraper) أو وسائل آلية أخرى للوصول إلى "
                   "\"مرجان\" وجمع المحتوى لأي غرض دون إذن كتابي صريح منا.",
           "means": "using any robot, spider, scraper or other automated means to access Mourjan and collect content, "
                    "for any purpose, without its express written permission",
           "at": "https://www.mourjan.com/terms/", "read": "2026-12-19"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mourjan] {msg}", file=sys.stderr)


def addressed(url):
    """Only the Yemen job-offers list and its numbered pages, over https: no CV, no advert, no search."""
    u = urllib.parse.urlsplit(url)
    return (u.scheme == "https" and u.netloc == HOST and not u.query and not u.fragment
            and bool(re.fullmatch(r"/ye/jobs/vacancies/(?:\d{1,3}/)?", u.path)))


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
        die(f"{url}: not the job-offers list or its pages — refused before sending", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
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


def adverts(page):
    """[(kind, value)] per article: ("ad", record) · ("partnership", widget id) · ("unreadable", widget id)."""
    out = []
    for body in ARTICLE.findall(page or ""):
        wid = (re.search(r'class="widget" id="(\d+)"', body) or [None, None])[1]
        if PARTNERSHIP.search(body):
            out.append(("partnership", wid))
            continue
        m, t = LINK.search(body), TIME.search(body)
        if not m or not text(m.group(5)) or not t:
            out.append(("unreadable", wid))
            continue
        path, place, category, ident, title = m.groups()
        out.append(("ad", {"source": "mourjan", "country": "YE", "ledger_id": f"mourjan:{ident}", "id": ident,
                           "url": BASE + path, "title": text(title), "place": place, "category": category,
                           "posted": t.group(1)}))
    return out


def next_page(page, n):
    for href in re.findall(r'href="?([^"\s>#]+)', page or ""):
        if htmlmod.unescape(href) in (f"{LIST}{n}/", f"{BASE}{LIST}{n}/"):
            return f"{BASE}{LIST}{n}/"
    return None


def cmd_list(a, get=None):
    get = get or fetch
    url, n, read, seen, unread, unreadable, partnership, emitted = BASE + LIST, 1, 0, set(), [], [], set(), 0
    stated, more = None, False
    while url:
        code, page = get(url)
        got = adverts(page) if code == 200 else []
        if not got:
            unread.append(url)
            note(f"{url}: HTTP {code}, no advert — not read, named here")
            break
        if stated is None:
            s = STATED.search(page)
            stated = int(s.group(1)) if s else None
        read += 1
        for kind, v in got:
            if kind == "partnership":
                partnership.add(v)
            elif kind == "unreadable":
                unreadable.append(v)
            elif v["id"] not in seen:
                seen.add(v["id"])
                if not (a.limit and emitted >= a.limit):
                    print(json.dumps({k: v[k] for k in KEEP}, ensure_ascii=False))
                    emitted += 1
        n += 1
        url = next_page(page, n)
        if url and a.pages and read >= a.pages:
            more, url = True, None
    total = len(seen) + len(partnership) + len(unreadable)
    bound = (f"its first {read} page(s), --pages {a.pages}; the list goes on" if more
             else f"{read} page(s), to the end of the list")
    note(f"{LIST}: {bound}. The list states {stated if stated is not None else 'no count'}; {total} advert(s) read: "
         f"**{emitted} emitted**, {len(partnership)} partnership offer(s) counted apart.")
    short = stated is not None and not more and total < stated
    if short:
        note(f"the list states {stated} and {total} were read: {stated - total} NOT READ, neither absent nor zero")
    for bad in unreadable:
        note(f"an advert that does not read, named here: widget {bad}")
    if not seen and not partnership and not unreadable:
        sys.exit(EXIT_BROKEN)
    if unread or unreadable or short:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Mourjan — job offers in Yemen. Issue #2505. "
                                            "Off until boards.mourjan.terms_acknowledged: true.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the job offers of the Yemen section, newest first")
    s.add_argument("--pages", type=int, default=DEFAULT_PAGES,
                   help=f"pages to read (default {DEFAULT_PAGES}); 0 = to the end of the list")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
