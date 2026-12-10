#!/usr/bin/env python3
"""NSZ, Nacionalna služba za zapošljavanje (`nsz.gov.rs`, Serbia): the public employment service's
own job list, walked by the pager its pages write, each row with its closing date.

  nsz_rs.py list [--limit N] [--max-age DAYS]

THE RULES (#2187), read 2026-12-10: `robots.txt` is `User-agent: *` with an empty `Disallow:`, no
comment and no Crawl-delay; 2 s between requests is ours. The terms («Услови и права коришћења»,
`/nsz/uslovi-i-prava-koriscenja/4098`) say nothing of automated access and allow the information
meant for job seekers to be taken with the source named. Every URL is guarded with
`agents=("claude-user",)`.

THE ROUTE

`/employee/jobs/search` states «Послови ( 397 )» and holds 20 rows; its pager links `?page=2` to
the last page. The walk follows it to the highest page the pages name, and each page must name
itself as the current one. The search form carries a hidden token; it is not sent and not needed.

**Volunteering** («Волонтирање») is one of the form's employment types, and the row does not show
it. The same list asked with the form's own filter, `?labor_type_id[]=6`, names those adverts: they
are set aside and counted. If that answer cannot be read, or states as many adverts as the whole
list (a filter that did nothing), nothing is set aside, the run line says so and exits 6.

THE RECORD comes from the row: id, title, employer, place, closing date. The text is **as served**:
mostly Cyrillic, some of it Latin, never transliterated. Two things to know:

- the employer's line ends with a town that is neither part of its name nor the place of work (an
  advert for Ужице shows an employer «… KRAGUJEVAC  Ужице», one for Стара Пазова shows Сремска
  Митровица); it is cut off and not emitted;
- the place of work is served in the row inside an HTML comment. It is the same text as the
  advert's «Место рада», and an advert may name several.

`country` is `RS` when every place is a Serbian municipality of the form's own list. «Иностранство»
(abroad), no place, and the Kosovo municipalities the list also holds leave it None, counted; the
place itself is emitted.

No advert page is opened: it carries the posting day, the type of work and free text with the
employer's telephone and e-mail, and the application needs an account. A title can hold a telephone
(«… Панчево 06…», met 2026-12-10): it is struck out and declared.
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
from _open import Open, add_max_age, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "nsz.gov.rs"
LIST = f"https://{HOST}/employee/jobs/search"
VOLUNTEERING = LIST + "?labor_type_id%5B%5D=6"
PAGE_SIZE = 20

STATED = re.compile(r"Послови\s*<span>\(\s*([\d.]+)\s*\)</span>")
CURRENT = re.compile(r'aria-current="page"><span class="page-link">(\d+)</span>')
NAMED = re.compile(r'class="page-link" href="[^"]*/employee/jobs/search\?[^"]*\bpage=(\d+)"')
ROW = '<div class="single-job '
IDENT = re.compile(r"/employee/jobs/preview/(\d+)'")
TITLE = re.compile(r'<h3 class="job-title">(.*?)</h3>', re.S)
EMPLOYER = re.compile(r'<p class="job-description m-0">(.*?)</p>', re.S)
COMMENT = re.compile(r"<!--(.*?)-->", re.S)
CLOSES = re.compile(r"Оглас истиче:\s*(\d{1,2})\.(\d{1,2})\.(\d{4})")
PLACES = re.compile(r'<select name="place"[^>]*>(.*?)</select>', re.S)
OPTION = re.compile(r'<option value="\d+"[^>]*>([^<]*)')

# In the form's list of places, what is not a municipality from which `RS` follows: three entries
# that name no place, and the municipalities of Kosovo (the form gives them the ids 175 to 203).
NOT_A_PLACE = {"Иностранство", "Није наведено", "Сви градови"}
KOSOVO = {"Витина", "Вучитрн", "Глоговац", "Гњилане", "Гора", "Дечани", "Ђаковица", "Звечан", "Зубин Поток",
          "Исток", "Качаник", "Клина", "Косово Поље", "Косовска Каменица", "Косовска Митровица", "Лепосавић",
          "Липљан", "Ново Брдо", "Обилић", "Ораховац", "Пећ", "Подујево", "Призрен", "Приштина", "Србица",
          "Сува Река", "Урошевац", "Штимље", "Штрпце"}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# a Serbian number: +381 or the trunk 0, an area or mobile code, 8 to 10 digits in any spacing
PHONE_RE = phone(r"(?:(?:\+|00)381[\s/.\-]?\(?0?\)?|0)[1-9](?:[\s/.\-]{0,2}\d){6,9}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "closes",
        "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nsz_rs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s, where):
    """The text without an e-mail address or a telephone, and the names of what was struck."""
    took = []
    for rx, kind, mark in ((MAIL_RE, "e-mail", "[e-mail withheld]"), (PHONE_RE, "telephone", "[telephone withheld]")):
        s, n = rx.subn(mark, s or "")
        if n:
            took.append(f"{where}:{kind}")
    return s or None, took


def stated(page):
    m = STATED.search(page or "")
    return int(m.group(1).replace(".", "")) if m else None


def municipalities(page):
    """The form's own places from which `RS` follows; empty when the form cannot be read."""
    m = PLACES.search(page or "")
    return {text(o) for o in OPTION.findall(m.group(1))} - NOT_A_PLACE - KOSOVO - {""} if m else set()


def country(places, serbian):
    return "RS" if places and all(p in serbian for p in places) else None


def rows(page):
    """(rows read, rows the page holds without an id or a title)."""
    out, broken = [], 0
    for block in (page or "").split(ROW)[1:]:
        i, t = IDENT.search(block), TITLE.search(block)
        if not i or not t or not text(t.group(1)):
            broken += 1
            continue
        line = EMPLOYER.search(block)
        line = line.group(1) if line else ""
        c = COMMENT.search(line)
        places = [p for p in (text(x).lstrip("- ") for x in c.group(1).split(";")) if p] if c else []
        # two spaces stand between the employer's name and the town that follows it
        name = re.split(r" {2,}", htmlmod.unescape(COMMENT.sub("", line)).strip())
        d = CLOSES.search(block)
        out.append({"id": i.group(1), "title": text(t.group(1)), "places": places,
                    "employer": text(" ".join(name[:-1] if len(name) > 1 else name)) or None,
                    "closes": f"{d.group(3)}-{int(d.group(2)):02d}-{int(d.group(1)):02d}" if d else None})
    return out, broken


def walk(get, base, stop=lambda: False):
    """Yields (page number, HTTP code, page, rows, broken); a page that is not itself yields no row."""
    n, last = 1, 1
    while n <= last:
        url = base if n == 1 else base + ("&" if "?" in base else "?") + f"page={n}"
        code, page = get(url)
        got, broken = rows(page) if code == 200 else ([], 0)
        cur = CURRENT.search(page or "")
        if n > 1 and (not cur or int(cur.group(1)) != n):
            got = []
        last = max([last] + [int(x) for x in NAMED.findall(page or "")])
        yield n, url, code, page, got, broken
        if stop() or code in (401, 403, 429):
            return
        n += 1


def volunteering(get, total):
    """(ids the form's own filter names, None) or (empty set, why it could not be read)."""
    ids = set()
    for n, url, code, page, got, _ in walk(get, VOLUNTEERING):
        said = stated(page)
        if code != 200 or said is None:
            return set(), f"page {n} of the volunteering filter: HTTP {code}, not read"
        if said >= total:
            return set(), f"the volunteering filter states {said} of {total}: it did not filter"
        ids |= {r["id"] for r in got}
    return (ids, None) if len(ids) == said else (set(), f"the volunteering filter states {said} and shows {len(ids)}")


def cmd_list(a, get=None, today=None):
    get = get or fetch
    o = Open(today or today_utc(), max_age=a.max_age)
    total, serbian, vol, why = None, set(), set(), None
    seen, unread, filled = set(), [], {"employer": 0, "place": 0, "closes": 0}
    n = dict.fromkeys(("emitted", "volunteer", "repeats", "broken", "nocountry", "struck"), 0)
    pages = 0
    full = lambda: bool(a.limit) and n["emitted"] >= a.limit
    for num, url, code, page, got, broken in walk(get, LIST, full):
        if num == 1:
            total = stated(page)
            if code != 200 or total is None or (total and not got):
                die(f"{url}: HTTP {code}, states {total}, {len(got)} row(s) — not read; a misreading, not an empty board.", EXIT_PARTIAL)
            serbian = municipalities(page)
            vol, why = volunteering(get, total) if total else (set(), None)
            if why:
                note(why)
        n["broken"] += broken
        if not got and total:
            unread.append(num)
            note(f"{url}: HTTP {code}, no row of page {num} — not read, named here")
            continue
        pages += 1
        for r in got:
            if full():
                break
            if r["id"] in seen:
                n["repeats"] += 1
                continue
            seen.add(r["id"])
            for k in ("employer", "closes"):
                filled[k] += bool(r[k])
            filled["place"] += bool(r["places"])
            if r["id"] in vol:
                n["volunteer"] += 1
                continue
            if not o.keep(r["closes"]):
                continue
            title, took = scrub(r["title"], "title")
            employer, more = scrub(r["employer"], "employer")
            took = took + more
            rec = {"source": "nsz_rs", "country": country(r["places"], serbian), "ledger_id": f"nsz_rs:{r['id']}", "id": r["id"],
                   "url": f"https://{HOST}/employee/jobs/preview/{r['id']}", "title": title, "employer": employer,
                   "place": "; ".join(r["places"]) or None, "closes": r["closes"]}
            if took:
                rec["withheld_fields"] = took
                n["struck"] += 1
            if withheld_a_contact(took):
                rec["contacts_withheld"] = True
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            n["emitted"] += 1
            n["nocountry"] += rec["country"] is None
    gap = total - len(seen)
    empty = [k for k, v in filled.items() if seen and not v]
    note(f"**{n['emitted']} emitted** from {len(seen)} distinct advert(s) read over {pages} page(s); the site states {total}"
         + (f", {gap} more than read" if gap > 0 else f", {-gap} fewer than read" if gap < 0 else "") + ". "
         + o.said() + f" {n['volunteer']} volunteering, by the form's own employment type"
         + (" (NOT READ: " + why + ")" if why else "") + f"; {n['repeats']} repeat(s); {n['broken']} row(s) without id or title. "
         f"{n['nocountry']} emitted without an established country, {n['struck']} with a contact struck from its title or employer. "
         f"{len(unread)} page(s) unread." + (f" Stopped by --limit {a.limit}, the rest was not asked." if full() else "")
         + (f" NO ROW HAS: {', '.join(empty)} — the markup changed." if empty else ""))
    if unread or why or n["broken"] or empty or (gap > 0 and not full()):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="NSZ (Serbia): the public employment service's list, page by page, with closing dates.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the list to its last page")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
