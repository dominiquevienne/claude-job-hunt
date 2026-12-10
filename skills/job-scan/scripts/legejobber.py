#!/usr/bin/env python3
"""Legejobber (`www.legejobber.no`, Norway): the doctors' board of the Medical Association's journal. Every advert
of its active list, each opened once. One advert is one row.

  legejobber.py list [--max-age DAYS] [--limit N]

THE RULES (#2151): `robots.txt` has one group, `*`, which refuses `/admin` and `/epi`. Every URL is guarded with
`agents=("claude-user",)`. No `Crawl-delay`: 2 s between requests.

THE ROUTE: `/aktive-annonser/`, one page that links every active advert. The declared sitemap also holds adverts
long expired, so it is not read. The list states no total.

THE CLOSING DATE IS «SØKNADSFRIST» ON THE PAGE, NOT `validThrough`. Measured on the whole list, 2026-12-10:
`validThrough` is three days after the deadline where the page gives a day, and two or three days after the
POSTING where the page says «Snarest» (as soon as possible), so it would close an advert the list still shows as
active. `closes` is the page's day; with «Snarest» it is null and `--max-age` decides (60 days, strict).
`valid_through` keeps what the JSON-LD says.

WHAT IS NOT A JOB: the category «Ledige lokaler» offers premises to a doctor who brings a practice. The category
decides, never the title (one is titled «Fastlege eller avtalespesialist»). Counted, never emitted.

LOCUMS: «Vikariat i privat praksis» are requests of single practices, with a start and an end. They are emitted
with `kind: locum` and counted apart. Their JSON-LD names «Legejobber API» as the employer: that is the tool, so
`employer` is null and `workplace` carries the practice. One whose period is over is counted, never emitted.

THE COUNTRY is the advert's own: a few posts are abroad. One the table below does not know is null, with
`country_as_written`.

WHAT IS NEVER EMITTED: the advert's text, the «Kontaktperson» card (name, phone, e-mail), the application link,
which is often a `mailto:`. The doctors' profiles and the alerts are never asked.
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
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _site import declare
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.legejobber.no"
LIST = f"https://{HOST}/aktive-annonser/"
LINK = re.compile(r'<a href="(/Annonse/\?wid=(\d+))">(.*?)</a>', re.S)
MONTHS = {m: i for i, m in enumerate(("januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september",
                                      "oktober", "november", "desember"), 1)}
COUNTRIES = {"norway": "NO", "norge": "NO", "iceland": "IS", "sweden": "SE", "denmark": "DK", "finland": "FI"}
PREMISES, LOCUM = "Ledige lokaler", "Vikariat i privat praksis"
TOOL = "Legejobber API"       # the `hiringOrganization` of a locum request: not an employer
MAX_AGE = 60
OSLO = datetime.timezone(datetime.timedelta(hours=1))      # winter time: in summer the day turns one hour late

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "country_as_written", "ledger_id", "id", "url", "title", "kind", "category", "specialities", "employer",
        "workplace", "place", "postal_code", "region", "contract", "share", "starts", "ends", "posted", "closes", "closes_as_written",
        "valid_through")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[legejobber] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "nb-NO,nb;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    """One line of text; an e-mail or a Norwegian phone number is replaced, whoever typed it there."""
    s = htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))
    s = htmlmod.unescape(s)           # the JSON-LD escapes its own entities: «Tr&#248;ndelag»
    s = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[e-mail withheld]", s)
    s = re.sub(r"(?<!\d)(?:\+?47 ?)?(?:\d{8}|\d\d(?: \d\d){3}|\d{3} \d\d \d{3})(?!\d)", "[telephone withheld]", s)
    s = re.sub(r"\s+", " ", s).strip()
    return None if s in ("", "Ikke oppgitt") else s          # «not stated»


def a_date(s):
    """«2026-12-31» or «31. desember 2026»; None for «Snarest»."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s or "")
    n = re.match(r"(\d{1,2})\.\s*([a-z]+)\s+(\d{4})$", s or "")
    try:
        if m:
            return datetime.date(*map(int, m.groups()))
        return datetime.date(int(n[3]), MONTHS.get(n[2], 0), int(n[1])) if n else None
    except ValueError:
        return None


def overview(page):
    """The facts under the title: {«Søknadsfrist»: «31. januar 2027», «Stillingstype»: …}."""
    block = re.search(r'<ul class="list-overview">(.*?)</ul>', page, re.S)
    return {text(k): text(v) for k, v in re.findall(r"<span>(.*?)</span><br />(.*?)</li>", block[1] if block else "", re.S)}


def card(page, title):
    """The content of one side card, by its title. The contact card is never asked for."""
    m = re.search(r'card--info__title">' + re.escape(title) + r'</h5>\s*<div class="card--info__content">(.*?)</div>', page, re.S)
    return m[1] if m else ""


def record(wid, url, page, jp, facts, category):
    address = one(one(jp.get("jobLocation")).get("address"))
    abroad = label(address.get("addressCountry"))
    lines = [text(x) for x in card(page, "Arbeidssted").split("<br />")]
    street = text(address.get("streetAddress"))
    first = lines[0] if len([x for x in lines if x]) > 1 and lines[0] != street else None
    employer = text(label(jp.get("hiringOrganization")))
    closes = a_date(facts.get("Søknadsfrist"))
    iso = lambda d: d.isoformat() if d else None
    rec = {"source": "legejobber", "country": COUNTRIES.get((abroad or "").lower()), "country_as_written": abroad,
           "ledger_id": f"legejobber:{wid}", "id": wid, "url": url, "title": text(jp.get("title")),
           "kind": "locum" if category == LOCUM else "job", "category": category,
           "specialities": text((re.search(r'<div class="specialities">(.*?)</div>', page, re.S) or ["", ""])[1]),
           "employer": None if employer == TOOL else employer, "workplace": first, "place": text(address.get("addressLocality")),
           "postal_code": text(address.get("postalCode")), "region": text(address.get("addressRegion")),
           "contract": facts.get("Stillingstype"), "share": facts.get("Stillingsprosent"), "starts": iso(a_date(facts.get("Start"))),
           "ends": iso(a_date(facts.get("Slutt"))), "posted": iso(a_date(jp.get("datePosted"))), "closes": iso(closes),
           "closes_as_written": facts.get("Søknadsfrist"), "valid_through": iso(a_date(jp.get("validThrough")))}
    return declare({k: rec.get(k) for k in KEEP})


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(OSLO).date()
    code, home = get(LIST)
    listed = {wid: (path, text(t)) for path, wid, t in LINK.findall(home)} if code == 200 else {}
    if not listed:
        die(f"{LIST}: HTTP {code}, no advert — a misreading, not an empty board.", EXIT_PARTIAL)
    missed = len(set(re.findall(r"wid=(\d+)", home)) - set(listed))
    opened = emitted = locums = premises = expired = ended = old = abroad = renamed = 0
    unread = []
    for wid, (path, title) in listed.items():
        if a.limit and emitted >= a.limit:
            break
        url = f"https://{HOST}{path}"
        code, page = get(url)
        opened += 1
        jp = next(iter(postings(page) if code == 200 else []), None)
        facts, category = overview(page), text(card(page, "Stillingskategori"))
        if not jp or not text(jp.get("title")) or not re.search(rf'<link href="[^"]*\?wid={wid}" rel="canonical"', page) or not facts.get("Søknadsfrist"):
            unread.append(url)
            note(f"{url}: HTTP {code}, not the page of this advert, or no JobPosting or deadline — not read, named here")
            continue
        if category == PREMISES:
            premises += 1
            continue
        rec = record(wid, url, page, jp, facts, category)
        iso = today.isoformat()
        if rec["closes"] and rec["closes"] < iso:
            expired += 1
            continue
        if rec["kind"] == "locum" and rec["ends"] and rec["ends"] < iso:
            ended += 1
            continue
        if not rec["closes"] and not (rec["posted"] and (today - a_date(rec["posted"])).days <= a.max_age):
            old += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
        locums += rec["kind"] == "locum"
        abroad += rec["country"] != "NO"
        renamed += rec["title"] != title
    left = len(listed) - opened
    note(f"the active list links {len(listed)} advert(s) and states no total: {opened} opened" + (f", {left} not opened (--limit)" if left else "")
         + f". **{emitted} emitted ({emitted - locums} job(s), {locums} locum request(s)) + {premises} offer(s) of premises + {expired} past the "
         f"deadline + {ended} locum(s) already over + {old} «Snarest» older than {a.max_age} days + {len(unread)} unread = {opened} opened.** "
         f"{abroad} emitted are not in Norway; {renamed} have another title on the list."
         + (f" {missed} link(s) of the list do not read." if missed else ""))
    if unread or missed:
        sys.exit(EXIT_PARTIAL)
    if not emitted:
        sys.exit(EXIT_BROKEN)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("at least 1")
    return n


def main(argv=None):
    p = argparse.ArgumentParser(description="Legejobber (Norway): every advert of the active list, each opened once.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the active list, 2 s apart (222 adverts on 2026-12-10, about ten minutes)")
    s_.add_argument("--max-age", type=positive, default=MAX_AGE, help="days, for an advert whose deadline is «Snarest» (60 by default)")
    s_.add_argument("--limit", type=positive)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
