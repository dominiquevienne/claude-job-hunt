#!/usr/bin/env python3
"""BelRabota (`www.belrabota.by`, Belarus) — the first page of each category of its catalogue. **A partial sweep by design: the rules refuse the pager.**

  belrabota.py list [--limit N]

THE CATALOGUE (#2680): `/vacancy/` lists the categories, each with its count in
`<span class="grey">(N)</span>`: 23 non-empty, **545 in all** on 2026-12-21. A category page
(`/vacancy/<category>/`) shows its newest 30 adverts. Each is a `div.list_item_wrapp` card with
the title and address `/vacancy/<category>[/<sub>]/<id>/`, the place (`span.vacancy-obl`), the
pay as printed, the employer (`p.vacancy-company_name`), and «Обновлено 21 декабря, 10:59», the
day it was last updated, given without a year.

WHY THE FIRST PAGE ONLY: `robots.txt` gives `*` `Disallow: /*?PAGEN_*=*`, the category pager
(`?PAGEN_1=2`, …), in writing. No query is ever sent, and the guard refuses every address but
`/vacancy/` and a category page. A category holding more than 30 adverts is read in part. Every
run prints how many it read beside the counts the catalogue states.

THE RULES: no `Crawl-delay`; the single adverts the rules refuse are `/vacancy/<id>/` addresses,
which this adapter never opens.
THE TERMS: «Пользовательское соглашение», `/polzovatelskoe-soglashenie`, read 2026-12-21. § 4.25
keeps for the owner the right to forbid automatic access; it has not used it. § 8.2 limits use
of the content to one's own. Class `personal-use` (owner, Q85, 2026-12-21): on by default.

THE RECORD: id, address, title, place, pay (as printed), employer, `updated` (ISO date; the year is
the latest that does not put the day in the future). **No advert page is opened**: the card's
`p.preview_text` (the description's opening) is never emitted.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.belrabota.by"
BASE = f"https://{HOST}"
CATALOGUE = f"{BASE}/vacancy/"
PER_PAGE = 30

SLUG = r"[a-z0-9-]*[a-z][a-z0-9-]*"   # a letter in it: `/vacancy/<digits>/` is a single advert, never a category
CATEGORY = re.compile(rf'<li class="name">\s*<a href="/vacancy/({SLUG})/">(.*?)</a>', re.S)
COUNT = re.compile(r'<span class="grey">\s*\((\d+)\)\s*</span>')
CATEGORY_URL = re.compile(rf"https://www\.belrabota\.by/vacancy/{SLUG}/")
CARD_START = '<div class="list_item_wrapp'
CARD_END = re.compile(r'<p class="resresh">.*?</p>', re.S)
TITLE = re.compile(r'<div class="desc_name">\s*<a href="(/vacancy/(?:[a-z0-9-]+/)+(\d+)/)">(.*?)</a>', re.S)
PLACE = re.compile(r'<span class="vacancy-obl">(.*?)</span>', re.S)
PAY = re.compile(r'<span>(<b>[^<]*</b>\s*бел\.руб\.)</span>')
EMPLOYER = re.compile(r'<p class="vacancy-company_name">(.*?)</p>', re.S)
UPDATED = re.compile(r'Обновлено\s+(\d{1,2})\s+([а-я]+)')
MONTHS = {m: i for i, m in enumerate(("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
                                       "сентября", "октября", "ноября", "декабря"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-22. **SCOPE: the FIRST PAGE of each category (30 at most) — the pager is refused
# by the rules.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "updated"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[belrabota] {msg}", file=sys.stderr)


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
    if not CATEGORY_URL.fullmatch(url) and url != CATALOGUE:
        die(f"{url}: not the catalogue nor a category's first page — this adapter asks for nothing else "
            "(the pager `?PAGEN_*` is refused by the rules)", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html",
                                                         "Accept-Language": "ru,be;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def categories(body):
    """[(slug, stated)] in the catalogue's order; a category without a count states 0."""
    out, seen = [], set()
    for m in CATEGORY.finditer(body or ""):
        if m.group(1) in seen:
            continue
        seen.add(m.group(1))
        c = COUNT.search(m.group(2))
        out.append((m.group(1), int(c.group(1)) if c else 0))
    return out


def updated(day, month, today):
    if month not in MONTHS:
        return None
    try:
        d = datetime.date(today.year, MONTHS[month], int(day))
        if d > today:
            d = datetime.date(today.year - 1, MONTHS[month], int(day))
    except ValueError:
        return None
    return d.isoformat()


def cards(body, today):
    out = []
    for chunk in (body or "").split(CARD_START)[1:]:
        end = CARD_END.search(chunk)
        if end:
            chunk = chunk[:end.end()]
        t = TITLE.search(chunk)
        if not t:
            continue
        p, w, e, u = PLACE.search(chunk), PAY.search(chunk), EMPLOYER.search(chunk), UPDATED.search(chunk)
        out.append({
            "source": "belrabota", "country": "BY", "ledger_id": f"belrabota:{t.group(2)}", "id": t.group(2),
            "url": BASE + t.group(1),
            "title": text(t.group(3)),
            "place": text(p.group(1)) if p else None,
            "pay": text(w.group(1)) if w else None,
            "employer": text(e.group(1)) if e else None,
            "updated": updated(u.group(1), u.group(2), today) if u else None,
        })
    return out


def cmd_list(a, get=fetch, today=None):
    today = today or datetime.date.today()
    code, body = get(CATALOGUE)
    if code != 200:
        die(f"{CATALOGUE}: HTTP {code}")
    cats = categories(body)
    if not cats:
        die(f"{CATALOGUE}: no category read — the page changed shape.")
    stated = sum(n for _, n in cats)
    rows, seen, short = [], set(), []
    for slug, n in cats:
        if not n:
            continue
        url = f"{BASE}/vacancy/{slug}/"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        found = cards(body, today)
        if not found:
            die(f"{url}: the catalogue states {n} and no card was read — the page changed shape.")
        if len(found) < min(n, PER_PAGE):
            short.append(f"{slug} {len(found)}/{n}")
        for r in found:
            if r["id"] not in seen:
                seen.add(r["id"])
                rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    over = [f"{s} ({n})" for s, n in cats if n > PER_PAGE]
    note(f"{len(rows)} distinct advert(s) read on the FIRST PAGE of {sum(1 for _, n in cats if n)} categories"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + f", against **{stated} stated** by the catalogue. **A partial sweep by design:** the rules refuse "
           "the pager (`?PAGEN_*`), so a category holding more than 30 is read in part"
         + (f": {', '.join(over)}." if over else "; none does today."))
    if short:
        note(f"fewer cards than the first page should hold: {', '.join(short)}.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="BelRabota (Belarus): the first page of each category — a partial sweep by design (the rules refuse the pager).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest adverts of each category, from its first page")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
