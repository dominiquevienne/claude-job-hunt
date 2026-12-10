#!/usr/bin/env python3
"""CV.lt (`www.cv.lt`, Lithuania): a general board, 25 adverts a page. One advert is one row.

  cvlt.py list [--max-pages N] [--full] [--no-open] [--max-age DAYS] [--limit N]

THE RULES (#2281): `robots.txt` refuses `/login*` and the PDF of a CV, nothing else. Every URL is guarded with
`agents=("claude-user",)`; 2 s between requests.

THE ROUTE: `/jobs` states a total («Rastų skelbimų skaičius: 1265», 2026-12-10) and writes the addresses of the next
pages (`?start=25`…): the walk follows them and composes none. An advert that moved between two pages is
de-duplicated by its number, and the run line says how many.

THE CLOSING DATE («Galioja iki») IS ON THE ADVERT, NOT ON ITS CARD, so each advert is opened. Past it, the advert is
counted and never emitted. An advert without one is kept when its card is at most `--max-age` days old (60, strict).
The card gives an age, not a date: `posted` is worked out from hours and days («prieš 6 d.»), and stays null for weeks
and months («prieš 1 sav.»), which name no day. `posted_as_written` keeps the words. For `--max-age`, «1 sav.» counts
as its longest, 13 days.

THE DEFAULT IS A DECLARED SAMPLE of 4 pages, about 100 adverts. `--full` opens every advert: about 45 minutes.
`--no-open` reads the cards alone (51 requests with `--full`): its rows carry `closes: null` and
`closing_date_read: false`, and the run line says it.

THE COUNTRY is Lithuania unless the place is another country's name («Latvija»), or «Užsienyje» (abroad), which leaves
it null.

ONE EMPLOYER CAN HOLD MANY ADVERTS for the same trade in different shops: each is a row, none is merged.

WHAT IS NEVER EMITTED: the advert's text, which the page loads apart and which is not read, and any contact. CVs
and accounts are never asked.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import phone
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.cv.lt"
LIST = f"https://{HOST}/jobs"
BLOCK = re.compile(r'<article\b[^>]*data-component="jobad".*?</article>', re.S)
NEXT = re.compile(r'href="(\?start=(\d+))"')
TOTAL = re.compile(r"Rastų skelbimų skaičius: (\d+)")
AGE = re.compile(r"prieš (\d+) (min|val|d|sav|mėn)\.")
HOURS = {"min": 0, "val": 1, "d": 24}                          # what names a day
ABROAD = {"Latvija": "LV", "Estija": "EE", "Vokietija": "DE", "Lenkija": "PL", "Norvegija": "NO", "Švedija": "SE", "Danija": "DK", "Suomija": "FI",
          "Nyderlandai": "NL", "Olandija": "NL", "Airija": "IE", "Islandija": "IS", "Užsienyje": None, "Užsienis": None}      # the last two: «abroad»
LONGEST = {"sav": 7, "mėn": 30}                                 # days; «1 sav.» is 7 to 13 of them
DEFAULT_PAGES, MAX_AGE = 4, 60
VILNIUS = datetime.timezone(datetime.timedelta(hours=2))      # winter time: in summer the day turns one hour late
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:(?:\+|00)370[\s-]?\(?|\(?8[\s-]?)\d{1,3}\)?[\s-]?\d{2,3}(?:[\s-]?\d{2,3}){1,2}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "salary_as_shown", "salary_from", "salary_to",
        "salary_type", "remote_as_written", "hours_as_written", "posted", "posted_as_written", "closes", "closing_date_read")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cvlt] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not a page of {HOST}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "lt-LT,lt;q=0.9"})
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


def age_of(written, now):
    """(the day it was posted, or None when the words name none; its age in days at the most, or None)."""
    m = AGE.fullmatch(written or "")
    if not m:
        return None, None
    n, unit = int(m[1]), m[2]
    if unit in LONGEST:
        return None, (n + 1) * LONGEST[unit] - 1
    posted = (now - datetime.timedelta(hours=n * HOURS[unit])).date()
    return posted, (now.date() - posted).days


def cards(page, now):
    """The adverts of one list page, in its order, each with its age in days; one that does not read is None."""
    def cell(block, pattern):
        m = re.search(pattern, block, re.S)
        return text(m[1]) if m else None
    out = []
    for block in BLOCK.findall(page):
        number = re.search(r"&quot;job_id&quot;:(\d+)", block)
        link = re.search(r'<a href="(/[^"?#]+-(\d+))"[^>]*_Link"', block)
        title = cell(block, r'job-title">(.*?)</h2>')
        if not number or not link or link[2] != number[1] or not title:
            out.append(None)
            continue
        age = cell(block, r">\s*(prieš [^<]*)<")
        posted, days = age_of(age, now)
        pay = {k: cell(block, rf'data-salary-{k}="([^"]*)"') for k in ("from", "to", "type")}
        place = cell(block, r'job-location">(.*?)</span>')
        out.append({"source": "cvlt", "country": ABROAD.get(place, "LT"), "ledger_id": f"cvlt:{link[2]}", "id": link[2], "url": f"https://{HOST}{link[1]}", "title": title,
                    "employer": cell(block, r'job-company">(.*?)</div>'), "place": place,
                    "salary_as_shown": cell(block, r'text-ellipsis">([^<]*€[^<]*)</div>'),
                    **{f"salary_{k}": float(pay[k]) if re.fullmatch(r"\d+(\.\d+)?", pay[k] or "") and float(pay[k]) else None for k in ("from", "to")}, "salary_type": pay["type"],
                    "posted": posted.isoformat() if posted else None, "posted_as_written": age, "closes": None, "closing_date_read": False, "age": days})
    return out


def add_page(rec, page):
    """What the advert's own page adds; False when it is not the page of this advert."""
    facts = {text(k): text(v) for k, v in re.findall(r"<div[^>]*>\s*([^<>:]+):\s*</div>\s*<div class=\"font-semibold[^>]*>(.*?)</div>", page, re.S)}
    if rec["id"] not in page or "Miestas" not in facts:
        return False
    m = re.fullmatch(r"(\d{4})\.(\d\d)\.(\d\d)", facts.get("Galioja iki") or "")
    rec.update(closes="-".join(m.groups()) if m else None, closing_date_read=True, place=facts["Miestas"] or rec["place"],
               country=ABROAD.get(facts["Miestas"] or rec["place"], "LT"),
               remote_as_written=facts.get("Nuotolinis darbas"), hours_as_written=facts.get("Laikas"))
    return True


def cmd_list(a, get=None, now=None):
    get = get or fetch
    now = now or datetime.datetime.now(VILNIUS)
    url, start, pages, total, last = LIST, 0, 0, None, False
    n, seen, unread, employers = collections.Counter(), set(), [], collections.Counter()
    while not last and (a.full or pages < a.max_pages) and not (a.limit and n["emitted"] >= a.limit):
        code, page = get(url)
        found = cards(page, now) if code == 200 else []
        if not found:
            if not pages:
                die(f"{url}: HTTP {code}, no advert — a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            break
        pages += 1
        stated = TOTAL.search(page)
        total = int(stated[1]) if stated else total
        ahead = sorted((int(s), path) for path, s in NEXT.findall(page) if int(s) > start)
        for rec in found:
            if a.limit and n["emitted"] >= a.limit:
                break
            n["cards"] += 1
            if rec is None:
                unread.append(f"a card of {url}")
                continue
            if rec["id"] in seen:
                n["twice"] += 1
                continue
            seen.add(rec["id"])
            if not a.no_open:
                code, advert = get(rec["url"])
                if code != 200 or not add_page(rec, advert):
                    unread.append(f"{rec['url']} (HTTP {code})")
                    continue
            if rec["closes"] and rec["closes"] < now.date().isoformat():
                n["past"] += 1
            elif not rec["closes"] and (rec["age"] is None or rec["age"] > a.max_age):
                n["old"] += 1
            else:
                print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
                n["emitted"] += 1
                n["undated"] += not rec["closes"]
                employers[rec["employer"]] += 1
        last = not ahead
        if ahead:
            start, url = ahead[0][0], LIST + ahead[0][1]
    for u in unread:
        note(f"{u}: not read, named here")
    top = employers.most_common(1)
    note(f"the site states {total if total is not None else 'no total'}; {pages} list page(s) read, " + ("to the last" if last else "NOT the whole list")
         + f": {n['cards']} card(s). **{n['emitted']} emitted ({n['undated']} {'whose closing date was not read' if a.no_open else 'without a closing date'}) + {n['past']} past the closing date + {n['old']} {'not opened' if a.no_open else 'without one'} and older "
         f"than {a.max_age} days + {n['twice']} shown twice + {len(unread)} unread.**" + (" --no-open: no advert was opened." if a.no_open else "")
         + (f" The employer with the most: {top[0][1]}." if top else ""))
    if unread:
        sys.exit(EXIT_PARTIAL)
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("at least 1")
    return n


def main(argv=None):
    p = argparse.ArgumentParser(description="CV.lt (Lithuania): a general board, its list and each advert's closing date.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="4 list pages by default, each advert opened (about 100 requests); --full for all")
    s_.add_argument("--max-pages", type=positive, default=DEFAULT_PAGES, help="list pages of 25 (4 by default)")
    s_.add_argument("--full", action="store_true", help="every list page")
    s_.add_argument("--no-open", action="store_true", help="the cards alone, without the closing date")
    s_.add_argument("--max-age", type=positive, default=MAX_AGE, help="days, for an advert without a closing date (60 by default)")
    s_.add_argument("--limit", type=positive, help="stop after N adverts emitted")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
