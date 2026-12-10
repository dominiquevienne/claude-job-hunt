#!/usr/bin/env python3
"""JenPráce.cz (`www.jenprace.cz`, Czechia): a general board, read from its list of 100 cards a page; the
board's own adverts are opened for their closing date. One advert = one row.

  jenprace.py list [--max-pages N] [--full] [--no-open] [--max-age DAYS] [--limit N]

THE RULES (#2122): `robots.txt` names `Claude-User` and allows `/`; it refuses `/ucet/`, `/api/`, `/data/` and a
few others, none of which is asked. Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: `/nabidky` states a total («Vybírejte z 25 700 nabídek», 2026-12-10) and each page writes the address of
the next: the walk follows that link and composes none. An advert pinned on page 1 comes back further on: ids are
de-duplicated, and the run line says how many.

THE LIST HOLDS TWO KINDS OF ADVERT, one after the other (2026-12-10: pages 1 to 56, then 57 to 257).
- The board's own: a closing date on the advert's page (`validThrough`), and a place in `sitemap/offers.xml`.
- A second kind, about four fifths of the total, whose link the board marks `not-important`: ids that begin with
  «u», no place in the sitemap, and on the pages read no closing date. They look like vacancies of the labour
  office's register (`uradprace` reads that one at its source), but NO PAGE READ NAMES IT AS THEIR SOURCE. The row
  says `marked_not_important: true`, which is what the page writes, and nothing more.
**Never add this board's total to `uradprace`'s.**

THE DATE DECIDES. An advert of the first kind is opened: past `validThrough`, it is counted and never emitted. One
of the second kind is not opened: it is judged by its card's date («Zveřejněno: 10. července») and `--max-age`
(60 days, strict). The card writes no year: it is the latest such day that is not in the future. `posted` is the
day the board last renewed the advert, not its first day: twelve cards dated 3 December read 10 December within
the hour, on the card and in `datePosted`, while `validThrough` did not move.

THE DEFAULT IS A DECLARED SAMPLE of 2 pages, each own advert opened: about 200 requests. `--full` walks every
page, which opens some 5 500 adverts: more than three hours. `--no-open` reads the cards alone (the whole list in
257 requests, with `--full`): its rows carry `closes: null` and `closing_date_read: false`, and the run line says it.

WHAT IS NEVER EMITTED: the advert's text, the contact person, the number or the address it gives, the street.
`mentions_labour_office` says whether the card or the opened advert writes the labour office's name or its site: a
mention, not a source.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _iso3 import alpha2
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _site import declare
from _ua import UA
from _withheld import phone
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.jenprace.cz"
LIST = f"https://{HOST}/nabidky"
ADVERT = re.compile(r'class="container-link([^"]*)"\s+href="(https://www\.jenprace\.cz/nabidka/(\w+)/[^"?#]*)"')
NEXT = re.compile(r'href="(/nabidky\?page=(\d+))" class="rightArrow arrow"')
TOTAL = re.compile(r"Vybírejte z\s*<span[^>]*>\s*([\d\s  ]+?)\s*</span>\s*nabíd")
LABOUR_OFFICE = re.compile(r"(?i)\búřad\w*\s+práce\b|\buradprace\.cz|\bup\.gov\.cz|\bmpsv\.cz")
MONTHS = {m: i for i, m in enumerate(("ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září",
                                      "října", "listopadu", "prosince"), 1)}
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:(?:\+|00)420[\s-]?)?[2-7]\d{2}[\s-]?\d{3}[\s-]?\d{3}")
CET = datetime.timezone(datetime.timedelta(hours=1))       # the board's day, an hour behind in summer

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "region", "postal_code", "salary_as_shown",
        "employment_as_shown", "suitable_for", "posted", "posted_as_written", "closes", "closing_date_read", "marked_not_important",
        "mentions_labour_office")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jenprace] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "cs-CZ,cs;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    """What a reader sees: tags out, entities undone, spaces folded, an address or a number withheld."""
    s = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
    return PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s)) or None


def day(v):
    try:
        return datetime.date.fromisoformat(str(v or "")[:10])
    except ValueError:
        return None


def card_day(s, today):
    """«dnešní», «včerejší», «Zveřejněno: 3. prosince»: the latest such day that is not in the future."""
    if s == "dnešní":
        return today
    if s == "včerejší":
        return today - datetime.timedelta(days=1)
    m = re.fullmatch(r"Zveřejněno: (\d{1,2})\. (\w+)(?: (\d{4}))?", s or "")
    if not m or m.group(2) not in MONTHS:
        return None
    for y in [int(m.group(3))] if m.group(3) else [today.year, today.year - 1]:
        try:
            d = datetime.date(y, MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            continue
        if m.group(3) or d <= today:
            return d
    return None


def cards(page, today):
    """The cards of one list page, in its order; a card that does not read is None."""
    def cell(block, name):
        m = re.search(rf'data-cy="{name}"[^>]*>(.*?)</(?:span|div|li)>', block, re.S)
        return text(m.group(1)) if m else None
    out = []
    for block in re.findall(r'<article id="\w+" data-cy="offer-slug-.*?</article>', page, re.S):
        link = ADVERT.search(block)
        name = re.search(r'<span class="offer-link[^"]*">(.*?)</span>', block, re.S)
        if not link or not name or not text(name.group(1)):
            out.append(None)
            continue
        who = re.search(r'data-cy="offer-ownership-company">(.*?)<span class="separator', block, re.S)
        when = cell(block, "offer-date-created")
        out.append({"source": "jenprace", "country": None, "ledger_id": f"jenprace:{link.group(3)}", "id": link.group(3), "url": link.group(2),
                    "title": text(name.group(1)), "employer": text(who.group(1)) if who else None, "place": cell(block, "offer-locality"),
                    "salary_as_shown": cell(block, "offer-label-reward"),
                    "employment_as_shown": cell(block, r"offer-label-employment-[\d_]+"),
                    "suitable_for": [text(t) for t in re.findall(r'title="Práce je vhodná pro ([^"]*)"', block)] or None,
                    "posted": card_day(when, today), "posted_as_written": when, "closes": None, "closing_date_read": False,
                    "marked_not_important": "not-important" in link.group(1).split(),
                    "mentions_labour_office": True if LABOUR_OFFICE.search(text(block)) else None})
    return out


def add_posting(rec, page):
    """What the advert's own page adds; False when it holds no posting with this address."""
    for p in postings(page):
        if p.get("url") != rec["url"]:
            continue
        a = one(one(p.get("jobLocation")).get("address"))
        land = text(label(a.get("addressCountry")))                     # «CZ», but «DEU» for Germany
        rec.update(country=alpha2(land) if land else None, region=text(label(a.get("addressRegion"))), postal_code=text(label(a.get("postalCode"))),
                   closes=day(p.get("validThrough")), posted=day(p.get("datePosted")) or rec["posted"], closing_date_read=True,
                   mentions_labour_office=bool(rec["mentions_labour_office"] or LABOUR_OFFICE.search(text(label(p.get("description"))) or "")))
        return True
    return False


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(CET).date()
    url, number, total, last = LIST, 1, None, False
    seen, n = set(), collections.Counter()
    unread, countries = [], collections.Counter()
    while True:
        code, page = get(url)
        found = cards(page, today) if code == 200 else []
        if not found:
            if number == 1:
                die(f"{url}: HTTP {code}, no card — a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here; the pages after it were not asked")
            break
        n["pages"] += 1
        if total is None and TOTAL.search(page):
            total = int(re.sub(r"\D", "", TOTAL.search(page).group(1)))
        for rec in found:
            if rec is None:
                n["blocks"] += 1
                continue
            if rec["id"] in seen:
                n["again"] += 1
                continue
            seen.add(rec["id"])
            second = rec["marked_not_important"]
            n["second" if second else "own"] += 1
            if a.limit and n["emitted"] >= a.limit:
                n["cut"] += 1
                continue
            if not second and not a.no_open:
                code, advert = get(rec["url"])
                n["opened"] += 1
                if code in (404, 410):
                    n["gone"] += 1
                    continue
                if code != 200 or not add_posting(rec, advert):
                    unread.append(rec["url"])
                    note(f"{rec['url']}: HTTP {code}, no posting of its own — not read, named here")
                    continue
            if rec["closes"]:
                if rec["closes"] < today:
                    n["expired"] += 1
                    continue
            elif not rec["posted"]:
                n["undated"] += 1
                continue
            elif (today - rec["posted"]).days > a.max_age:
                n["old"] += 1
                continue
            n["mention"] += rec["mentions_labour_office"] is True
            n["emitted_second"] += second
            n["not_read"] += not second and not rec["closing_date_read"]
            if rec["closing_date_read"]:
                countries[rec["country"] or "none written"] += 1
            for k in ("posted", "closes"):
                rec[k] = rec[k].isoformat() if rec[k] else None
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False))
            n["emitted"] += 1
        nxt = NEXT.search(page)
        if not nxt or int(nxt.group(2)) != number + 1:
            last = 'class="page last"' not in page          # every page but the last one links to the last one
            if not last:
                unread.append(f"{url} (the page after it)")
                note(f"{url}: no address for page {number + 1}, though the pager names a last page — the pages after it are not read")
            break
        if (not a.full and number >= a.max_pages) or (a.limit and n["emitted"] >= a.limit):
            break
        url, number = urllib.parse.urljoin(LIST, nxt.group(1)), number + 1
    note(f"the site states {total} advert(s); {n['pages']} page(s) read, " + ("to the last" if last else "**not the whole list: it goes on (--full walks it all)**") +
         f": {len(seen)} distinct advert(s) ({n['own']} of the board's own, {n['second']} marked «not-important»), {n['again']} shown twice, "
         f"{n['blocks']} card(s) that do not read; {n['opened']} opened. **{n['emitted']} emitted** ({n['emitted_second']} marked «not-important»; "
         f"{n['not_read']} own advert(s) whose closing date was not read; {n['mention']} mention the labour office, none is taken for its source; "
         f"by country, where opened: {dict(countries.most_common())}) · set aside: {n['expired']} past their closing date, {n['old']} without one and older "
         f"than {a.max_age} days, {n['undated']} without any date, {n['gone']} gone (404/410), {n['cut']} beyond --limit, {len(unread)} unread. "
         f"Never add this total to the labour office's.")
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)
    if unread or n["blocks"]:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="JenPráce.cz: the list, 100 cards a page, the board's own adverts opened for their closing date.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest pages of the list, 2 s apart (a sample of 2 pages, about 200 requests; --full for all)")
    s_.add_argument("--max-pages", type=int, default=2, help="read at most this many list pages (default 2)")
    s_.add_argument("--full", action="store_true", help="walk the list to its last page (some 5 500 adverts to open: over three hours)")
    s_.add_argument("--no-open", action="store_true", help="read the cards alone: closing dates are then not read, and the rows say so")
    s_.add_argument("--max-age", type=int, default=60, help="days an advert without a closing date stays (default 60)")
    s_.add_argument("--limit", type=int, help="stop after this many rows")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
