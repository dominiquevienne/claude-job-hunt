#!/usr/bin/env python3
"""Akademikernes Jobbank (`jobbank.dk`) and SOSU.nu (`sosu.nu`), Denmark: ONE operator, one script,
the public list of each, every page of it.

  jobbank_dk.py list [--board jobbank|sosu] [--pages N] [--limit N] [--max-age 60] [--with-trainees]

ONE OPERATOR, ESTABLISHED 2026-12-10: both hosts serve the same `robots.txt` to the byte («robots.txt for
jobbankerne»), the same terms page signed Move On Career ApS, the same `/sitemap/xml/jobs/` and the same
advert numbers: an id the two share opens the same advert on both (title, employer and dates alike).

THE RULES: `*` refuses `/profil/`, `/ajax/`, `/link/`, `/redirect/`, `/job-arkiv/`… and allows `/job/`;
no `Crawl-delay`. The terms (read 2026-12-10, quoted on the cards) say nothing on automated access. 2 s
between requests are ours.

THE ROUTE: the list and the pager it writes: `/job?&page=N` (20 a page) on jobbank, `/job/?page=N` (50)
on sosu. The number the first page states is printed beside what was read, and the board's own sitemap,
read last, names the ids the walk did not meet. The order of the list moves while it is read (47 adverts
came twice and 47 others never, on 2026-12-10): when some are missing, the pages the repeats span are read
once more, and what is still missing is printed.

WHAT IS SET ASIDE, ON THE SITE'S OWN CATEGORY
- jobbank writes each card's types («Fuldtidsjob, Ph.d. & Postdoc hos …»). A card whose types are ALL
  among Studieprojekt/speciale (a thesis or study project) and Iværksætterprojekt (a start-up project) is
  a career post, not a vacancy. One whose types are all among those and Praktikplads (a placement for a
  student) is a trainee place. A card that also carries a job type is a job and is emitted.
- «Event» is NOT set aside: the 4 cards typed so on 2026-12-10 were all posts (an event coordinator, a
  customer success manager…), the employer having picked the word. They are emitted and counted.
- sosu has no type on the card but has the filter «Kun elevpladser» (`?kategori=2`): its ids are the
  trainee places (apprenticeships of the care schools). `--with-trainees` emits both kinds, with `trainee`.
- A card the site ends with «(ulønnet)» is an unpaid post: emitted, `unpaid: true`, counted.
- Ph.D. places are jobs: emitted, `phd: true`, counted. So are graduate programmes.

THE DATES: «Opdateret» is the operator's date of the last update, emitted as `updated`; the list does not
give the day of creation. The deadline is «Frist: 31.12.2026», «Frist om 3 dage!», «Frist i dag!», or
«snarest muligt» / «hurtigst muligt» (as soon as possible), which is no date. **The advert page's
`validThrough` is then the day of reading plus 30** (an advert of 2021 read on 2026-12-10 said
2027-01-09): it is a made-up date, and is not used. Such adverts fall under `--max-age`, on `updated`.

THE SAME ADVERT ON BOTH BOARDS is emitted by both, with `same_as` naming the other board's id, read from
the other board's sitemap. Never dropped. Never sum the two boards.

THE COUNTRY comes from the places of the card: a Danish region is DK, «Udlandet (Sverige)» SE, «Udlandet
(Norge)» NO. «Udlandet (øvrige)» (elsewhere abroad), «Grønland & Færøerne», «Øresundsregionen» alone,
or two countries at once, establish none: `country` is null, and counted. So does a card that cuts its
list («Fyn +5 andre»): the five others are not named; `places_more` is then 5.

The card's summary is never emitted; a telephone or an e-mail in a title is withheld and said.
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
from _open import Open, add_max_age, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import locs
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _withheld import withheld_a_contact

BOARDS = {
    "jobbank": {"host": "jobbank.dk", "source": "jobbank_dk", "pager": "/job?&page={n}", "other": "sosu"},
    "sosu": {"host": "sosu.nu", "source": "sosu_nu", "pager": "/job/?page={n}", "other": "jobbank",
             "trainees": "/job/?kategori=2"},
}
LIST = "/job/"
SITEMAP = "/sitemap/xml/jobs/"

CAREER = frozenset({"Studieprojekt/speciale", "Iværksætterprojekt"})
TRAINEE = frozenset({"Praktikplads"})
PHD = "Ph.d. & Postdoc"
DANISH = frozenset({"Storkøbenhavn", "Nordsjælland", "Østsjælland", "Vestsjælland", "Sydsjælland & Øer", "Fyn",
                    "Sønderjylland", "Sydvestjylland (Esbjerg)", "Vestjylland", "Sydøstjylland", "Midtjylland",
                    "Østjylland (Aarhus)", "Nordjylland", "Bornholm"})
COUNTRY = dict({p: "DK" for p in DANISH}, **{"Udlandet (Sverige)": "SE", "Udlandet (Norge)": "NO"})
NEUTRAL = frozenset({"Øresundsregionen"})     # Danish and Swedish: it establishes no country of its own
ABROAD = frozenset({"Udlandet (øvrige)", "Grønland & Færøerne"})
PLACES = frozenset(COUNTRY) | NEUTRAL | ABROAD

DMY = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})")
ASAP = re.compile(r"(?:snarest|hurtigst) muligt|løbende", re.I)     # «as soon as possible», «running»
IN_DAYS = re.compile(r"frist om (\d+) dage?\b", re.I)
TODAY_IS_LAST = re.compile(r"frist i dag", re.I)
TEASER = re.compile(r"^(?:(.*?)\s+)?(hos|via)\s+(.*)$", re.S)
MORE = re.compile(r"\s*\+(\d+) andre$")       # «Fyn +5 andre»: five more places the card does not name
UNPAID = re.compile(r"\s*\(ulønnet\)$")           # «Østjylland (Aarhus) (ulønnet)»: the post is not paid
AGENCY = "vikarbureau / rekrutteringsvirksomhed"

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Danish numbers are eight digits, whole or in the usual groups, with or without +45; any other country's is written
# with «+» or from its 0. A reference («8001-03-01-i-4», «MultiMAM-101309938», both served on 2026-12-10) is neither.
PHONE_RE = _withheld.phone(r"(?:(?:\+?45[\s.\-]?)?(?:\d{8}|\d{2}(?:[\s.\-]\d{2}){3}|\d{4}[\s.\-]\d{4}|\d{2} \d{3} \d{3}|\d{3} \d{2} \d{3})|\(?0\d(?:[\s().\-]?\d){6,10}|\+\d[\d\s().\-]{7,}\d)")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "through_agency", "places", "places_more", "types", "unpaid",
        "phd", "trainee", "remote", "updated", "closes", "same_as", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobbank_dk] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc not in {b["host"] for b in BOARDS.values()}:
        die(f"{url}: not one of this script's two hosts", EXIT_REFUSED)
    return a


_PACES = {b["host"]: Pace(b["host"], own=2.0) for b in BOARDS.values()}


def fetch(url):
    """(code, body); code 0 when the network gave no answer."""
    gate(url)
    _PACES[urllib.parse.urlsplit(url).netloc].wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "da,en;q=0.8",
                                                         "Accept-Encoding": "gzip"})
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


def scrub(s):
    """Contacts out of a title, and the names of what left."""
    took = []
    out = MAIL_RE.sub("[e-mail withheld]", s or "")
    if out != (s or ""):
        took.append("title:e-mail")
    cut = PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", out)
    if cut != out:
        took.append("title:telephone")
    return cut or None, took


def dmy(s):
    m = DMY.search(s or "")
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat() if m else None
    except ValueError:
        return None


def deadline(s, today):
    """(ISO date or None, readable?) from what the card writes after the bell."""
    if dmy(s):
        return dmy(s), True
    if TODAY_IS_LAST.search(s):
        return today.isoformat(), True
    m = IN_DAYS.search(s)
    if m:
        return (today + datetime.timedelta(days=int(m.group(1)))).isoformat(), True
    return None, bool(ASAP.search(s))


def split_places(s):
    """(the places the card names, how many more it says it does not name)."""
    s = (s or "").strip()
    m = MORE.search(s)
    return [p.strip() for p in (s[:m.start()] if m else s).split(",") if p.strip()], int(m.group(1)) if m else 0


def country(places, more=0):
    """The one country the places establish, else None."""
    if more or any(p in ABROAD or p not in PLACES for p in places):
        return None
    got = {COUNTRY[p] for p in places if p in COUNTRY}
    return got.pop() if len(got) == 1 else None


def teaser(s, company):
    """(types, through an agency?, employer, the places as written) from «Fuldtidsjob, Vikariat hos X, Fyn»."""
    m = TEASER.match(s)
    if not m:
        return None
    types = [t.strip() for t in (m.group(1) or "").split(",") if t.strip()]
    rest = m.group(3).strip()
    if company and rest.startswith(company):
        places = rest[len(company):]
    else:                                   # the name is not the logo's: the places are the known tail
        parts = rest.split(", ")
        k = len(parts)
        while k > 1 and MORE.sub("", parts[k - 1]).strip() in PLACES:
            k -= 1
        company, places = ", ".join(parts[:k]).strip(), ", ".join(parts[k:])
    return types, m.group(2) == "via", company, places.lstrip(" ,")


def grab(pattern, block):
    m = re.search(pattern, block, re.S)
    return m.group(1) if m else ""


def cards_jobbank(page, today):
    blocks = re.split(r'<div class="job-item-container\b', page)[1:]
    out = []
    for b in blocks:
        link = re.search(r'<a href="(/job/(\d+)/[^"]*)">\s*<div class="job-header">(.*?)</div>', b, re.S)
        line = re.search(r'<div class="job-teaser">(.*?)</div>', b, re.S)
        if not link or not line:
            continue
        head, _, more = line.group(1).partition("<span")
        head, unpaid = UNPAID.subn("", text(head))
        got = teaser(head, text(grab(r'alt="([^"]*?) - logo"', b)))
        if not got:
            continue
        types, agency, employer, places = got
        when = text(grab(r'<span class="job-date-application">(.*?)</span>', b))
        closes, readable = deadline(when, today)
        places, more_places = split_places(places)
        out.append({"id": link.group(2), "path": link.group(1), "title": text(link.group(3)), "employer": employer or None,
                    "through_agency": agency, "places": places, "places_more": more_places, "types": types, "unpaid": bool(unpaid), "remote": text(more.partition(">")[2]).strip("() ") or None,
                    "updated": dmy(text(grab(r'<span class="job-date-updated">(.*?)</span>', b))),
                    "closes": closes, "_deadline": when if not readable else None})
    return out, len(blocks)


def cards_sosu(page, today):
    blocks = re.split(r'<a class="job-item-container\b', page)[1:]
    out = []
    for b in blocks:
        link = re.search(r'href="(/job/(\d+)/[^"]*)"', b)
        title = grab(r'<h3 class="job-item-header">(.*?)</h3>', b)
        info = grab(r'<h4 class="job-item-info">(.*?)</h4>', b)
        foot = text(grab(r'<div class="job-item-footer">(.*?)</div>', b))
        if not link or not title:
            continue
        upd, _, end = foot.partition("ansøgningsfrist")
        closes, readable = deadline("frist" + end, today)
        places, more_places = split_places(text(grab(r'<div class="job-item-categories">(.*?)</div>', b)))
        out.append({"id": link.group(2), "path": link.group(1), "title": text(title), "employer": text(info) or None,
                    "through_agency": AGENCY in info, "types": None, "unpaid": None, "remote": None,
                    "places": places, "places_more": more_places,
                    "updated": dmy(upd), "closes": closes, "_deadline": foot if not readable else None})
    return out, len(blocks)


CARDS = {"jobbank": cards_jobbank, "sosu": cards_sosu}
STATED = {"jobbank": re.compile(r'<h1 class="page-title">\s*([\d.]+)\s'), "sosu": re.compile(r'id="jobTotal">\s*([\d.]+)\s*<')}
PAGER = re.compile(r'href="(?:https://jobbank\.dk)?/job/?\?[^"]*?\bpage=(\d+)"')


def stated(page, board):
    m = STATED[board].search(page)
    return int(m.group(1).replace(".", "")) if m else None


def last_page(page):
    return max([1] + [int(n) for n in PAGER.findall(page)])


def ids_of(body):
    return {m.group(1) for m in (re.search(r"/job/(\d+)/", u) for u in locs(body)) if m}


def trainee_ids(b, get, today):
    """The ids under «Kun elevpladser», and the pages of it that could not be read."""
    base, ids, unread, n, last = f"https://{b['host']}{b['trainees']}", set(), [], 1, 1
    while n <= last:
        url = base if n == 1 else f"{base}&page={n}"
        code, page = get(url)
        got, _ = cards_sosu(page, today)
        if code != 200 or not got:
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — the trainee places of this page are not known")
        else:
            ids |= {c["id"] for c in got}
            last = max(last, last_page(page))
        n += 1
    return ids, unread


def record(card, b, other, shared, is_trainee):
    title, took = scrub(card["title"])
    types = card["types"]
    rec = {"source": b["source"], "country": country(card["places"], card["places_more"]), "ledger_id": f"{b['source']}:{card['id']}", "id": card["id"],
           "url": f"https://{b['host']}{card['path']}", "title": title, "employer": card["employer"],
           "through_agency": card["through_agency"], "places": card["places"], "places_more": card["places_more"], "types": types, "unpaid": card["unpaid"],
           "phd": PHD in types if types is not None else None, "trainee": is_trainee, "remote": card["remote"],
           "updated": card["updated"], "closes": card["closes"],
           "same_as": f"{other['source']}:{card['id']}" if card["id"] in shared else None, "withheld_fields": took or None}
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or today_utc()
    b, other = BOARDS[a.board], BOARDS[BOARDS[a.board]["other"]]
    base, unread = f"https://{b['host']}", []
    trainees = set()
    if "trainees" in b:
        trainees, unread = trainee_ids(b, get, today)
    code, body = get(f"https://{other['host']}{SITEMAP}")
    theirs = ids_of(body) if code == 200 else set()
    if not theirs:
        unread.append(f"https://{other['host']}{SITEMAP}")
        note(f"{unread[-1]}: HTTP {code}, no advert number — `same_as` cannot be set on this run")

    o = Open(today, max_age=a.max_age)
    n = dict.fromkeys(("emitted", "repeat", "late", "career", "trainee", "phd", "graduate", "shared", "event", "unpaid", "nowhere", "misread", "limit", "deadline"), 0)
    total, pages, asked_again, refused, own, first = None, 0, set(), None, None, {}
    last, queue, shuffled, second = 1, [1], set(), None
    while queue or second is None:
        if not queue:                       # the walk is over: what does the board's own sitemap name that it did not meet?
            second = 0
            if a.pages:
                break
            code, body = get(base + SITEMAP)
            own = ids_of(body) if code == 200 else set()
            if not own:
                unread.append(base + SITEMAP)
            elif own - set(first):          # the adverts that slipped did so where others came back: those pages, once more
                queue, second = sorted(shuffled), len(shuffled)
            continue
        k = queue.pop(0)
        url = base + (LIST if k == 1 else b["pager"].format(n=k))
        code, page = get(url)
        got, blocks = CARDS[a.board](page, today) if code == 200 else ([], 0)
        if k == 1:
            if not got:
                die(f"{url}: HTTP {code}, no advert read — {'the markup changed; a misreading, not an empty board' if code == 200 else 'the list is not served'}.",
                    EXIT_PARTIAL)
            total = stated(page, a.board)
        if not got:
            if code in (401, 403, 429):     # a refusal is not asked twice, nor the pages behind it
                refused = f"page {k}: HTTP {code}"
                unread += [url] + [base + b["pager"].format(n=j) for j in queue if j != k]
                break
            if k in asked_again:
                unread.append(url)
                note(f"{url}: HTTP {code}, no advert, asked twice — not read")
            else:
                asked_again.add(k)
                queue.append(k)
            continue
        pages += second is None
        n["misread"] += blocks - len(got)
        named = last_page(page)
        if a.pages:
            named = min(named, a.pages)
        if named > last:
            queue += range(last + 1, named + 1)
            last = named
        for c in got:
            if c["id"] in first:
                if second is None:
                    n["repeat"] += 1
                    shuffled.update(range(min(first[c["id"]], k), max(first[c["id"]], k) + 1))
                continue
            first[c["id"]] = k
            n["late"] += second is not None
            types = set(c["types"] or ())
            is_trainee = c["id"] in trainees or bool(types & TRAINEE and types <= CAREER | TRAINEE)
            if types and types <= CAREER:
                n["career"] += 1
                continue
            if is_trainee:
                n["trainee"] += 1
                if not a.with_trainees:
                    continue
            if c["_deadline"] is not None:
                n["deadline"] += 1
            if not o.keep(c["closes"], c["updated"]):
                continue
            if a.limit and n["emitted"] >= a.limit:
                n["limit"] += 1
                continue
            rec = record(c, b, other, theirs, is_trainee)
            print(json.dumps({key: rec.get(key) for key in KEEP}, ensure_ascii=False))
            n["emitted"] += 1
            n["phd"] += bool(rec["phd"])
            n["graduate"] += "Graduate/trainee" in types
            n["event"] += types == {"Event"}
            n["unpaid"] += bool(rec["unpaid"])
            n["shared"] += bool(rec["same_as"])
            n["nowhere"] += rec["country"] is None

    missed = len(own - set(first)) if own else None
    aside = n["career"] + (0 if a.with_trainees else n["trainee"])
    line = (f"{b['host']}: {pages} page(s) of {last}{' (stopped by `--pages`)' if a.pages else ''}, {len(first)} distinct advert(s), "
            f"the list states {total if total is not None else 'no total'}; **{n['emitted']} emitted**")
    line += f" ({n['shared']} also on {other['host']}, `same_as` set; {n['nowhere']} with no country established"
    line += f"; {n['phd']} Ph.D. or postdoc places, {n['graduate']} graduate programmes, {n['event']} typed only «Event», {n['unpaid']} marked unpaid)" if a.board == "jobbank" else ")"
    line += (f"; {aside} set aside on the site's own category: {n['career']} career posts (study project, start-up project), "
             f"{0 if a.with_trainees else n['trainee']} trainee places")
    if a.with_trainees:
        line += f" ({n['trainee']} trainee places read and let through by `--with-trainees`)"
    line += f"; {o.said()}"
    if n["repeat"]:
        line += f" {n['repeat']} repeat(s) of an id inside the walk: the order moved while it was read."
    if second:
        line += f" {second} page(s) read once more around them, {n['late']} advert(s) found so."
    if n["limit"]:
        line += f" {n['limit']} open advert(s) not printed: stopped by `--limit`."
    if n["deadline"]:
        line += f" {n['deadline']} deadline(s) in a form not read, taken as none."
    if missed is not None:
        line += f" {missed} id(s) of the board's own sitemap not met on the list."
    note(line)
    if unread or n["misread"] or refused:
        note(f"PARTIAL: {len(unread)} page(s) not read{' — stopped at ' + refused if refused else ''}, {n['misread']} card(s) not read.")
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Akademikernes Jobbank and SOSU.nu (Denmark): the whole public list of one of them.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every page of one board's list")
    s.add_argument("--board", choices=sorted(BOARDS), default="jobbank", help="jobbank (jobbank.dk, default) or sosu (sosu.nu)")
    s.add_argument("--pages", type=int, help="read only the first N pages; the stop is printed")
    s.add_argument("--limit", type=int, help="print at most N adverts; the rest are counted")
    s.add_argument("--with-trainees", action="store_true", help="emit trainee places too, marked `trainee`")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
