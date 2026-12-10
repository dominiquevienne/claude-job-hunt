#!/usr/bin/env python3
"""Ledigajobb (`ledigajobb.se`, Sweden): the whole list `/lediga-jobb` and the pager it writes; each
advert page is opened only on request, for its closing day and its link to another board.

  ledigajobb.py list [--pages N] [--limit N] [--details N]

THE RULES (#2025): one group, `*`, refusing `/sok?*`, `/jobb-red/*` and `/cdn-cgi/`. The list, its
pager and the adverts are allowed; every URL is guarded with `agents=("claude-user",)`. The search
(`/sok?`) is never asked.
The terms (§ 8) forbid collecting, by hand or by bots, in order to copy the service: quoted, dated and read on the card.

THE ROUTE

`/lediga-jobb` is server-rendered, 50 cards a page, and its pager names the last page
(`/lediga-jobb/718` on 2026-12-10). The adapter walks `/lediga-jobb/<n>` up to it, 26 minutes that day
at 2 s a request; `--pages` and `--limit` stop it earlier and the run line says so. Paid cards
(«Annons») come back on page after page: an id is emitted once and its repeats are counted.

The card shows no closing day. It is on the advert (`JobPosting.validThrough`), one request each, so
the default walk leaves `closes`, `positions` and `same_as` null and says so. `--details N` opens the
first N adverts: one past its closing day is then counted and not emitted.

THE POSTED DAY HAS NO YEAR ON THE CARD («22 apr»). It is read as the latest such day that is not in
the future. The unpaid cards run newest first, so once one of them turns out later than the cards
before it, the year is no longer established: `posted` is null from there on, and counted.

MOSTLY A MIRROR OF PLATSBANKEN

Measured on 20 adverts on 2026-12-09 (#2025): 13 were Platsbanken adverts, 1 was close, 6 were not
found. The advert names no source. `same_as` is set only when the advert's own apply link is an
advert of a board read here (Varbi, Teamtailor, Platsbanken), in that script's own id form. Titles are never
matched, and nothing is dropped for being a likely copy: the reader chooses. A card whose employer
logo is served by Arbetsförmedlingen points to a relayed advert but carries no id: counted, no more.

THE RECORD: named in `KEEP`. The employer's phone and street address in the `JobPosting`, and the
advert's text, never leave; `withheld_fields` names what an opened advert held. 2 s between requests.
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
from _ldjson import postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld
from _withheld import filled, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Sweden: 7 to 10 national digits after a 0, +46 or 0046
PHONE_RE = _withheld.phone(r"(?:(?:\+|00)46[\s().\-/]*(?:\(0\))?|0)[1-9](?:[\s().\-/]{0,2}\d){6,9}")
OLD = 60   # days; counted in the run line, never set aside: the closing day is on the advert, not on the card

HOST = "ledigajobb.se"
BASE = f"https://{HOST}"
LIST = BASE + "/lediga-jobb"
CARD = re.compile(r'(?=<div class="d-flex job-card[ "])')
BOX = re.compile(r'id="job-result-([0-9a-f]+)"')
TITLE = re.compile(r'<a [^>]*href="https://ledigajobb\.se(/jobb/([0-9a-f]+)/[^"]*)"\s+data-job-box-title>(.*?)</a>', re.S)
BADGE = re.compile(r'<span class="job-card__new-badge">.*?</span>', re.S)
EMPLOYER = re.compile(r'search-link"\s+data-box-none-clickable>\s*<span class="text-truncate-1">(.*?)</span>(.*?)</span>\s*(?:<span class="dot|<a |</div>)', re.S)
PLACE = re.compile(r'<a class="d-none d-md-flex[^"]*item-animation"\s*(?:href="([^"]*)")?\s*>\s*<span class="text-truncate-1[^"]*">(.*?)</span>', re.S)
HOURS = re.compile(r'<span class="flex-shrink-0 text-nowrap">(.*?)</span>', re.S)
POSTED = re.compile(r'<small class="[^"]*">(.*?)</small>', re.S)
STATED = re.compile(r"Hitta ditt jobb bland ([\d\s]+?) lediga tjänster")
PAGER = re.compile(r'class="page-link" href="/lediga-jobb/(\d+)"')
POSITIONS = re.compile(r'>Antal platser</span>\s*<span class="mt-2">\s*(\d+)\s*</span>')
AF_LOGO = re.compile(r'<img [^>]*src="https://arbetsformedlingen\.se/rest/employer-logo-api/')
APPLY = re.compile(r'data-apply-link="([^"]+)"')
TEAMTAILOR = re.compile(r"^https://([a-z0-9-]+)\.teamtailor\.com/jobs/(\d+)(?:[-/?]|$)", re.I)
VARBI = re.compile(r"^https://([a-z0-9-]+\.varbi\.com)/[a-z]{2}/what:job/jobID:(\d+)(?:[/?]|$)", re.I)
PLATSBANKEN = re.compile(r"^https://(?:www\.)?arbetsformedlingen\.se/platsbanken/annonser/(\d+)(?:[/?]|$)", re.I)
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mars", "apr", "maj", "juni", "juli", "aug",
                                      "sep", "okt", "nov", "dec"), 1)}
ABROAD = "/jobba-utomlands/"
UNIT = " «lediga tjänster», which are vacancies: one advert can hold several"
# The lands met on 2026-12-10, as the links spell them and, where it differs, as a page names them.
COUNTRIES = {"sverige": "SE", "norge": "NO", "danmark": "DK", "finland": "FI", "malta": "MT", "spanien": "ES",
             "schweiz": "CH", "frankrike": "FR", "grekland": "GR", "cypern": "CY", "aland": "AX", "åland": "AX",
             "usa": "US", "thailand": "TH", "nederlanderna": "NL", "nederländerna": "NL", "portugal": "PT",
             "polen": "PL", "kirgizistan": "KG", "bulgarien": "BG", "belgien": "BE",
             "england-uk-och-nordirland": "GB", "england (uk) och nordirland": "GB"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "remote", "hours",
        "sponsored", "posted", "closes", "positions", "same_as", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ledigajobb] {msg}", file=sys.stderr)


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
    """(status, page). A transport failure is (None, ""): one lost page of 716 is named, not fatal."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sv,en;q=0.8"})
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


def scrub(s, field, took):
    """`s` without its telephones and e-mails; what left is named in `took`. Two titles held one on 2026-12-10."""
    for what, rx in (("e-mail", MAIL_RE), ("telephone", PHONE_RE)):
        out = rx.sub(f"[{what} withheld]", s or "")
        if out != (s or ""):
            took.append(f"{field}:{what}")
            s = out
    return s or None


def day(label, today):
    """«Idag», «Igår», «22 apr»: the latest such day that is not after `today`."""
    label = label.lower()
    if label in ("idag", "igår"):
        return today - datetime.timedelta(days=label == "igår")
    m = re.fullmatch(r"(\d{1,2}) ([a-z]+)\.?", label)
    if not m or m.group(2) not in MONTHS:
        return None
    for year in (today.year, today.year - 1):
        try:
            d = datetime.date(year, MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            continue
        if d <= today:
            return d
    return None


def country(href):
    """The place link says it: `/lediga-jobb/<kommun>` is a Swedish list, `/jobba-utomlands/<land>` is not."""
    return COUNTRIES.get(urllib.parse.unquote(href[len(ABROAD):]).lower()) if href.startswith(ABROAD) else "SE"


def cards(page, today):
    out = []
    for block in CARD.split(page)[1:]:
        t = TITLE.search(block)
        if not t:
            continue
        e, p, h, d = EMPLOYER.search(block), PLACE.findall(block), HOURS.search(block), POSTED.search(block)
        hrefs, names = [x for x, _ in p], [text(x).strip(" ,") for _, x in p]
        placed = [y for x, y in zip(hrefs, names) if y and x.startswith(("/lediga-jobb/", "/loc/", ABROAD))]
        countries = {country(x) for x in hrefs if x.startswith(("/lediga-jobb/", "/loc/lediga-jobb-", ABROAD))}
        posted = day(text(d.group(1)), today) if d else None
        took = []
        title, employer = scrub(text(BADGE.sub("", t.group(3))), "title", took), scrub(text(e.group(1)) if e else "", "employer", took)
        rec = {"source": "ledigajobb", "ledger_id": f"ledigajobb:{t.group(2)}", "id": t.group(2),
               "country": countries.pop() if len(countries) == 1 else None,
               "url": wire_url(BASE + htmlmod.unescape(t.group(1))), "title": title, "employer": employer,
               "place": ", ".join(placed) or None,
               "remote": "Distans" in names, "hours": (text(h.group(1)) if h else "") or None,
               "sponsored": bool(e and ">Annons<" in e.group(2)),
               "posted": posted.isoformat() if posted else None, "_af": bool(AF_LOGO.search(block)), "withheld_fields": took or None}
        if withheld_a_contact(took):
            rec["contacts_withheld"] = True
        out.append(rec)
    return out


def same_as(page):
    """The advert's own apply link, when it is an advert of a board read here. Never opened.
    An employer's own domain in front of one of them does not name the tenant: no id."""
    for link in APPLY.findall(page):
        link = htmlmod.unescape(link)
        v, t, p = VARBI.match(link), TEAMTAILOR.match(link), PLATSBANKEN.match(link)
        if v:
            return f"varbi:{v.group(1).lower()}:{v.group(2)}"
        if t:
            return f"teamtailor:{t.group(1).lower()}:{t.group(2)}"
        if p:
            return f"platsbanken:{p.group(1)}"
    return None


def swedish_day(stamp):
    """The Swedish day of a UTC stamp: 22:59:59Z in winter and 21:59:59Z in summer both end a day
    there, and one hour added keeps each on that day."""
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?(?:Z|\+00:00)$", str(stamp or ""))
    try:
        return (datetime.datetime.fromisoformat(m.group(1)) + datetime.timedelta(hours=1)).date() if m else None
    except ValueError:
        return None


def detail(page):
    """What the advert page adds to a card, or None when it holds no JobPosting."""
    jp = next(iter(postings(page)), None)
    if jp is None:
        return None
    org = jp.get("hiringOrganization")
    org = org if isinstance(org, dict) else {}
    loc = jp.get("jobLocation")
    addr = loc.get("address") if isinstance(loc, dict) else None
    addr = addr if isinstance(addr, dict) else {}
    held = [name for name, value in (("telephone", org.get("telephone")), ("e-mail", org.get("email")),
                                     ("address", org.get("address"))) if filled(value) and str(value).strip(" .")]
    places = POSITIONS.search(page)
    rec = {"closes": swedish_day(jp.get("validThrough")), "same_as": same_as(page),
           "positions": int(places.group(1)) if places else None,
           "country": COUNTRIES.get(str(addr.get("addressCountry") or "").strip().lower()),
           "withheld_fields": held or None}
    posted = re.match(r"\d{4}-\d\d-\d\d", str(jp.get("datePosted") or ""))
    if posted:
        rec["posted"] = posted.group(0)
    if withheld_a_contact(held):
        rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    seen, unread, ads_unread = set(), [], []
    n, last, stated, stopped = 1, 1, None, ""
    count = dict.fromkeys(("emitted", "repeats", "closed", "opened", "same", "undated", "noyear", "noplace", "nocountry", "noemployer", "paid", "af", "old"), 0)
    cut = (today - datetime.timedelta(days=OLD)).isoformat()
    previous = None
    while n <= last and not stopped:
        url = LIST if n == 1 else f"{LIST}/{n}"
        code, page = get(url)
        got = cards(page, today) if code == 200 else []
        if code == 200 and len(got) != len(set(BOX.findall(page))):
            got = []
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no readable card — a misreading, not an empty board.", EXIT_PARTIAL)
            unread.append(n)
            note(f"{url}: HTTP {code}, cards not read")
            if len(unread) >= 5 and unread[-5] == n - 4:
                stopped = "5 pages in a row unread"
            n += 1
            continue
        if stated is None:
            m = STATED.search(htmlmod.unescape(page))
            stated = int(re.sub(r"\s", "", m.group(1))) if m else None
        last = max([last] + [int(x) for x in PAGER.findall(page)])
        for rec in got:
            if rec["id"] in seen:
                count["repeats"] += 1
                continue
            if a.limit and count["emitted"] >= a.limit:
                stopped = f"--limit {a.limit}"
                break
            seen.add(rec["id"])
            if not rec["sponsored"] and rec["posted"]:
                if previous and rec["posted"] > previous:
                    rec["posted"], rec["_noyear"] = None, True
                else:
                    previous = rec["posted"]
            if count["opened"] + len(ads_unread) < (a.details or 0):
                code, ad = get(rec["url"])
                more = detail(ad) if code == 200 else None
                if more is None:
                    ads_unread.append(rec["url"])
                    note(f"{rec['url']}: HTTP {code}, no JobPosting read; the card is emitted without it")
                else:
                    count["opened"] += 1
                    if more["closes"] and more["closes"] < today:
                        count["closed"] += 1
                        continue
                    more["closes"] = more["closes"].isoformat() if more["closes"] else None
                    more["country"] = more["country"] or rec["country"]
                    more["withheld_fields"] = (rec["withheld_fields"] or []) + (more["withheld_fields"] or []) or None
                    rec.update(more)
            count["same"] += bool(rec.get("same_as"))
            count["af"] += rec["_af"]
            count["paid"] += rec["sponsored"]
            count["noyear"] += bool(rec.get("_noyear") and not rec["posted"])
            count["undated"] += not rec["posted"]
            count["old"] += bool(rec["posted"] and rec["posted"] < cut and not rec.get("closes"))
            count["noplace"] += not rec["place"]
            count["nocountry"] += not rec["country"]
            count["noemployer"] += not rec["employer"]
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            count["emitted"] += 1
        n += 1
        if a.pages and n > a.pages and n <= last and not stopped:
            stopped = f"--pages {a.pages}"
    report(a, count, stated, n - 1, last, stopped, unread, ads_unread)
    if unread or ads_unread:
        sys.exit(EXIT_PARTIAL)


def report(a, c, stated, read, last, stopped, unread, ads_unread):
    gone = f" {unread}" if unread else ""
    note(f"page(s) 1 to {read} of {last} asked, {len(unread)} unread{gone}; **{c['emitted']} emitted** "
         f"({c['paid']} paid cards), {c['closed']} closed by their own date (set aside), "
         f"{c['repeats']} repeat(s) of an id already seen{f'; stopped by {stopped}' if stopped else ''}. "
         f"The site states {stated if stated is not None else 'no total'}{UNIT if stated is not None else ''}.")
    note(f"of the emitted: {c['undated']} without a posted day ({c['noyear']} whose year the list does not establish), "
         f"{c['noplace']} without a place, {c['nocountry']} without a country, {c['noemployer']} without an employer; **{c['old']} posted more than {OLD} days ago whose closing day was not read** (--details reads it).")
    note(f"{c['opened']} advert(s) opened, {len(ads_unread)} unread: read {c['emitted']} · same_as {c['same']} (the advert's own "
         f"apply link) · {c['opened'] - c['closed'] - c['same']} opened without such a link · "
         f"{c['emitted'] - (c['opened'] - c['closed'])} not opened, whose `closes`, `positions` and `same_as` are null.")
    note(f"uncertain: {c['af']} of the emitted show an employer logo served by Arbetsförmedlingen, the sign of an advert relayed "
         f"from Platsbanken, with no advert id, so no `same_as`. On 2026-12-09, 13 of 20 adverts read were on Platsbanken too.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Ledigajobb (Sweden): the whole list, and the closing day of the first N adverts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /lediga-jobb and its pager")
    s_.add_argument("--pages", type=int, help="stop after N list pages (50 cards each)")
    s_.add_argument("--limit", type=int, help="stop after N records")
    s_.add_argument("--details", type=int, default=0, metavar="N", help="open the first N adverts (closing day, same_as); default none")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
