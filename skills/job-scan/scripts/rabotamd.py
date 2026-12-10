#!/usr/bin/env python3
"""Rabota.md (`www.rabota.md`, Moldova) — the country's largest board; `ejobs.md` and `www.jobs.md` redirect to it.

  rabotamd.py jobs [--limit N]

THE LIST STATES ITS TOTAL

`/ro/jobs-moldova` («Lucru în toată Moldova») writes «6486 joburi» and pages
by `/ro/jobs-moldova/page-N`, forty cards a page (2026-12-07). The site's
title advertises a larger figure («15 557 joburi»), which this list does not
claim to hold; the witness is the list's own count. `jobs` reads pages until
that count is reached and reports what it read against it.

THE DEPTH THE HOST SERVES

Pages 1–19 are served; `/page-20` answered a 118-byte HTTP 403 from the load
balancer (`awselb/2.0`) at 2 s AND at 6 s between requests (2026-12-07/08): a
depth limit, not a rate. `jobs` reads the newest 19 pages (about 760 adverts),
never requests page 20, declares that scope on every record and ends PARTIAL
(exit 6) against the stated count.

THE RULES

`*` refuses the account, applicant, résumé and `/ro/ajax/*` paths and writes
`Crawl-delay: 2`, which `Pace` reads. The list and the adverts are open.

EACH CARD

`data-vacancyId` (the ledger key), the advert's address
(`/ro/locuri-de-munca/<slug>/<id>`), the title, the employer by name
(`/ro/companies/<slug>`), the place, and the card's excerpt — free text that goes
through the e-mail and telephone scrub; any marker is declared. The card gives
only a relative age («Actualizat: 54 minute în urmă»), which is not carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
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
from _withheld import is_date, taken, withheld_a_contact
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.rabota.md"
LIST = f"https://{HOST}/ro/jobs-moldova"
PAGE_SIZE = 40
STATED = re.compile(r"(\d[\d\s ]*)\s*joburi\s*Filtre")
CARD_SPLIT = re.compile(r'<div class="vacancyCardItem[^"]*" data-vacancyId="(\d+)">')
# The template breaks its tags across lines (`<a\n    href=…\n    class=…`): `\s+` between attributes.
TITLE = re.compile(r'(?s)<a\s+href="(/ro/locuri-de-munca/[^"]+/(\d+))"\s+class="vacancyShowPopup[^"]*"[^>]*>.*?<span[^>]*>(.*?)</span>')
EMPLOYER = re.compile(r'(?s)<a\s+href="/ro/companies/[^"]+"[^>]*class="text-black[^"]*"[^>]*>(?:(?!</a>).)*?<span[^>]*>(.*?)</span>')   # an icon <svg> before the name
PLACE = re.compile(r'(?s)</a>\s*<div class="flex items-center gap-2">(?:(?!</div>).)*?<span[^>]*>(.*?)</span>')
EXCERPT = re.compile(r'(?s)<p class="break-words[^"]*">(.*?)</p>')

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 8               # Moldovan numbers: 0 + 8 digits, or +373 and 8

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1500: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every advert the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "rabota-md", "host": "www.rabota.md", "by": "terms", "clause": "the section on unauthorised automated collection, a)",
           "says": "Fără acordul prealabil scris al furnizorului de servicii, se interzice: a) colectarea masivă sau "
                   "sistematică automatizată a datelor de pe platforma Rabota.md prin intermediul boților, parserelor, "
                   "scripturilor, crawlerelor, sistemelor de inteligență artificială și al altor mijloace software sau "
                   "tehnice, cu încălcarea punctului 2.11 din prezentele Termeni și Condiții",
           "means": "without the provider's prior written agreement, the mass or systematic automated collection of data "
                   "from Rabota.md by bots, parsers, scripts, crawlers, artificial intelligence systems or other software "
                   "or technical means, in breach of point 2.11 of these terms, is forbidden",
           "note": "the clause names AI systems, and letter b) forbids feeding them with data collected this way",
           "held": "its terms also forbid feeding AI systems with the data, and the owner has not settled that clause",
           "at": "https://www.rabota.md/ro/rules", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[rabotamd] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host writes `Crawl-delay: 2`; `Pace` reads it.
_PACE = Pace(HOST, own=2.0)

# **The list is served to page 19 and refused from page 20**: the load balancer (`server:
# awselb/2.0`) answered a 118-byte HTTP 403 on `/page-20` at 2 s (2026-12-07 23:57:08Z) AND at
# 6 s (2026-12-08 00:10:58Z), after the same 19 pages — a depth limit, not a rate. Page 20 is
# not requested; the run reads the newest 19 pages and says so on every record.
DEPTH = 19


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "ro-MD,ro;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


# «Salariu de la 15 000 - 20 000 lei» is a figure with its currency, not a telephone (2026-12-07).
MONEY_AFTER = re.compile(r"\s*(?:(?:lei|mdl|eur|euro|usd|net|brut|лей|леев|нетто|брутто)\b|[$€])", re.I)
MONEY_BEFORE = re.compile(r"(?:salariu(?:l)?(?: de la| între| intre)?|зп(?: от)?|зарплата(?: от)?)\s*[:\-–]?\s*$", re.I)
# a span of years («Toyota Prius Plus 2015 - 2018 г.») or of hours («09.00 - 18.00»)
YEARS_OR_HOURS = re.compile(r"^\(?(?:(?:19|20)\d\d\s*[-–]\s*(?:19|20)\d\d|\d{1,2}[.:]\d\d\s*[-–]\s*\d{1,2}[.:]\d\d)\)?$")


def _phone(m):
    g = m.group(0)
    if (sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g) or MONEY_AFTER.match(m.string, m.end())
            or MONEY_BEFORE.search(m.string[max(0, m.start() - 24):m.start()]) or YEARS_OR_HOURS.match(g.strip())):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s or ""))


def page_url(n):
    return LIST if n == 1 else f"{LIST}/page-{n}"


def stated_of(page):
    s = STATED.search(text(page))
    return int(re.sub(r"\D", "", s.group(1))) if s else None


def cards_of(page):
    out = []
    bits = CARD_SPLIT.split(page)
    for i in range(1, len(bits) - 1, 2):
        vid, body = bits[i], bits[i + 1]
        t = TITLE.search(body)
        if not t or t.group(2) != vid or not text(t.group(3)):
            out.append((vid, None))
            continue
        emp, place, ex = EMPLOYER.search(body), PLACE.search(body), EXCERPT.search(body)
        rec = {
            "source": "rabotamd", "country": "MD",
            "ledger_id": f"rabotamd:{vid}", "id": vid,
            "url": urllib.parse.urljoin(LIST, t.group(1)),
            "title": text(t.group(3)),
            "employer": (text(emp.group(1)) or None) if emp else None,
            "location": (text(place.group(1)) or None) if place else None,
            "excerpt": (scrub(text(ex.group(1))) or None) if ex else None,
            "listing_scope": f"the newest {DEPTH} pages of the list; deeper pages are refused by the host (HTTP 403)",
        }
        held = taken(rec)
        if held:
            rec["withheld_fields"] = held
            if withheld_a_contact(held):
                rec["contacts_withheld"] = True
        out.append((vid, rec))
    return out


def cmd_jobs(a):
    seen, emitted, bad, repeated, n, stated, failed = set(), 0, [], 0, 1, None, None
    while True:
        url = page_url(n)
        code, page = fetch(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if stated is None:
            stated = stated_of(page)
            if stated is None:
                die(f"{url}: no «N joburi» — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
        got = cards_of(page)
        if not got:
            failed = f"page {n}: no card"
            break
        for vid, rec in got:
            if rec is None:
                bad.append(vid)
                continue
            if vid in seen:
                repeated += 1
                continue
            seen.add(vid)
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if n * PAGE_SIZE >= stated or (a.limit and emitted >= a.limit):
            break
        if n >= DEPTH:
            failed = f"the depth the host serves — page {DEPTH + 1} on is refused (HTTP 403, measured twice), not requested"
            break
        n += 1
    short = (stated or 0) - len(seen) if not a.limit else 0
    note(f"{n} page(s) read; the list states {stated}; {len(seen)} distinct, {emitted} emitted, "
         f"{repeated} repeated across pages, {len(bad)} unreadable" + (f" ({', '.join(bad[:5])})" if bad else "")
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the list states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Moldovan job adverts from Rabota.md, page by page against the count its list states.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list states")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
