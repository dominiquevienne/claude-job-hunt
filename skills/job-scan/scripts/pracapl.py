#!/usr/bin/env python3
"""Praca.pl (`www.praca.pl`, Poland): the list `/oferty-pracy.html` and the numbered pages its
pager names, `/oferty-pracy_N.html`, each card read as served.

  pracapl.py list [--max-age 60] [--pages N] [--limit N]

THE RULES (#2045): Claude-User falls under `*`, which allows the list, its pages and the adverts,
and writes no `Crawl-delay` (2026-12-10). `/apply/`, `/api/`, `/localization/`, `/employer/` and the
other account paths are disallowed and never asked. Every URL is guarded with
`agents=("claude-user",)`. 2 s between requests.

THE ROUTE

A page holds about 50 cards `<li class="listing-v2__item" data-ad-id="…">`, newest first, and its
pager names the last page. The walk follows the last page as the LATEST page read names it, so it
follows a list that grows or shrinks under it. Past the end the site answers 200 with «Nie
znaleźliśmy ofert pracy»: that is the end. A page with neither card nor that sentence is unread. An
advert comes back on a later page when newer ones push it down: one id is emitted once.

ONE CARD, SEVERAL REGIONS

A card for one place links one advert page. A card for several («3 regiony») links one page PER
region: the record keeps every region in `place` and every page in `region_urls`, and `url` is the
first. The home page states a total («Zobacz wszystkie 13 258 ofert»), which is compared with
cards AND with region pages, because the site counts the second.

A featured card («Oferta tygodnia», page 1) can show ONE region of an advert whose ordinary card,
pages later, lists them all (2 of 40 repeats on 2026-12-10: 1 region against 16, and 1 against 30).
So records are held until the walk ends, and the fuller card of an id wins.

**One walk is not quite the whole list.** The site serves neighbouring pages from slightly
different moments: two walks minutes apart on 2026-12-10 kept 8 552 and 8 495 distinct cards out of
about 8 590 places, and 93 of the first were not on any page of the second. Each repeat stands where
another advert could have been, so the run line prints the repeats as the most that can be missing.

THE RECORD — FROM THE CARD. `country` comes from the card's own label («Polska, podlaskie,
Białystok», «Niemcy, Emden»). A card for several regions names no country, so `country` is None
and counted, unless the region itself is a country's name. **`updated` is the day the card shows**
(«15 godzin temu», «3 dni temu»), derived from the run's clock in Polish time: the site renews
adverts, so it can be later than the first posting. The card gives no deadline. The employer
«Klient portalu Praca.pl» is the site's mask for an undisclosed one: None, counted.
**The card's teaser is never emitted** (#75). No advert page is opened.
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.praca.pl"
BASE = f"https://{HOST}"
MAX_AGE = 60
STOP_AFTER = 3      # unread pages in a row: the host is not answering, so the walk stops and says so
MASKED = "Klient portalu Praca.pl"
NO_OFFER = "Nie znaleźliśmy ofert pracy"

ITEM = re.compile(r'<li\s+class="listing-v2__item(?=[\s"])')
AD_ID = re.compile(r'data-ad-id="(\d+)"')
LAST = re.compile(r'class="pagination__item pagination__item--last"\s+href="/oferty-pracy_(\d+)\.html"')
TITLE = re.compile(r'data-ad-title="([^"]*)"')
HREF = re.compile(r'<a class="listing-v2__title" href="([^"#]+)')
REGION = re.compile(r'<a class="listing-v2__region-link" href="([^"#]+)[^>]*>.*?<span class="listing-v2__region-text">(.*?)</span>', re.S)
EMPLOYER = re.compile(r'<(a|span) class="listing-v2__employer"[^>]*>(.*?)</\1>', re.S)
PLACE = re.compile(r'<span class="listing-v2__location" title="([^"]*)"')
TAG = re.compile(r'listing-v2__tag--(salary|mode)">.*?<span class="listing-v2__tag-text">(.*?)</span>', re.S)
SHOWN = re.compile(r'<span class="listing-v2__published">(.*?)</span>', re.S)
STATED = re.compile(r'data-more-text="Zobacz wszystkie ([\d\s\xa0]+) ofert')

# Set aside on an explicit TITLE only: the list carries no category of its own.
ASIDE = (("tender", re.compile(r"^\W*(?:przetarg|zapytanie ofertowe|zamówienie publiczne)\b", re.I)),
         ("grant", re.compile(r"^\W*(?:stypendi(?:um|a)|program stypendialny)\b", re.I)),
         ("looking for work", re.compile(r"^\W*(?:szukam|poszukuję|podejmę) (?:\w+ )?prac[yęa]\b", re.I)),
         ("adult content", re.compile(r"\b(?:erotyczn\w*|sex|seks|porno\w*|escort|sekskamer\w*)\b", re.I)))

# The country as the card's label opens with it, in Polish. A name not here is None and is printed.
COUNTRIES = {"Polska": "PL", "Niemcy": "DE", "Holandia": "NL", "Austria": "AT", "Belgia": "BE", "Francja": "FR",
             "Szwajcaria": "CH", "Norwegia": "NO", "Szwecja": "SE", "Dania": "DK", "Finlandia": "FI", "Islandia": "IS",
             "Czechy": "CZ", "Słowacja": "SK", "Litwa": "LT", "Łotwa": "LV", "Estonia": "EE", "Ukraina": "UA",
             "Wielka Brytania": "GB", "Irlandia": "IE", "Hiszpania": "ES", "Portugalia": "PT", "Włochy": "IT",
             "Grecja": "GR", "Cypr": "CY", "Malta": "MT", "Chorwacja": "HR", "Słowenia": "SI", "Węgry": "HU",
             "Rumunia": "RO", "Bułgaria": "BG", "Luksemburg": "LU", "Stany Zjednoczone": "US", "USA": "US", "Kanada": "CA",
             "Indie": "IN"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "region_urls", "title", "employer", "place", "mode",
        "salary_as_shown", "updated")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[pracapl] {msg}", file=sys.stderr)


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
    """`(code, body)`; a transport failure is code 0, so one lost page is named and the walk goes on."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "pl,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def polish_now(utc=None):
    """The wall clock in Poland: UTC+2 from the last Sunday of March to that of October (01:00 UTC), else UTC+1."""
    utc = utc or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)

    def turn(month):
        d = datetime.datetime(utc.year, month, 31, 1)
        return d - datetime.timedelta(days=(d.weekday() + 1) % 7)

    return utc + datetime.timedelta(hours=2 if turn(3) <= utc < turn(10) else 1)


def shown_day(label, now):
    """The day behind «przed chwilą», «N minut/godzin temu», «wczoraj», «N dni temu»; None for another form."""
    s = text(label).lower()
    if s in ("przed chwilą", "dzisiaj", "dziś"):
        return now.date()
    if s == "wczoraj":
        return now.date() - datetime.timedelta(days=1)
    m = re.fullmatch(r"(\d+)?\s*(minut\w*|godzin\w*|dzień|dni|tydzień|tygodni\w*|miesiąc|miesiące|miesięcy) temu", s)
    if not m:
        return None
    n, unit = int(m.group(1) or 1), m.group(2)
    if unit.startswith("minut"):
        return (now - datetime.timedelta(minutes=n)).date()
    if unit.startswith("godzin"):
        return (now - datetime.timedelta(hours=n)).date()
    days = 1 if unit in ("dzień", "dni") else 7 if unit.startswith("t") else 30
    return now.date() - datetime.timedelta(days=n * days)


def country_of(label):
    return COUNTRIES.get(label.split(",")[0].strip())


def cards(page, now):
    """`(records, misread)`: a card without an id, a title or an advert link is counted, never guessed."""
    out, misread = [], 0
    starts = [m.start() for m in ITEM.finditer(page)]
    for i, at in enumerate(starts):
        block = page[at:starts[i + 1] if i + 1 < len(starts) else len(page)]
        ad, title, href, regions = AD_ID.search(block), TITLE.search(block), HREF.search(block), REGION.findall(block)
        urls = [htmlmod.unescape(u) for u, _ in regions] or ([htmlmod.unescape(href.group(1))] if href else [])
        name = text(title.group(1)) if title else ""
        if not (ad and name and urls):
            misread += 1
            continue
        place, emp, shown = PLACE.search(block), EMPLOYER.search(block), SHOWN.search(block)
        labels = [text(t) for _, t in regions] or ([text(place.group(1))] if place else [])
        found = {country_of(x) for x in labels}
        employer = text(emp.group(2)) if emp else ""
        tags = {}
        for kind, t in TAG.findall(block):
            tags.setdefault(kind, text(t))
        day = shown_day(shown.group(1), now) if shown else None
        out.append({"source": "pracapl", "country": found.pop() if len(found) == 1 else None,
                    "ledger_id": f"pracapl:{ad.group(1)}", "id": ad.group(1), "url": urls[0],
                    "region_urls": urls if regions else None, "title": name,
                    "employer": None if employer in ("", MASKED) else employer, "place": "; ".join(labels) or None,
                    "mode": tags.get("mode"), "salary_as_shown": tags.get("salary"),
                    "updated": day.isoformat() if day else None,
                    "_masked": employer == MASKED, "_regions": bool(regions), "_pages": len(urls),
                    "_unknown": None if regions or not labels or country_of(labels[0]) else labels[0].split(",")[0]})
    return out, misread


def last_page(page):
    """The last page the pager names («z 172», written on every page, the last included); None when it names none."""
    m = LAST.search(page)
    return int(m.group(1)) if m else None


def aside(title):
    return next((why for why, rx in ASIDE if rx.search(title)), None)


def cmd_list(a, get=None, now=None):
    get = get or fetch
    now = now or polish_now()
    cut = (now.date() - datetime.timedelta(days=a.max_age)).isoformat()
    kept, unread, unknown, why, stop = {}, [], set(), {}, None
    c = dict.fromkeys(("read", "repeat", "fuller", "old", "undated", "nocountry", "regions", "masked", "misread", "held", "emitted"), 0)

    def verdict(rec):
        """The reason a record is set aside, or None: an explicit title first, then the day its card shows."""
        return aside(rec["title"]) or ("old" if rec["updated"] and rec["updated"] < cut else None)

    n, last, row = 1, 1, 0
    while n <= last:
        if a.pages and n > a.pages:
            stop = f"stopped by --pages {a.pages}: {last - a.pages} page(s) of {last} not asked"
            break
        url = f"{BASE}/oferty-pracy.html" if n == 1 else f"{BASE}/oferty-pracy_{n}.html"
        code, page = get(url)
        got, misread = cards(page, now) if code == 200 else ([], 0)
        c["misread"] += misread
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no card read ({misread} misread) — refused or the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
            if code == 200 and not misread and NO_OFFER in page:
                note(f"{url}: «{NO_OFFER}» — the list got shorter during the walk and ends here")
                break
            unread.append(f"page {n}")
            row += 1
            note(f"{url}: HTTP {code}, no card read — not read, named here")
            if row >= STOP_AFTER and n < last:
                stop = f"stopped after {row} unread pages in a row: {last - n} page(s) of {last} not asked"
                break
            n += 1
            continue
        row = 0
        c["read"] += 1
        named = last_page(page)
        if named is None:
            unread.append(f"the pager of page {n}")
            note(f"{url}: {len(got)} card(s) but no pager — the last page stays {last}")
        else:
            last = named
        for rec in got:
            old = kept.get(rec["id"])
            if old is None:
                kept[rec["id"]] = rec
                continue
            c["repeat"] += 1
            if rec["_pages"] > old["_pages"]:
                c["fuller"] += 1
                kept[rec["id"]] = rec
        if a.limit and n < last and sum(not verdict(r) for r in kept.values()) >= a.limit:
            stop = f"stopped by --limit {a.limit}: {last - n} page(s) of {last} not asked"
            break
        n += 1
    for rec in kept.values():
        out = verdict(rec)
        if out == "old":
            c["old"] += 1
        elif out:
            why[out] = why.get(out, 0) + 1
        elif a.limit and c["emitted"] >= a.limit:
            c["held"] += 1
        else:
            c["undated"] += not rec["updated"]
            c["masked"] += rec["_masked"]
            if not rec["country"]:
                c["regions" if rec["_regions"] else "nocountry"] += 1
            if rec["_unknown"]:
                unknown.add(rec["_unknown"])
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            c["emitted"] += 1
    linked = sum(rec["_pages"] for rec in kept.values())
    code, home = get(BASE + "/")
    s = STATED.search(home) if code == 200 else None
    stated = int(re.sub(r"\D", "", s.group(1))) if s else None
    kinds = ", ".join(f"{why.get(k, 0)} {k}" for k, _ in ASIDE)
    note(f"**emitted {c['emitted']} over {c['read']} pages**, {len(kept)} distinct card(s) linking {linked} advert page(s); "
         f"{c['repeat']} repeat(s) of an id, {c['fuller']} of them with more regions and kept instead "
         f"(the pages move while they are read: up to {c['repeat']} advert(s) can have slipped between two of them); set aside: {c['old']} shown before {cut} (--max-age {a.max_age}), {kinds}; "
         + (f"{c['held']} read but held back by --limit; " if c["held"] else "")
         + f"{c['undated']} undated, {c['regions']} for several regions without a country, {c['nocountry']} other(s) without a country"
         + (f" ({', '.join(sorted(unknown))})" if unknown else "")
         + f", {c['masked']} with the employer masked by the site; {c['misread']} card(s) misread; "
         + (f"unread: {', '.join(map(str, unread))}; " if unread else "0 unread pages; ")
         + (f"{stop}; " if stop else "")
         + (f"the home page states {stated} offers, where each region of a card is one: {stated - linked:+d} against "
            f"the {linked} advert pages linked, {stated - c['emitted']:+d} against the cards emitted"
            + (" (the walk was stopped)." if stop else "." if stated == linked else " (what is left against the pages linked is not explained).")
            if stated is not None else f"no total is stated (home page: HTTP {code})."))
    if unread or c["misread"]:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Praca.pl (Poland): the list and the numbered pages its pager names.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /oferty-pracy_N.html to the last page")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"oldest day shown on the card, in days (default {MAX_AGE})")
    s_.add_argument("--pages", type=int, help="stop after this many pages")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
