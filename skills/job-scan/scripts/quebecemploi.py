#!/usr/bin/env python3
"""Québec emploi — the Québec government's free job-posting service (Canada, #1868), which
replaced Placement en ligne: the adverts its own list renders, each with the registration
deadline the list states.

  quebecemploi.py jobs [--max-pages N] [--limit N]     a declared sample: the first 20 list pages
  quebecemploi.py jobs --full [--limit N]              the whole board, about 50 min

THE LIST

`www.quebecemploi.gouv.qc.ca/` renders the adverts server-side, 10 to a page, and states its
total: «5816 postes actuellement offerts» on 2026-12-09, the same 5 816 as the sitemap's advert
URLs. The pager is the page's own, `/?page=2` … `/?page=582`. `?search=` and `?limit=50`
render no list server-side, so neither is used. `/api/` is refused by
the rules.

Each card carries the advert's number and title («557287 – Manoeuvre …»), the employer, the
city and «Date limite d'inscription : 25 décembre 2026», each behind its own icon. The
employer and the city are told apart by their icon, never by their order, since a card
without an employer would otherwise give its city as the employer. The deadline is
recognised by its own words.

WHAT IS OPEN

The board's own registration deadline, read on the list: an advert is emitted only if it is
today or later — **today in Québec** (Eastern time, with Canada's daylight saving). The
record carries it as `closes`. A card without a readable deadline is not emitted, and is
counted.

THE LIST MOVES — THE SITEMAP COMPLETES IT

Every item of the list scores 1 and no order is asked, so the order changes from one request
to the next: page 50 read twice, 3 s apart, shared 7 adverts of 10 (2026-12-09). The URL
carries no sort (the client's own key map: `q`, `f`, geo keys, `page`, nothing else). The
first full walk of the pager read 4 973 distinct adverts of the 5 816 stated, with about 850
seen twice. The pager can never give the whole set.

`/sitemap.xml` does: 5 816 advert URLs, the stated count. After the pager, each advert the
sitemap lists and the list did not show is read on its own page. Its JSON-LD `JobPosting`
carries the same deadline as `validThrough` (checked on two adverts: 25 and 15 December on
both), the number as `identifier`, the employer and the city.

THE WITNESS

The «N postes actuellement offerts» the first page states, held against the distinct adverts
read, list and pages together, on a `--full` run. Fewer than 99 % of N makes it partial. The
default run is a sample of the list (20 pages, `--max-pages` to change it); it says so, and
is not partial for it. The list shows only
its first 10 000 results, so a stated N above that is partial too.

The rules (`robots.txt`, 2026-12-09): `User-agent: *` `Allow: /`, refusing `/api/`, the login
paths and `/candidat/`. No `Crawl-delay`: 2 s are ours.

Contacts: none in the cards read (2026-12-09). A number in a title would be withheld and
declared (#1321), by a body of the North American plan's shapes only (see `PHONE_RE`): a
numbered company («9479-7438 Québec inc.») or a job code is not a number anyone dials.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import math
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.quebecemploi.gouv.qc.ca"
BASE = f"https://{HOST}"
PER_PAGE = 10
# The default is a DECLARED SAMPLE: 20 list pages, 200 adverts in about 40 s. The whole board
# (`--full`) is the pager, then every advert the sitemap lists that the list did not show, each
# on its own page: about 1 400 requests, 50 minutes at 2 s (2026-12-09) — too long for a
# routine scan, so it is asked for, never implied.
SAMPLE_PAGES = 20
SHOWN_AT_MOST = 10000
ENOUGH = 0.99

STATED = re.compile(r"(\d[\d\s  ]*)\s+postes?\s+actuellement\s+offerts?")
CARD = re.compile(r'(?s)<li><div class="card card--default.*?</li>')
LINK = re.compile(r'<a[^>]*href="(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}-[^"/]*/visualisation-de-l-offre)"'
                  r'[^>]*>([^<]*)</a>')
NUMBERED = re.compile(r"^\s*(\d+)\s*[–—-]\s*(.+)$", re.S)
FIELD = re.compile(r'(?s)<svg[^>]*>.*?<path d="([^"]*)".*?</svg>\s*<p class="text-default text-base">([^<]*)</p>')
# the icon each field sits behind, by the start of its path (2026-12-09, 20 cards of 20)
ICONS = {"M370.33-524.33": "employer", "M480-168": "place", "M186.67-80": "deadline"}
DEADLINE = re.compile(r"Date limite d.inscription\s*:\s*(\d{1,2})(?:er)?\s+([a-zéû]+)\s+(\d{4})", re.I)
MONTHS = {"janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
          "juillet": 7, "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11,
          "décembre": 12, "decembre": 12}

# Canada dials the North American plan: 10 digits written 3-3-4 (with an optional +1 and
# brackets), or 7 written locally 3-4 — nothing else. The shared character-counting body took
# 204 of 4 966 adverts on the first full run (2026-12-09), and not one was a telephone: numbered
# companies («9479-7438 Québec inc», «92479880 Québec inc», «1234567 Canada inc»), a job code
# and a reference («CNP 70010 - 5989»), a reference and a date («ACVSAD-20261008»). This body
# takes the plan's shapes only. The alternation is grouped: `phone()` bounds the whole body.
PHONE_RE = _withheld.phone(_withheld.NANP)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every advert
# emitted. **SCOPE: the adverts of the pages walked (all of them unless `--max-pages`), whose
# registration deadline read on the list is today or later in Québec.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "quebec-emploi", "host": "www.quebecemploi.gouv.qc.ca", "by": "terms", "clause": "«Utilisation des services en ligne»",
           "says": "Il est interdit d'avoir recours à des robots ou à tout autre procédé automatisé pour accéder au site "
                   "Québec emploi ou pour y collecter, extraire, générer ou exploiter des données, notamment dans le but de "
                   "diffuser des offres d'emploi sur un autre site ou par tout autre moyen, ou encore de créer "
                   "automatiquement des profils candidats.",
           "means": "it is forbidden to use robots or any other automated process to access the Québec emploi site, or to "
                   "collect, extract, generate or use data on it, in particular to publish job adverts on another site or "
                   "by any other means, or to create candidate profiles automatically",
           "at": "https://www.quebecemploi.gouv.qc.ca/conditions-d-utilisation", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[quebecemploi] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "fr-CA,fr;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def _nth_sunday(year, month, n):
    d = datetime.date(year, month, 1)
    return d + datetime.timedelta(days=(6 - d.weekday()) % 7 + 7 * (n - 1))


def quebec_today(now=None):
    """Québec's date for an aware `now`: Eastern time, UTC−5, and UTC−4 from the second Sunday
    of March to the first Sunday of November at 2:00 local (Canada's rule since 2007). Written
    out rather than read from a tz database, which Windows does not ship."""
    now = (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(datetime.timezone.utc)
    y = now.year
    start = datetime.datetime.combine(_nth_sunday(y, 3, 2), datetime.time(7), datetime.timezone.utc)   # 2:00 EST
    end = datetime.datetime.combine(_nth_sunday(y, 11, 1), datetime.time(6), datetime.timezone.utc)    # 2:00 EDT
    offset = -4 if start <= now < end else -5
    return (now + datetime.timedelta(hours=offset)).date().isoformat()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s or ""))


def declare(r):
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def deadline_of(text):
    m = DEADLINE.search(text or "")
    if not m or m.group(2).lower() not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    except ValueError:
        return None


def stated_of(page):
    m = STATED.search(page)
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cards_of(page):
    """[(card dict or None when unreadable)] in the page's order."""
    out = []
    for li in CARD.findall(page):
        m = LINK.search(li)
        if not m:
            out.append(None)
            continue
        path, label = m.group(1), html_mod.unescape(m.group(2)).strip()
        n = NUMBERED.match(label)
        fields = {}
        for d, t in FIELD.findall(li):
            t = html_mod.unescape(t).strip()
            kind = next((k for pre, k in ICONS.items() if d.startswith(pre)), None)
            if kind is None and DEADLINE.search(t):
                kind = "deadline"
            if kind and kind not in fields:
                fields[kind] = t
        out.append({"path": path, "number": n.group(1) if n else None,
                    "title": n.group(2).strip() if n else label,
                    "employer": fields.get("employer"), "place": fields.get("place"),
                    "closes": deadline_of(fields.get("deadline", ""))})
    return out


UUID = re.compile(r"/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})-")
SITEMAP_LOC = re.compile(r"<loc>https://www\.quebecemploi\.gouv\.qc\.ca(/[0-9a-f]{8}-[0-9a-f-]{27}-[^<]*/visualisation-de-l-offre)</loc>")
LD = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')


def uuid_of(path):
    m = UUID.match(path)
    return m.group(1) if m else path


def sitemap_paths(xml):
    """{uuid: path} of every advert the sitemap lists — the complete set the list cannot give."""
    out = {}
    for path in SITEMAP_LOC.findall(xml):
        out.setdefault(uuid_of(path), html_mod.unescape(path))
    return out


def advert_of(page, path):
    """An advert page's JSON-LD `JobPosting` → a card dict, or None when unreadable."""
    for raw in LD.findall(page):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(d, dict) or d.get("@type") != "JobPosting":
            continue
        vt = str(d.get("validThrough") or "")
        closes = vt[:10] if re.match(r"\d{4}-\d{2}-\d{2}", vt) else None
        ident = d.get("identifier") if isinstance(d.get("identifier"), dict) else {}
        org = d.get("hiringOrganization") if isinstance(d.get("hiringOrganization"), dict) else {}
        loc = d.get("jobLocation") if isinstance(d.get("jobLocation"), dict) else {}
        addr = loc.get("address") if isinstance(loc.get("address"), dict) else {}
        return {"path": path, "number": str(ident.get("value") or "") or None, "title": str(d.get("title") or "").strip(),
                "employer": org.get("name"), "place": addr.get("addressLocality"), "closes": closes}
    return None


def record(c):
    rid = c["number"] or uuid_of(c["path"])
    return declare({
        "source": "quebecemploi", "country": "CA",
        "ledger_id": f"quebecemploi:{rid}", "id": rid, "url": BASE + c["path"],
        "title": scrub(c["title"]),
        "employer": scrub(c["employer"]) or None,
        "location": (scrub(c["place"]) + ", QC") if c["place"] else "QC",
        "closes": c["closes"],
    })


def cmd_jobs(a, get=fetch, today=None):
    today = today or quebec_today()
    code, first = get(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}")
    stated = stated_of(first)
    if stated is None:
        die(f"{BASE}/: no «N postes actuellement offerts» — the page changed; a misreading.", EXIT_PARTIAL)
    pages = max(1, math.ceil(min(stated, SHOWN_AT_MOST) / PER_PAGE))
    full = bool(getattr(a, "full", False))
    walk = pages if full else min(pages, a.max_pages or SAMPLE_PAGES)
    bounded = walk < pages
    seen, emitted, unreadable, no_deadline, past, failed = set(), 0, 0, 0, 0, []

    def take(c):
        nonlocal emitted, no_deadline, past
        if c["closes"] is None:
            no_deadline += 1
            return
        if c["closes"] < today:
            past += 1
            return
        if a.limit and emitted >= a.limit:
            return
        print(json.dumps(record(c), ensure_ascii=False))
        emitted += 1

    for n in range(1, walk + 1):
        if n == 1:
            page = first
        else:
            code, page = get(f"{BASE}/?page={n}")
            if code != 200:
                failed.append((f"page {n}", code))
                continue
        cards = cards_of(page)
        if not cards:
            failed.append((f"page {n}", "0 cards"))
            continue
        for c in cards:
            if c is None:
                unreadable += 1
                continue
            key = uuid_of(c["path"])
            if key in seen:
                continue
            seen.add(key)
            take(c)
    from_list = len(seen)
    # the list's order moves from one request to the next (every item scores 1, no order is
    # asked): page 50 read twice 3 s apart shared 7 of 10 adverts (2026-12-09). The pager can
    # never give the whole set; the sitemap does, and each advert it lists that the list did not
    # show is read on its own page, whose JSON-LD carries the same deadline as `validThrough`.
    listed, from_pages, gone = None, 0, 0
    if not bounded:
        code, xml = get(BASE + "/sitemap.xml")
        if code != 200:
            failed.append(("sitemap", code))
        else:
            listed = sitemap_paths(xml)
            for key, path in listed.items():
                if key in seen:
                    continue
                code, page = get(BASE + path)
                if code in (404, 410):
                    # the sitemap is regenerated less often than adverts are taken down: 8 of
                    # 5 816 answered 404 on the first --full run (2026-12-09). A withdrawn
                    # advert is not open, and not a failure to read.
                    gone += 1
                    continue
                if code != 200:
                    failed.append((path[:45], code))
                    continue
                c = advert_of(page, path)
                if c is None:
                    unreadable += 1
                    continue
                seen.add(key)
                from_pages += 1
                take(c)
    short = (not bounded) and len(seen) < ENOUGH * min(stated, SHOWN_AT_MOST)
    note(f"{emitted} advert(s) emitted, open by the board's own deadline (today in Québec: {today}). "
         f"{len(seen)} distinct read against «{stated} postes actuellement offerts»: {from_list} on {walk} of {pages} "
         f"list page(s)"
         + (f", {from_pages} more on their own page from the sitemap's {len(listed)}"
            + (f" ({gone} of its adverts withdrawn since: 404)" if gone else "") if listed is not None else "")
         + (f" — a SAMPLE of the list ({walk} page(s)), not the whole board: `--full` reads it all, about 50 min"
            if bounded else "")
         + f"; {past} past their deadline, {no_deadline} without a readable deadline, {unreadable} unreadable"
         + (f"; failed: {failed[:5]}{' …' if len(failed) > 5 else ''} ({len(failed)})" if failed else "")
         + ("; fewer than 99 % of the stated count" if short else "")
         + (f"; the list shows only its first {SHOWN_AT_MOST}" if stated > SHOWN_AT_MOST else "") + ".")
    if failed or unreadable or short or stated > SHOWN_AT_MOST:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Québec emploi: the adverts of the list, open by their own deadline.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the list's adverts whose registration deadline is today or later")
    j.add_argument("--max-pages", type=int, help=f"the sample: N list pages of 10 (default {SAMPLE_PAGES})")
    j.add_argument("--full", action="store_true", help="the whole board: every list page, then each advert the "
                   "sitemap lists that the list did not show, on its own page — about 1 400 requests, 50 min")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
