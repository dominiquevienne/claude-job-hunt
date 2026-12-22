#!/usr/bin/env python3
"""AGEFP (`agefp.gw`, Guinea-Bissau): the Agência Guineense de Emprego e Formação Profissional, the country's public
employment and vocational-training agency. Its «Vagas de Emprego & Estágios» list, read over HTTP. Issue #2681.

  agefp.py list [--limit N]

THE RULES (`robots.txt`, 200, 436 B, 2026-12-21): two `*` groups, WordPress's and Yoast's; together they refuse
only WooCommerce files, `?add-to-cart=` and `/wp-admin/`. No crawl delay; 2 s is ours. The request goes out under
Claude-User.

THE TERMS: `/` links no terms, conditions or privacy page (read 2026-12-21). Its footer says «© 2025 AGEFP – Todos
os direitos reservados», which reserves the content and sets no rule on reading it: `none-found`.

THE ROUTE: `/vagas-de-emprego/` is a Directorist directory. It states «<N> Itens Encontrados» and renders the cards;
a pager, when there is one, is linked by the page as `/vagas-de-emprego/page/<n>/`, and the next page read is the
lowest-numbered page linked and not yet read, so no path is composed. The distinct listings are counted against N:
a shortfall is exit 6.

THE RECORD: each card (`<article class="directorist-listing-single …">`) gives the listing id (`data-listing_id`),
the title and its page, «Posição aberta», «Tipo de trabalho», a place, «Endereço», an external link when the card
carries one, and «Prazo final». A card whose deadline has passed is counted apart and not emitted; a card with no
deadline is emitted and counted. The card's author avatar and name are never read. No listing page is requested.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "agefp.gw"
BASE = f"https://{HOST}"
LIST = "/vagas-de-emprego/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
CARD_RE = re.compile(r'(?s)<article class="directorist-listing-single\b[^"]*">(.*?)</article>')
TITLE_RE = re.compile(r'(?s)<h2 class="directorist-listing-title"><a href="(https://agefp\.gw/[^"]+)"[^>]*>(.*?)</a>')
ID_RE = re.compile(r'data-listing_id="(\d+)"')
TOTAL_RE = re.compile(r'(?s)class="directorist-header-found-title"><span>(\d+)</span>\s*Itens Encontrados')
PAGE_RE = re.compile(r'href="https://agefp\.gw/vagas-de-emprego/page/(\d+)/"')
MONTHS = {m: i for i, m in enumerate(("january february march april may june july august september october november "
                                      "december").split(), 1)}
MONTHS.update({m: i for i, m in enumerate(("janeiro fevereiro março abril maio junho julho agosto setembro outubro "
                                           "novembro dezembro").split(), 1)})
MAX_PAGES = 50
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[agefp] {msg}", file=sys.stderr)


def today():
    return datetime.datetime.now(datetime.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if not parts.path.startswith(LIST) or parts.query:
        die(f"{url}: only the list and its pages are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def field(block, cls, label=None):
    """The text of the card's `directorist-listing-card-<cls>` element, its «<label> :» removed."""
    m = re.search(rf'(?s)<(div|li) class="directorist-listing-card-{cls}"[^>]*>(.*?)</\1>', block)
    if not m:
        return None
    v = text(m.group(2))
    if label:
        v = re.sub(rf"^{re.escape(label)}\s*:\s*", "", v)
    return v or None


def deadline(value):
    """«March 25, 2026», «25 de março de 2026» or «2026-03-25» → a date; anything else → None."""
    if not value:
        return None
    v = value.strip().lower()
    m = re.fullmatch(r"([a-zç]+) (\d{1,2}), (\d{4})", v)
    if m and m.group(1) in MONTHS:
        d, mo, y = int(m.group(2)), MONTHS[m.group(1)], int(m.group(3))
    else:
        m = re.fullmatch(r"(\d{1,2}) de ([a-zç]+) de (\d{4})", v)
        if m and m.group(2) in MONTHS:
            d, mo, y = int(m.group(1)), MONTHS[m.group(2)], int(m.group(3))
        else:
            m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", v)
            if not m:
                return None
            y, mo, d = (int(x) for x in m.groups())
    try:
        return datetime.date(y, mo, d)
    except ValueError:
        return None


def record(block):
    """One card → the record, or None when it cannot be named."""
    t, i = TITLE_RE.search(block), ID_RE.search(block)
    if not t or not i or not text(t.group(2)):
        return None
    raw = field(block, "date", "Prazo final")
    due = deadline(raw)
    link = re.search(r'(?s)<div class="directorist-listing-card-url"[^>]*>.*?<a [^>]*href="(https?://[^"]+)"', block)
    return {
        "source": "agefp", "country": "GW", "ledger_id": f"agefp:{i.group(1)}", "id": i.group(1),
        "title": text(t.group(2)), "employer": None,
        "position": field(block, "text", "Posição aberta"),
        "contract": field(block, "radio", "Tipo de trabalho"),
        "place": field(block, "select"),
        "address": field(block, "address", "Endereço"),
        "deadline": due.isoformat() if due else None, "deadline_raw": raw,
        "apply_url": link.group(1) if link else None,
        "url": t.group(1),
    }


def cmd_list(a):
    url, read, linked, seen = BASE + LIST, set(), set(), set()
    emitted, expired, undated, unparsed, bad, total, pages, current = 0, 0, 0, 0, 0, None, 0, 1
    day = today()
    while url and pages < MAX_PAGES:
        code, page = request(url)
        pages += 1
        read.add(current)
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        if total is None:
            m = TOTAL_RE.search(page)
            if not m:
                die(f"{url}: no «N Itens Encontrados» — the page has changed", EXIT_PARTIAL)
            total = int(m.group(1))
        for block in CARD_RE.findall(page):
            r = record(block)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if r["deadline"] is None:
                if r["deadline_raw"]:
                    unparsed += 1
                else:
                    undated += 1
            elif datetime.date.fromisoformat(r["deadline"]) < day:
                expired += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        linked |= {int(n) for n in PAGE_RE.findall(page)}
        left = sorted(linked - read)
        url, current = (f"{BASE}{LIST}page/{left[0]}/", left[0]) if left else (None, None)
    note(f"{emitted} emitted, {expired} past their «Prazo final» ({day.isoformat()}), {undated} without one, "
         f"{unparsed} whose deadline does not read, {bad} cards that do not read; {len(seen)} distinct over "
         f"{pages} page(s); the list states {total}")
    note("the list and the pages it links; no listing page is read, and the card's author is never read.")
    if bad or unparsed or url or len(seen) != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="AGEFP (Guinea-Bissau) — the «Vagas de Emprego» list. Issue #2681.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list (1 request a page)")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
