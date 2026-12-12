#!/usr/bin/env python3
"""hh.md (`hh.md`) — a Moldovan job board in Russian and Romanian (HeadHuner SRL, Chișinău), read on its own catalogue of every vacancy, page after page, against the counts that page states.

  hhmd.py list [--limit N] [--max-pages N]

NOT THE HEADHUNTER NETWORK: the owner excluded the HeadHunter network on 14.09 by
its hosts (`hh.md`, the network's card, lists `hh.ru`, `hh.kz`, `rabota.by`…). This
host is not among them, its markup names no `hh.ru` host and its contact page is
«HeadHuner SRL»; **the owner decided on 2026-12-08 (Q8: «non») that the exclusion
does not reach it without proof of membership.**

THE LIST: `/работа` — «Все вакансии Молдовы», server-rendered, 20 cards a page,
pager `/работа?p=N` (569 pages on 2026-12-08). Each card gives the title and its
address `/работа/<slug>-<id>`, the employer (`resultName`), the city, the pay when
shown (`resultSalary`), the field (`resultCatLink`) and the date label
(«Сегодня», «Вчера» or a date). The walk follows `p` until a page brings no new
card or the last page the pager names is passed.

THE WITNESS: the page states its counts in its own script,
`$('#foundReg span').text('<n>')` and `$('#foundVip span').text('<n>')` — 11 372
and 7 on 2026-12-08 11:31 UTC, 11 379 in all, **the same number as the `<loc>`
entries of the declared `sitemap-vacancies.xml`** at 11:30. The run compares the
catalogue's count (`Reg`) with the cards read: **11 372 of 11 372 on 2026-12-08
11:32–11:51 UTC, every one of them in the sitemap**. The 7 VIP ads are shown in
a side strip, not in the paged catalogue, and are said apart, never walked. The header's «всего
47 502 вакансии» is NOT that count: it grew by 79 in a day while the catalogue
holds 11 379 — a running total of vacancies ever posted, never compared here.

THE RECORD: id, address, title, employer, city, pay as printed, field, the date
label as printed (`posted` in ISO only when the label is a date — «Сегодня» and
«Вчера» are never turned into dates). **No advert page is opened** (it carries
the contact), and the sitemap of résumés is never read. Rules (287 B): `/` open,
`/cp/`, `/user_panel/`, `/post/`, `/REST/`, `/funct/`, `/ajax.php`… refused —
none is requested. Requests go through `_gated` (#1607). Two seconds between
requests.

Measured for #1499, 2026-12-08 11:30–11:32 UTC.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "hh.md"
BASE = "https://hh.md"
LIST = BASE + "/работа"
MAX_PAGES = 800
CARD = re.compile(r'<a class="click_me" target="_blank" href="(/(?:VIP-)?работа/[^"#]*-(\d+))#view">(.*?)</a>', re.S)
FOUND = re.compile(r"\$\('#found(Reg|Vip) span'\)\.text\('(\d+)'\)")
LAST = re.compile(r'href="/работа\?p=(\d+)#p"')
DATE = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})$")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the cards of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hhmd] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def cards(body):
    """One record per card; each card is read only up to the next card's title link."""
    out = []
    found = list(CARD.finditer(body or ""))
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(body)
        block = body[m.end():end]
        path, vid, title = m.groups()
        emp = re.search(r'class="resultName">(.*?)</a>\s*·\s*<span>(.*?)</span>', block, re.S)
        pay = re.search(r'class="resultSalary">(.*?)</span>', block, re.S)
        cat = re.search(r'class="resultCatLink"[^>]*>(.*?)</a>', block, re.S)
        lab = re.search(r'class="r_right resultDate[^"]*">(.*?)</span>', block, re.S)
        label = text(lab.group(1)) if lab else None
        d = DATE.match(label or "")
        out.append({
            "source": "hhmd", "country": "MD", "ledger_id": f"hhmd:{vid}", "id": vid,
            "url": BASE + path,
            "title": text(title),
            "employer": text(emp.group(1)) if emp else None,
            "place": text(emp.group(2)) if emp else None,
            "pay": text(pay.group(1)) if pay else None,
            "field": text(cat.group(1)) if cat else None,
            "date_label": label,
            "posted": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else None,
            "vip": path.startswith("/VIP-"),
        })
    return out


def cmd_list(a):
    rows, seen, stated, last, page, repeats = [], set(), None, None, 0, 0
    while page < a.max_pages:
        page += 1
        url = LIST if page == 1 else f"{LIST}?p={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if rows else EXIT_BROKEN)
        found = cards(body)
        if page == 1:
            if not found:
                die(f"{url}: HTTP 200 and no vacancy card — the page changed shape.", EXIT_PARTIAL)
            stated = {k: int(v) for k, v in FOUND.findall(body)} or None
            last = max((int(n) for n in LAST.findall(body)), default=1)
        new = 0
        for r in found:
            if r["id"] in seen:
                repeats += 1
                continue
            seen.add(r["id"])
            rows.append(r)
            new += 1
        if not new or page >= last:
            break
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the catalogue /работа, {page} page(s) of {last} named: **{len(rows)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + (f"; the walk stopped at --max-pages {a.max_pages}" if page >= a.max_pages and page < last else "") + ".")
    if not stated:
        note("the page stated no count — nothing to compare.")   # #2366: a page 1 without a card already stops as a failure
        return
    reg, vip = stated.get("Reg"), stated.get("Vip")
    plain = sum(1 for r in rows if not r["vip"])
    note(f"the page states {reg} vacancies in its catalogue; {plain} read — "
         + ("equal." if reg == plain else f"{abs((reg or 0) - plain)} " + ("short." if (reg or 0) > plain else "more.")))
    if vip:
        note(f"it states {vip} VIP vacancy(ies) besides, shown in a side strip and NOT in the paged catalogue — "
             "not walked here.")


def main():
    p = argparse.ArgumentParser(description="hh.md (Moldova) — its catalogue of every vacancy, page by page, against the counts it states; no advert page, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the catalogue shows")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
