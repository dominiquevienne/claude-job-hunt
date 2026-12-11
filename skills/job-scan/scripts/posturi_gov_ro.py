#!/usr/bin/env python3
"""Posturi.gov.ro (`posturi.gov.ro`, Romania): the government's portal of public vacancies, through the
list `/toate-posturile/`, its own filters and pager, then each advert for its dates.

  posturi_gov_ro.py list [--county cluj] [--search WORD] [--days N] [--max-adverts N]
  posturi_gov_ro.py counties

THE RULES (#2245): `*` applies to Claude-User and refuses `/wp-admin/` only. Every URL is guarded with
`agents=("claude-user",)`. Not read: the employers' area, the sign-in, the attached files, the archive host.

THE DATE THE SITE CALLS «TERMEN» IS NOT THE DEADLINE

The advert shows «Termen», repeated as `validThrough`. It is the END OF THE CONTEST, weeks after the last day
to apply: the first advert read on 2026-12-10 says «Termen 2027-01-21» and takes files until 24.12.2026. The
site keeps such an advert «Publicat» (live) all that time. So the day to apply by is read in the text, where
it is written «depunerea dosarelor …»:

  apply_by      the one date the text gives for handing in the file; empty when there is none, or several
  apply_by_max  when the text can be read in several ways, the latest of them; when it gives no such line, the
                day the files are sorted, or the written test: nobody applies after it
  contest_ends  the site's «Termen»

An advert is closed, counted and never emitted when any of the three is past. With none of them readable,
it is closed 60 days after its posting date. An emitted row with an empty `apply_by` must be checked by the
reader before anything else: the count of them is on the run line. A day to apply by that falls less than
SOONEST days after the posting is not believed, and is left empty.

THE ROUTE

The list is newest first, 12 a page, and states its total («1485 anunțuri»). The filters are the site's own:
`pg_city` (a county), `pg_search`, `pg_date_from`. An unknown county answers «0 anunțuri» with no error, so
the county is checked here first. The order moves while the list is read: adverts are de-duplicated by
address, and the run line sets the number seen against the total. A card with the «ANULAT» ribbon is a
cancelled contest. Adverts are opened one at a time, 2 s apart, at most `--max-adverts` a run.

THE RECORD never holds the description, the contact person, a telephone or an e-mail, all of which the text
prints. `description_chars` is its length.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "posturi.gov.ro"
BASE = f"https://{HOST}"
LIST = "/toate-posturile/"
STALE_DAYS = 60      # an advert with no readable date is closed after that
PASSES = 3           # readings of the list, at most, when adverts are missing: each is a few pages
WINDOW = 500         # characters read after «depunerea dosarelor»: a postal address often stands before the date
SOONEST = 3          # days: no contest closes sooner after its posting, so an earlier date is a misreading

# The values of the site's own `pg_city` menu, read 2026-12-10.
COUNTIES = ("alba", "arad", "arges", "bacau", "bihor", "bistrita-nasaud", "botosani", "braila", "brasov",
            "bucuresti", "buzau", "calarasi", "caras-severin", "cluj", "constanta", "covasna", "dambovita",
            "dolj", "galati", "giurgiu", "gorj", "harghita", "hunedoara", "ialomita", "iasi", "ilfov",
            "maramures", "mehedinti", "mures", "neamt", "olt", "prahova", "salaj", "satu-mare", "sibiu",
            "suceava", "teleorman", "timis", "tulcea", "valcea", "vaslui", "vrancea")

CARD = re.compile(r'<a class="pg-card ([^"]*)" href="([^"]+)"(.*?)</a>', re.S)
TOTAL = re.compile(r'class="pg-arc-sub">\s*([\d.]+)\s+anun')
NEXT = re.compile(r'<a class="next page-numbers" href="([^"]+)"')
JSONLD = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.S)
STATUS = re.compile(r'class="pg-status ([^"]*)"')

MONTHS = {m: i for i, m in enumerate(("ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie",
                                      "august", "septembrie", "octombrie", "noiembrie", "decembrie"), 1)}
DATE = r"(?:\d{1,2}\s*[./-]\s*\d{1,2}\s*[./-]\s*\d{4}|\d{1,2}\s+(?:" + "|".join(MONTHS) + r")\s+\d{4})"
# «depunerea dosarelor», «depunere a dosarelor», «depune dosarele», never «depunerea contestatiilor … dosarelor».
# Two other wordings, as frequent: «transmitere a documentelor în vederea înscrierii», «termen-limită înscriere».
FILE_IN = re.compile(r"depun\w*(?:(?!contesta|depun|;).){0,60}?dosar\w*"
                     r"|transmiter\w*(?:(?!contesta|;).){0,40}?(?:document|dosar)\w*(?:(?!contesta|;).){0,30}?inscrier\w*"
                     r"|limita\s+(?:de\s+|pentru\s+)?inscrier\w*")
# «dosarele … în termen de 10 zile lucrătoare de la data afișării, respectiv în perioada A – B»
PERIOD = re.compile(rf"(?:dosar|inscrier)(?:(?!contesta|selecti|prob).){{0,260}}?respectiv in perioada\s+({DATE})\s*[-–—]\s*({DATE})")
# With no such line: files are sorted, and tests sat, only once no file is taken any more.
SORTING = re.compile(rf"selecti\w*\s+(?:a\s+)?(?:dosar\w*)[^;a-z]{{0,6}}({DATE})(?:\s*[-–—]\s*({DATE}))?")
TEST = re.compile(rf"proba scrisa(?:(?!contesta|rezultat|;).){{0,40}}?({DATE})")
# What follows in the calendar: the next step, or the end of the line's own item.
NEXT_STEP = re.compile(r";|contesta|selecti|proba\b|probei|interviu|rezultat|depun")
DATE_AFTER = re.compile(rf"({DATE})(?:[^\d;]{{0,25}}({DATE}))?")
DATE_BEFORE = re.compile(rf"({DATE})(?:\s*,?\s*(?:ora|orele)?\s*\d{{1,2}}[:.,]\d{{2}})?\s*[-:,–—]*\s*"
                         r"(?:(?:data|termen\w*)[ -]limita\s+(?:de\s+|pentru\s+)?)?$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "city", "county", "contract",
        "function_type", "posted", "apply_by", "apply_by_max", "contest_ends", "description_chars")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[posturi_gov_ro] {msg}", file=sys.stderr)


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
    """(code, body). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ro,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", htmlmod.unescape(s or "")))).strip()


def plain(s):
    """Lower case, no diacritics: the portal mixes «ţ» and «ț», and many adverts write neither."""
    s = unicodedata.normalize("NFKD", text(s)).lower()
    return "".join(c for c in s if not unicodedata.combining(c))


def day(s):
    """A date as the adverts write it, or None."""
    n = re.findall(r"\d+|[a-z]+", s or "")
    try:
        return datetime.date(int(n[2]), MONTHS.get(n[1]) or int(n[1]), int(n[0]))
    except (IndexError, ValueError):
        return None


def iso(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def deadline(description):
    """(the one day to hand the file in by, the latest day any reading gives). Either can be None."""
    t, sure, every = plain(description), set(), set()
    for m in FILE_IN.finditer(t):
        after = t[m.end():m.end() + WINDOW]
        cut = NEXT_STEP.search(after)
        after = after[:cut.start()] if cut else after
        a = DATE_AFTER.search(after)
        b = DATE_BEFORE.search(t[max(0, m.start() - 45):m.start()])
        a = (day(a.group(2)) or day(a.group(1))) if a else None
        b = day(b.group(1)) if b else None
        rest = [d for d in map(day, re.findall(DATE, after)) if d]
        if a and rest and max(rest) > a:
            sure |= {a, max(rest)}          # a later date before the next step: a range written another way
        every |= {d for d in (a, b, *rest) if d}
        if a and b:
            # «24.11 – depunere dosar – 08.12 – proba scrisa» and «X 12.12 – depunerea dosarelor: 24.12» have
            # the same shape: which date belongs to the file cannot be told.
            sure |= {a, b}
        elif a or b:
            sure.add(a or b)
    for m in PERIOD.finditer(t):
        d = day(m.group(2))
        if d:
            sure.add(d)
            every.add(d)
    if not every:
        for rx in (SORTING, TEST):
            every = {d for m in rx.finditer(t) for d in map(day, m.groups()) if d}
            if every:
                break
    one = next(iter(sure)) if len(sure) == 1 else None
    return one, (max(every) if every else None)


def card(m):
    css, href, body = m.groups()
    title, emp = re.search(r'class="pg-card-h"[^>]*>(.*?)</div>', body, re.S), re.search(
        r'class="pg-card-inst">(.*?)</div>', body, re.S)
    place = re.search(r'class="pg-card-s pg-card-city">.*?<span>(.*?)</span>', body, re.S)
    tags = [x for x in (text(t) for t in re.findall(r'class="pg-tag [^"]*">(.*?)</span>', body, re.S))
            if x and x != "Nespecificat"]
    where = text(place.group(1)).rsplit(",", 1) if place else []
    contract = next((t for t in tags if t in ("Permanent", "Temporar")), None)
    return {"url": htmlmod.unescape(href), "cancelled": "cancelled" in css, "title": text(title.group(1)) if title else "",
            "employer": (text(emp.group(1)) if emp else "") or None,
            "city": where[0].strip() if len(where) == 2 else None, "county": where[-1].strip() if where else None,
            "contract": contract, "function_type": next((t for t in tags if t != contract), None)}


def posting(page):
    for block in JSONLD.findall(page):
        try:
            d = json.loads(block, strict=False)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


def cmd_counties(a):
    for c in COUNTIES:
        print(json.dumps({"county": c}))


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or datetime.date.today()
    if a.county and a.county not in COUNTIES:
        die(f"--county {a.county!r} is not one of the site's own values: the site would answer «0 anunțuri» "
            f"without an error. The values: posturi_gov_ro.py counties")
    q = {k: v for k, v in (("pg_search", a.search), ("pg_city", a.county), ("pg_date_from", (
        today - datetime.timedelta(days=a.days)).isoformat() if a.days else None)) if v}
    total, found, repeats, bad_page, passes, n = None, {}, 0, None, 0, 0
    emitted = opened = cancelled = late = stale = over = unread = unreadable = undated = several = doubted = 0
    # The whole list first, without a pause for the adverts: its order moves, and a slow walk misses some.
    # When some are still missing, it is read again.
    while passes < PASSES and not bad_page and (total is None or len(found) < total):
        passes, n = passes + 1, 0
        while True:
            n += 1
            url = BASE + LIST + "?" + urllib.parse.urlencode({**q, "pg_page": n})
            code, page = get(url)
            t, got = TOTAL.search(page), [card(m) for m in CARD.finditer(page)]
            if code == 200 and t:
                total = int(t.group(1).replace(".", ""))
                if total == 0 and not got:
                    break
            if code != 200 or not got:
                if n == 1 and passes == 1:
                    die(f"{url}: HTTP {code}, no advert card — "
                        f"{'the markup changed; a misreading, not an empty board' if code == 200 else 'the list was not read'}.",
                        EXIT_PARTIAL)
                bad_page = n
                note(f"{url}: HTTP {code}, no advert card — not read; this page and those after it are unread.")
                break
            for c in got:
                repeats += c["url"] in found and passes == 1
                found.setdefault(c["url"], c)
            if not NEXT.search(page):
                break
        if total is None:
            break
    for c in found.values():
        if c["cancelled"]:
            cancelled += 1
            continue
        if opened >= a.max_adverts:
            break
        opened += 1
        acode, apage = get(c["url"])
        status = STATUS.search(apage)
        if acode == 200 and status and "is-off" in status.group(1):
            cancelled += 1              # cancelled since the list was written
            continue
        d = posting(apage) if acode == 200 else None
        if d is None:
            unread += 1
            note(f"{c['url']}: HTTP {acode}, no JobPosting — its dates are unknown, so it is NOT emitted.")
            continue
        ident = d.get("identifier")
        ident = str((ident or {}).get("value") or "") if isinstance(ident, dict) else ""
        title = text(d.get("title")) or c["title"]
        if not ident or not title:
            unreadable += 1
            note(f"{c['url']}: no number or no title in its JobPosting — not emitted.")
            continue
        posted, ends = iso(d.get("datePosted")), iso(d.get("validThrough"))
        by, latest = deadline(d.get("description"))
        if latest and posted and (latest - posted).days < SOONEST:
            by = latest = None          # rather an open advert to check than one hidden by a misreading
            doubted += 1
        if ends and ends < today:
            over += 1
            continue
        if latest and latest < today:
            late += 1
            continue
        if not latest and not ends and (not posted or (today - posted).days > STALE_DAYS):
            stale += 1
            continue
        undated += not latest
        several += bool(latest and not by)
        rec = {**c, "source": "posturi_gov_ro", "country": "RO", "ledger_id": f"posturi_gov_ro:{ident}",
               "id": ident, "title": title, "posted": posted.isoformat() if posted else None,
               "apply_by": by.isoformat() if by else None,
               "apply_by_max": latest.isoformat() if latest and not by else None,
               "contest_ends": ends.isoformat() if ends else None,
               "description_chars": len(text(d.get("description")))}
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False), flush=True)
        emitted += 1
    left = None if total is None else max(0, total - len(found))
    unopened = sum(not c["cancelled"] for c in found.values()) - opened
    note(f"**{emitted} emitted** of {total if total is not None else 'an unstated number'} the site states for this "
         f"selection{f' (posted in the last {a.days} days)' if a.days else ''}; {len(found)} met over {n} list page(s) read {passes} time(s), {opened} opened. "
         f"Set aside: {late} whose last day to hand in the file is past although the site still shows them as live, "
         f"{over} whose contest is over, {stale} undated and older than {STALE_DAYS} days, {cancelled} cancelled, {repeats} repeat(s). "
         f"Of those emitted, {undated} give no readable day to apply by and {several} give only the latest it can be: check them first. "
         f"{f'{doubted} date(s) to apply by fell within {SOONEST} days of the posting and were not believed. ' if doubted else ''}"
         f"{unread} advert(s) unread, {unreadable} unreadable, "
         f"{f'every list page from {bad_page} on unread' if bad_page else 'no list page unread'}. "
         f"{f'Stopped by --max-adverts {a.max_adverts}: {unopened} not opened. ' if unopened else ''}"
         f"{f'{left} stated but not met: the order moves while the list is read. ' if left else ''}")
    if bad_page or unread or unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Posturi.gov.ro (Romania): public vacancies, with the real day to apply by.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the list with the site's filters and open each advert")
    s_.add_argument("--county", help="one county, as `counties` prints it")
    s_.add_argument("--search", help="a word, as typed in the site's search box")
    s_.add_argument("--days", type=int, default=30, help="posted in the last N days (default 30; 0 = no limit)")
    s_.add_argument("--max-adverts", dest="max_adverts", type=int, default=150, help="open at most N adverts (default 150)")
    s_.set_defaults(fn=cmd_list)
    sub.add_parser("counties", help="the counties the site knows").set_defaults(fn=cmd_counties)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
