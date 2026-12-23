#!/usr/bin/env python3
"""Timbirichi (`www.timbirichi.com`, Cuba): the classifieds' «Ofrezco Empleo» rubric — employers offering a job — read on
its own list. Issue #2749.

  timbirichi.py list [--limit N]

THE TERMS (`/pagina/condiciones-de-uso`, linked from `/`, read 2026-12-22): about accounts, what may be advertised and
moderation. Nothing names robots, scraping, automated means or copying: `no-clause`.

THE RULES (`robots.txt`, 200, 175 B, 2026-12-22): `*` refuses `/buscar/`, `/etiqueta/`, `/form/`, `/ajax/`,
`/confirm/`; one sitemap. No crawl delay; 2 s is ours. Claude-User.

THE LIST: `/empleos/ofrezco-empleo` and the pages its pager links (`/pagina/N`), 50 cards a page, newest first: 95
adverts over 2 pages on 2026-12-22, **the newest «hace 3 años»** (3 years ago). The rubric is a weak board, kept by the
standing rule (every board gets an adapter): each advert is emitted and counted by its age. The board states no total;
the witness is the pager, every linked page read. «Busco Empleo» (people looking for work) is never read: those are CVs.

THE AGE IS RELATIVE: the card says «hace N años / meses / semanas / días / horas». The record carries it as written and
as `age_days` (a year 365 days, a month 30). An advert older than 60 days is counted as likely stale.

THE RECORD: the advert's key (the slug's last token) and page, the title, the place, the stated price («$ 300») and the
age. **Withheld:** the poster's name (a private person: `advertiser:name`), always on the card; a telephone or an e-mail
in the title is replaced and named. The card's text snippet is not emitted.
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
from _ua import TOKEN, ua_for
import _withheld
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.timbirichi.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/empleos/ofrezco-empleo"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 40
CARD_RE = re.compile(r'(?s)<a class="anuncio-list" href="(https://www\.timbirichi\.com/empleos/ofrezco-empleo/'
                     r'([a-z0-9-]+)-([A-Za-z0-9]{6,12}))">(.*?)</a>\s*(?=<a class="anuncio-list"|</div>)')
PAGE_RE = re.compile(r'href="https://www\.timbirichi\.com/empleos/ofrezco-empleo/pagina/(\d+)"')
AGE_RE = re.compile(r"hace\s+(\d+|un|una)\s+(minutos?|horas?|d[ií]as?|semanas?|mes(?:es)?|años?)", re.I)
UNIT_DAYS = {"min": 0, "hor": 0, "dí": 1, "di": 1, "sem": 7, "mes": 30, "añ": 365}
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[timbirichi] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def page_url(n):
    return LIST if n == 1 else f"{LIST}/pagina/{n}"


def request(url):
    parts = urllib.parse.urlsplit(url)
    if (parts.scheme != "https" or parts.netloc != HOST or parts.query or parts.fragment
            or not re.fullmatch(r"/empleos/ofrezco-empleo(?:/pagina/(?:[2-9]|[1-9]\d+))?", parts.path)):
        die(f"{url}: only the «Ofrezco Empleo» list and its pages are read — never sent", EXIT_REFUSED)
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def age_days(age):
    m = AGE_RE.search(age or "")
    if not m:
        return None
    n = 1 if m.group(1).lower() in ("un", "una") else int(m.group(1))
    unit = m.group(2).lower()
    return n * next(d for k, d in UNIT_DAYS.items() if unit.startswith(k))


def scrub(s):
    """Contacts out of a title, and the names of what left."""
    took = []
    a = MAIL_RE.sub("[e-mail withheld]", s)
    if a != s:
        took.append("e-mail")
    b = PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", a)
    if b != a:
        took.append("telephone")
    return b, took


def record(url, slug, key, block):
    """The card's record, or None when it has no title."""
    title = text((re.search(r'<h5 class="anuncio-titulo">(.*?)</h5>', block, re.S) or [None, ""])[1])
    if not title:
        return None
    title, took = scrub(title)
    items = [text(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", block, re.S)]
    age = next((i for i in items if AGE_RE.search(i)), None)
    place = next((text(re.sub(r"(?s).*icon-location-pin[^>]*></i>", "", x)) for x in
                  re.findall(r"<li[^>]*>(.*?)</li>", block, re.S) if "icon-location-pin" in x), None)
    price = text((re.search(r"<precio>(.*?)</precio>", block, re.S) or [None, ""])[1]) or None
    took = sorted(set(took) | ({"advertiser:name"} if "icon-user" in block else set()))
    r = {"source": "timbirichi", "country": "CU", "ledger_id": f"timbirichi:{key}", "id": key, "url": url,
         "title": title, "place": place or None, "price": price, "age": age, "age_days": age_days(age),
         "withheld_fields": took}
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    linked, read, failed = {1}, set(), []
    seen, emitted, stale, undated, bad = set(), 0, 0, 0, 0
    while linked - read and len(read) < MAX_PAGES:
        n = min(linked - read)
        read.add(n)
        url = page_url(n)
        code, page = request(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}", EXIT_PARTIAL)
            failed.append(f"page {n} ({code})")
            continue
        linked |= {int(x) for x in PAGE_RE.findall(page)}
        cards = CARD_RE.findall(page)
        if not cards:
            if n == 1:
                die(f"{url}: HTTP 200, no advert card — the page changed shape, or the rubric is empty; "
                    "INDETERMINATE, not a zero.", EXIT_PARTIAL)
            failed.append(f"page {n} (no card)")
            continue
        for url_, slug, key, block in cards:
            r = record(url_, slug, key, block)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if r["age_days"] is None:
                undated += 1
            elif r["age_days"] > STALE_DAYS:
                stale += 1                       # emitted all the same, and said: the rule for weak boards
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    left = sorted(linked - read)
    note(f"{len(seen)} distinct adverts over {len(read)} page(s) (the pager's highest: {max(linked)}): {emitted} "
         f"emitted, {stale} older than {STALE_DAYS} days (likely stale), {undated} with no age, {bad} card(s) that do "
         "not read; the board states no total")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if left:
        note(f"stopped at {MAX_PAGES} pages; linked and not read: {left[:5]}")
    if failed or left or bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Timbirichi — the «Ofrezco Empleo» list and its pages. Issue #2749.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every advert offering a job, its age said")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
