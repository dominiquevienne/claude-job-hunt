#!/usr/bin/env python3
"""Zambia Job Alerts (`zambiajobalerts.com`, Zambia), a WordPress / WP Job Manager board: the list
`/jobs/` and the pages `/jobs/page/N/` it writes, then each advert's own page. **The board never takes an
old advert down; archived and closed adverts are counted apart and never emitted.**

  zambiajobalerts.py list [--max-pages N | --full] [--max-age DAYS] [--limit N]

THE RULES (#2029): `robots.txt` has one `*` group, which allows `/jobs/` and `/job/`. 2 s between requests.

THE ENUMERATOR, chosen on 2026-12-10: the declared `/feed/` holds career guides, not vacancies. The declared
sitemap holds addresses and a `lastmod`, no closing date; file 5 of the 29 its index names ends at 90 days
and file 8 answers 404. The list shows 20 cards a page with id, title, employer, place, date posted and,
when the board has one, «Closes ‹date›». So the list is read.

EACH ADVERT IS OPENED. The card is not enough: most cards state no closing date while the advert's text does
(«Deadline for receiving applications is THURSDAY 3rd DECEMBER 2026»), and when the card states one it is
often 30 days after the posting while the text says sooner. Two dates are read: the board's field and the
date the text labels as its deadline. **Either one past = closed.** `closes` is the earlier of the two.

THE STOP: the list is in order of posting date, newest first: 225 pages read on 2026-12-10, 4 499 cards back to
2026-09-06, not one newer than the card before it, and no featured row. `--full` walks it until a page where every card
was posted before the `--max-age` cut and none states a closing date still to come. An advert behind that
page with a later closing date is missed: the run line says so and counts the cards found out of order.
The default reads a declared sample of 5 pages: one request per advert, 2 767 adverts in 60 days that day.

REPOSTS: those 2 767 adverts carry 1 350 distinct titles; the board reposts in bulk, mostly on Sundays, with a
new id and a new date. So a recent date is not proof of a recent vacancy. No card showed a board date
already past, nor any board date on an advert older than 30 days: an advert with a board date seems to leave the
list when it passes. The ones without stay for good, so the date in their text is what closes them.

ARCHIVED: the board writes «(Archived Vacancy)» in the advert page's `<title>`. Such an advert is counted.
Not emitted either, and counted: tenders and calls, sales of CVs, scholarships and awards.
The advert's text is never emitted, only its length; contacts in it never leave.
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

import _withheld
from _decode import decode_body
from _ldjson import one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "zambiajobalerts.com"
BASE = f"https://{HOST}"
LIST = BASE + "/jobs/"
SAMPLE_PAGES, MAX_AGE = 5, 60
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
CARD = re.compile(r'<article id="job-(\d+)" class="[^"]*\bzja-job-card\b[^"]*">(.*?)</article>', re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")

# A date as the adverts write it, then the words that make it a deadline.
_DATE = (r"(\d{1,2}\s?(?:st|nd|rd|th)?,?\s+(?:of\s+|day of\s+)?[A-Za-z]{3,9}\.?,?\s+20\d\d"
         r"|[A-Za-z]{3,9}\s+\d{1,2}\s?(?:st|nd|rd|th)?,?\s+20\d\d|\d{1,2}[/.-]\d{1,2}[/.-]20\d\d)")
_LABEL = r"(?:dead\s?line|closing date|closes? on|close(?=\s+\d)|closing on|not later than|no later than|on or before|last date|due date)"
LABELLED = re.compile(rf"(?i)\b{_LABEL}\b[^.;]{{0,90}}?(?<!\d){_DATE}")
BY = re.compile(rf"(?i)\b(?:appl\w*|submi\w*|send|sent|email\w*|receiv\w*|reach)\b.{{0,250}}?\b(?:by|before|until)\b[^.;]{{0,45}}?(?<!\d){_DATE}")
# The US Embassy's form: «Open Period: 12/09/2026 – 12/24/2026 Format MM/DD/YYYY», month first because it says so.
OPEN_PERIOD = re.compile(r"Open Period:\s*[\d/]+\s*[–-]\s*(\d{1,2})/(\d{1,2})/(20\d\d)\s*Format MM/DD/YYYY")

# What is not a vacancy, read on the title. A role word after it makes it a job again («Tender Officer»).
_ROLE = r"(?!\s*(?:&|and)?\s*\w*\s*(?:officer|manager|specialist|co-?ordinator|administrator|clerk|assistant|analyst|engineer|lead|writer|executive|advisor)\b)"
ASIDE = (
    ("tenders and calls", re.compile(r"(?i)\b(?:tenders?|rfq|rfp|eoi|requests? for (?:quotations?|proposals?|expressions? of interest)"
                                     r"|expressions? of interest|invitation (?:to|for) bids?|pre-?qualification"
                                     r"|registration of suppliers|(?:preferred )?suppliers? (?:listing|registration))\b" + _ROLE)),
    ("CV sales and job-seekers", re.compile(r"(?i)\bprofessional cvs?\b|\bcv[- ]writing\b|\b(?:get|have|without|upgrad\w+)\b.{0,20}\ba? ?cv\b"
                                            r"|\b(?:seeking|looking for) (?:a |an )?(?:job|work|employment)\b")),
    ("scholarships and awards", re.compile(r"(?i)\b(?:scholarships?|bursar(?:y|ies)|call for .{0,60}awards?)\b" + _ROLE)),
    ("adult", re.compile(r"(?i)\b(?:erotic|call girls?|escort services?|hook-?ups?)\b")),
)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "employment_type", "sector", "openings",
        "posted", "closes", "closes_board", "closes_text", "board_says_unavailable", "description_chars",
        "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zambiajobalerts] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    s = htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", htmlmod.unescape(s)).strip() or None


def scrub(s):
    """A contact written in an emitted field leaves a marker that `_withheld.taken` reads back."""
    if not s:
        return s
    s = MAIL_RE.sub("[e-mail withheld]", s)
    return PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", s)


def a_date(s):
    """«December 9, 2026», «16 th October, 2026» or «15/12/2026» (day first)."""
    s = re.sub(r"(?i)(\d)\s?(?:st|nd|rd|th)\b", r"\1", s or "").lower()
    m = re.match(r"\s*([a-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})", s)
    g = (m.group(3), MONTHS.get(m.group(1)), m.group(2)) if m else None
    if not g:
        m = re.match(r"\s*(\d{1,2}),?\s+(?:of\s+|day of\s+)?([a-z]{3})[a-z]*\.?,?\s+(\d{4})", s)
        g = (m.group(3), MONTHS.get(m.group(2)), m.group(1)) if m else None
    if not g:
        m = re.match(r"\s*(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", s)
        g = (m.group(3), m.group(2), m.group(1)) if m else None
    try:
        return datetime.date(*map(int, g)) if g and g[1] else None
    except ValueError:
        return None


def iso(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def cards(page):
    """The list's cards; None where a card does not read. The page's other links are never taken for adverts."""
    out = []
    for jid, block in CARD.findall(page):
        u = re.search(r'class="zja-job-card__main" href="(https://zambiajobalerts\.com/job/[^"/?#]+/)"', block)
        t = re.search(r"<h3[^>]*>(.*?)</h3>", block, re.S)
        items = [text(x) or "" for x in re.findall(r"<li[^>]*>(.*?)</li>", block, re.S)]
        closes = next((a_date(x[7:]) for x in items if x.startswith("Closes ")), None)
        posted = next((d for x in items if not x.startswith("Closes ") for d in [a_date(x)] if d), None)
        out.append({"id": jid, "url": u.group(1), "title": text(t.group(1)), "closes": closes, "posted": posted} if u and t else None)
    return out


def text_deadline(flat):
    """The latest date the advert's own text labels as its deadline; None when it labels none."""
    us = OPEN_PERIOD.search(flat or "")
    if us:
        return a_date(f"{us.group(2)}/{us.group(1)}/{us.group(3)}")
    for pattern in (LABELLED, BY):
        found = [d for d in (a_date(m.group(1)) for m in pattern.finditer(flat or "")) if d]
        if found:
            return max(found)
    return None


def read_advert(page):
    t = re.search(r"<title>(.*?)</title>", page, re.S)
    body = re.search(r'<section class="zja-job-description">(.*?)</section>', page, re.S)
    # an inline tag can cut a date («202<span>6</span>»), so inline tags leave no space here
    markup = re.sub(r"(?i)</?(?:span|strong|em|b|i|u|sup|font|mark)\b[^>]*>", "", body.group(1) if body else "")
    flat = re.sub(r"^Job description ?", "", text(markup) or "")
    p = next((x for x in postings(page) if isinstance(x, dict)), None)
    flat = "" if flat.lower() == "unknown" else flat   # the board's filler when the advert is only a picture or nothing
    return {"archived": bool(t and re.search(r"(?i)\(archived vacancy\)", t.group(1))), "posting": p, "flat": flat,
            "unavailable": "<strong>Applications unavailable</strong>" in page}


def openings(title):
    m = re.search(r"(?i)\b(\d{1,3})\s+(?:positions?|openings?|posts?|vacancies|slots?)\b|\bx\s?(\d{1,3})\b"
                  r"|\bpositions\s*\((\d{1,3})\)", title)
    return int(next(g for g in m.groups() if g)) if m else None


def aside(title):
    return next((name for name, pattern in ASIDE if pattern.search(title.replace("_", " "))), None)


def record(card, ad, closes_board, closes_text):
    p = ad["posting"]
    org, place = one(p.get("hiringOrganization")) or {}, one(p.get("jobLocation")) or {}
    addr = one(place.get("address")) or {}
    dates = [d for d in (closes_board, closes_text) if d]
    posted = iso(p.get("datePosted")) or card["posted"]
    rec = {"source": "zambiajobalerts", "country": addr.get("addressCountry"), "ledger_id": f"zambiajobalerts:{card['id']}",
           "id": card["id"], "url": card["url"], "title": scrub(card["title"]), "employer": scrub(text(org.get("name"))),
           "place": scrub(text(addr.get("addressLocality"))), "employment_type": p.get("employmentType"),
           "sector": text(p.get("industry")), "openings": openings(card["title"]), "posted": posted.isoformat() if posted else None,
           "closes": min(dates).isoformat() if dates else None, "closes_board": closes_board.isoformat() if closes_board else None,
           "closes_text": closes_text.isoformat() if closes_text else None, "board_says_unavailable": ad["unavailable"],
           "description_chars": len(ad["flat"])}
    rec["withheld_fields"] = taken(rec) or None
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    return {k: rec[k] for k in KEEP if k in rec}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    n, pages, seen, opened, emitted, missed, disorder, last, stopped = 1, 0, set(), 0, 0, 0, 0, 1, None
    total, unread, held, previous = 1, [], {name: 0 for name, _ in ASIDE}, None
    archived, closed_board, closed_text, old, silent, undated, default30, limited, blank = 0, 0, 0, 0, 0, 0, 0, 0, 0
    names, repeats = set(), 0
    while True:
        url = LIST if n == 1 else f"{LIST}page/{n}/"
        code, page = get(url)
        rows = cards(page) if code == 200 else []
        if not rows:
            if n == 1:
                die(f"{url}: HTTP {code}, no advert card — the markup changed or the page was not served; "
                    f"a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no advert card — not read, the walk ends here")
            break
        pages += 1
        missed += rows.count(None)
        rows = [c for c in rows if c]
        for c in rows:
            if c["posted"] and previous and c["posted"] > previous:
                disorder += 1
            previous = c["posted"] or previous
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            kind = aside(c["title"])
            if kind:
                held[kind] += 1
                continue
            if c["closes"] and c["closes"] < today:
                closed_board += 1
                continue
            if not c["closes"] and (c["posted"] is None or c["posted"] < cut):
                old += 1
                continue
            code, markup = get(c["url"])
            if code != 200:
                unread.append(c["url"])
                note(f"{c['url']}: HTTP {code} — not read, named here")
                continue
            opened += 1
            ad = read_advert(markup)
            if ad["archived"]:
                archived += 1
                continue
            if not ad["posting"]:
                silent += 1
                note(f"{c['url']}: no JobPosting and no «Archived Vacancy» mark — not emitted, named here")
                continue
            board, own = iso(ad["posting"].get("validThrough")) or c["closes"], text_deadline(ad["flat"])
            if board and board < today:
                closed_board += 1
                continue
            if own and own < today:
                closed_text += 1
                continue
            if a.limit and emitted >= a.limit:
                limited += 1
                continue
            rec = record(c, ad, board, own)
            undated += not (board or own)
            blank += not ad["flat"]
            default30 += bool(board and c["posted"] and (board - c["posted"]).days == 30)
            name = (rec["title"].lower(), (rec["employer"] or "").lower())
            repeats += name in names
            names.add(name)
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        written = {int(x) for x in re.findall(r'href="https://zambiajobalerts\.com/jobs/page/(\d+)/"', page)}
        total = max(written | {total, n})
        if rows and all((c["posted"] and c["posted"] < cut) and not (c["closes"] and c["closes"] >= today) for c in rows):
            stopped = f"stopped at page {n}, the first where every card was posted before {cut} and states no closing date to come"
            break
        if n + 1 not in written:
            stopped = f"page {n} writes no next page"
            break
        if not a.full and n >= (a.max_pages or SAMPLE_PAGES):
            stopped = "a SAMPLE (`--full` walks to the stop; every advert is one request)"
            break
        n += 1
    aside_line = " · ".join(f"{v} {k}" for k, v in held.items())
    closed = closed_board + closed_text
    note(f"{pages} list page(s) of {total} written by the pager — {stopped or 'the walk was cut short'}; {len(seen)} distinct "
         f"adverts listed, {opened} opened, {len(unread)} unread, {missed} card(s) that do not read: **emitted {emitted} · archived "
         f"set aside {archived} · closed set aside {closed}** ({closed_board} by the board's date, {closed_text} by the date in "
         f"their own text) · {old} with no closing date and older than {a.max_age} days (`--max-age`) · {silent} with no JobPosting · "
         f"not vacancies: {aside_line}" + (f" · {limited} more open under `--limit`" if a.limit else "") + ".")
    note(f"of the {emitted} emitted, {undated} have no closing date that reads, {blank} have no text at all (the board writes «unknown»), {default30} have a board date exactly 30 days after "
         f"the posting, {repeats} carry the title and employer of another (the board reposts; each is one row). The board states no number of open adverts: no witness. {disorder} card(s) newer than the one before them. "
         f"The {total - pages} page(s) not read hold older adverts, archive included; an open one there is missed.")
    if not emitted:
        note("zero open advert: every advert listed was read and set aside for the reasons above." if not (unread or missed or silent)
             else "zero open advert, with adverts not read: not established that the board is empty.")
    if unread or missed or silent:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Zambia Job Alerts: open adverts only; archived and closed ones counted apart.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the list and its written pages; each advert opened once for its closing date")
    s_.add_argument("--max-pages", type=int, help=f"sample size in list pages (default {SAMPLE_PAGES}, 20 adverts each)")
    s_.add_argument("--full", action="store_true", help="walk until a list page is wholly older than --max-age (hours at 60 days)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"an advert with no closing date is emitted only at most this many days old (default {MAX_AGE})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
