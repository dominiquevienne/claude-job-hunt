#!/usr/bin/env python3
"""Jobs.se (`jobs.se`, Sweden): the whole list `/lediga-jobb`, page by page with the `?page=N` it
writes, each advert from its card; on request, the adverts themselves for their source and deadline.

  jobs_se.py list [--max-age 60] [--details N] [--pages N] [--limit N]

THE RULES (#2026): `*` allows the list, its pager and the adverts, and refuses `/api/`, `/profile`,
`/*?q=`, `/*?ort=` and `/*?lan=`. Every URL is guarded with `agents=("claude-user",)`, and the gate
then refuses every shape but `/lediga-jobb`, `/lediga-jobb?page=N` and `/jobb/<slug>` of its own:
no search filter, and never the tenders' section `/upphandlingar`.

THE ROUTE

`/lediga-jobb` states «16497 annonser» (2026-12-10 07:53Z), shows 20 cards a page and writes its
last page in the pager (825). The walk reads to the last page the pages name, about 30 minutes at
2 s. It came out newest first on 2026-12-10, with no exception in 16 497 cards; the site does not
promise that order, so the walk never stops on an old card. `--pages N` is the user's own stop.

THE WINDOW. The card gives the day the advert was published and no deadline, and more than half
the list is months old. Adverts older than `--max-age` days (60) are counted and not emitted;
`--max-age 0` emits them all.

`--details N` opens the first N adverts the run would emit, 2 s each, and adds four fields. The whole
board that way is about nine hours, so **a plain `list` opens none, and its records then carry no `same_as`:
it is unread, not denied.**
- `aggregated_from`: the host the advert's own apply button names. Jobs.se relays other sites;
  that link is never opened.
- `same_as`: ONLY from an id written in that link — `platsbanken:<id>` for
  `arbetsformedlingen.se/platsbanken/annonser/<id>`, `varbi:<tenant host>:<jobID>` for a Varbi
  tenant, the forms `platsbanken.py` and `varbi.py` write. Never from a title.
- `closes`: the advert's `validThrough`. A passed one sets the advert aside. **The site writes one
  same day, 2027-01-17, on old adverts of different employers** (7 of 8 opened from 2025 and
  2026-02, on 2026-12-10): a filler by its look, kept as written; the run prints the commonest day.
- `advert_place`: the place the advert's JSON-LD gives. **Where the card says only «Sverige», it often
  says «Vara»**, a municipality whose name is also the Swedish for «to be». Counted and printed,
  never corrected, never used to decide anything. `place` stays what the card shows.

NEVER EMITTED: the description, which carries recruiters' names and telephones (#75). A telephone or
an e-mail written in a title is withheld and declared (`contacts_withheld`), and taken out of the
address too, which repeats the title: the site finds the advert by the 13 hex digits that end it.
Scholarships, on a title that says «stipendium», are counted apart.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

import _ldjson
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld
from _withheld import is_date, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobs.se"
BASE = f"https://{HOST}"
LIST = "/lediga-jobb"
OURS = re.compile(r"/lediga-jobb(?:\?page=\d+)?|/jobb/[^/?]+")
MAX_AGE = 60
EMPLOYMENT = ("Heltid", "Deltid", "Praktik", "Säsong")   # the four values of the list's own filter

STATED = re.compile(r'data-bind="results-count">\s*([\d\s ]+?)\s*annonser')
CARD = re.compile(r'<article class="row">(.*?)</article>', re.S)
TITLE = re.compile(r'<h3><a href="(?:https://jobs\.se)?(/[^"]+)">(.*?)</a></h3>', re.S)
JOB = re.compile(r"/jobb/[^/?]*-([0-9a-f]{13})")
EMPLOYER = re.compile(r'<div class="co">(.*?)</div>', re.S)
META = re.compile(r'<div class="meta">(.*?)</div>', re.S)
SPAN = re.compile(r"<span>(.*?)</span>", re.S)
POSTED = re.compile(r'<span class="age">\s*(\d{4}-\d{2}-\d{2})\s*</span>')
PAGER = re.compile(r'href="(?:https://jobs\.se)?/lediga-jobb\?page=(\d+)"')
GRANT = re.compile(r"stipendi(?:um|er|et)\b", re.I)       # not «stipendiehandläggare», a post
MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# neither the middle of «2026-03-30-2027-03-31» nor of «20 000 - 40 000»
PHONE = _withheld.phone(r"(?<!\d-)(?:\+46|0046|0[1-9])[\d\s()/\-]{6,}\d")
EMPTY = "Inga annonser matchar"
APPLY = re.compile(r'<a class="btn[^"]*"[^>]*href="([^"]+)"[^>]*>\s*Ansök')
AF = re.compile(r"https?://(?:www\.)?arbetsformedlingen\.se/platsbanken/annonser/(\d+)(?:[/?#].*)?")
VARBI = re.compile(r"https?://((?!www\.)[a-z0-9-]+\.varbi\.com)/(?:[^?#]*/)?jobID:(\d+)(?:[/?#].*)?", re.I)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop). The two
# `withheld` keys exist only where a title held a contact. The last four exist only on an advert `--details` opened, and `same_as` only where the link writes an id.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "employment", "category", "posted",
        "contacts_withheld", "withheld_fields", "closes", "advert_place", "aggregated_from", "same_as")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs_se] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST or not OURS.fullmatch(full_path(parts)):
        die(f"{url}: not the list, its pager or an advert — never asked", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(status, page); status 0 when the connection failed, so that one lost page is named and
    does not lose the walk."""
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
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def day(s):
    try:
        return datetime.date(*map(int, s[:10].split("-")))
    except (TypeError, ValueError):
        return None


def scrub(s):
    s = MAIL.sub("[e-mail withheld]", s)
    return PHONE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)


def country(place):
    """SE where the card says «Sverige» or a Swedish county («… län»); otherwise not established."""
    return "SE" if place and (place == "Sverige" or place.endswith(" län")) else None


def cards(page):
    """(records, tenders, misread): a card that links `/upphandling…` is a tender; one that links
    anything else than an advert, or has no title, is misread. Both are counted, neither emitted."""
    out, tenders, misread = [], 0, 0
    for block in CARD.findall(page):
        t = TITLE.search(block)
        if t and t.group(1).startswith("/upphandling"):
            tenders += 1
            continue
        j = JOB.fullmatch(t.group(1)) if t else None
        if not j or not text(t.group(2)):
            misread += 1
            continue
        e, m, p = EMPLOYER.search(block), META.search(block), POSTED.search(block)
        spans = [text(s) for s in SPAN.findall(m.group(1))] if m else []
        place, rest = (spans[0] if spans else "") or None, [s for s in spans[1:] if s]
        posted = day(p.group(1)) if p else None
        title, path = scrub(text(t.group(2))), t.group(1)
        took = taken(title)
        if took:                                           # the slug repeats the title: the id alone finds the advert
            path = f"/jobb/{slug(title)}-{j.group(1)}"
        out.append({"source": "jobs_se", "country": country(place), "ledger_id": f"jobs_se:{j.group(1)}", "id": j.group(1),
                    "url": BASE + path, "title": title, "employer": (text(e.group(1)) if e else "") or None,
                    "place": place, "employment": next((s for s in rest if s in EMPLOYMENT), None),
                    "category": next((s for s in rest if s not in EMPLOYMENT), None),
                    "posted": posted.isoformat() if posted else None})
        if withheld_a_contact(took):
            out[-1].update(contacts_withheld=True, withheld_fields=took)
    return out, tenders, misread


def slug(title):
    """The title's words as the site's slugs write them, without what was withheld."""
    s = unicodedata.normalize("NFKD", re.sub(r"\[[^\]]* withheld\]", " ", title).lower())
    return re.sub(r"[^a-z0-9]+", "-", s.encode("ascii", "ignore").decode()).strip("-") or "annons"


def same_as(link):
    m = AF.fullmatch(link)
    if m:
        return f"platsbanken:{m.group(1)}"
    m = VARBI.fullmatch(link)
    return f"varbi:{m.group(1).lower()}:{m.group(2)}" if m else None


def details(page):
    """The four fields of an opened advert, or None when the page holds no JobPosting (misread)."""
    posts = _ldjson.postings(page)
    if not posts:
        return None
    loc = _ldjson.one(posts[0].get("jobLocation")) or {}
    adr = _ldjson.one(loc.get("address")) or {}
    closes, a = day(posts[0].get("validThrough")), APPLY.search(page)
    link = htmlmod.unescape(a.group(1)).strip() if a else ""
    out = {"closes": closes.isoformat() if closes else None,
           "advert_place": ", ".join(p for p in (adr.get("addressLocality"), adr.get("addressRegion")) if p) or None,
           "aggregated_from": re.sub(r"^www\.", "", urllib.parse.urlsplit(link).netloc.lower()) or None}
    same = same_as(link)
    if same:
        out["same_as"] = same
    return out


def is_vara(place):
    return bool(place) and place.split(",")[0].strip() == "Vara"


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age) if a.max_age else None
    c, sources, closing, hosts = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    seen, unread, stop, first, stated, last, n = set(), [], None, None, None, 1, 1
    streak, turned = 0, False
    while n <= last and not stop:
        url = BASE + LIST + ("" if n == 1 else f"?page={n}")
        code, page = get(url)
        got, tenders, misread = cards(page) if code == 200 else ([], 0, 0)
        if code == 200 and not got and not tenders and not misread and EMPTY in page and n > 1:
            break                                          # the list shrank under the walk: its own words
        if not got and not tenders:
            if n == 1:
                die(f"{url}: HTTP {code}, no card read — the site refuses or the markup changed; not an empty board.", EXIT_PARTIAL)
            unread.append(n)
            streak += 1
            note(f"{url}: HTTP {code}, no card — not read, named here")
            if streak == 3 or code in (401, 403, 429):
                stop = f"the site stopped answering at page {n}"
            n += 1
            continue
        streak = 0
        c["pages"] += 1
        c["tenders"] += tenders
        c["misread"] += misread
        s = STATED.search(page)
        if s:
            stated = int(re.sub(r"\D", "", s.group(1)))
            first = stated if first is None else first
        last = max([n] + [int(x) for x in PAGER.findall(page)])
        for rec in got:
            if rec["id"] in seen:
                c["repeats"] += 1
                continue
            seen.add(rec["id"])
            if GRANT.search(rec["title"]):
                c["grants"] += 1
                continue
            if rec["posted"] is None:
                c["undated"] += 1
            elif cut and day(rec["posted"]) < cut:
                c["old"] += 1
                continue
            if c["opened"] + c["unopened"] < (a.details or 0) and not turned:
                code, advert = get(rec["url"])
                more = details(advert) if code == 200 else None
                if more is None:
                    c["unopened"] += 1
                    turned = code in (401, 403, 429)       # the site refuses adverts: no other is asked
                    note(f"{rec['url']}: HTTP {code}, no JobPosting — advert not read; emitted from its card")
                else:
                    c["opened"] += 1
                    rec.update(more)
                    origin = rec.get("same_as", "").split(":")[0] or rec["aggregated_from"] or "no apply link"
                    sources[origin if origin in ("platsbanken", "varbi", "linkedin.com", "no apply link") else "other"] += 1
                    hosts[rec["aggregated_from"]] += 1
                    closing[rec["closes"]] += 1
                    c["advert_vara"] += is_vara(rec["advert_place"])
                    if rec["closes"] and day(rec["closes"]) < today:
                        c["closed"] += 1
                        continue
            c["withheld"] += "contacts_withheld" in rec
            c["vara"] += is_vara(rec["place"])
            c["sverige"] += rec["place"] == "Sverige"
            c["no_country"] += rec["country"] is None
            c["no_employer"] += rec["employer"] is None
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            c["emitted"] += 1
            if a.limit and c["emitted"] >= a.limit:
                stop = f"--limit {a.limit}"
                break
        if not stop and a.pages and n >= a.pages and n < last:
            stop = f"--pages {a.pages}"
        n += 1

    note(f"the site states {first if first is not None else 'no total'} annonser"
         + (f" ({stated} by the last page read)" if stated != first else "")
         + f"; {c['pages']} page(s) of {last} read, {len(unread)} unread{' (' + ', '.join(map(str, unread[:20])) + ')' if unread else ''}"
         + (f"; STOPPED by {stop}, the rest was not read" if stop else "")
         + f". Read {len(seen)} distinct adverts ({c['repeats']} repeats inside the walk); **{c['emitted']} emitted**; set aside: "
         + (f"{c['old']} published before {cut} (--max-age {a.max_age})" if cut else "none for age (--max-age 0)")
         + f", {c['closed']} closed by their own deadline, {c['tenders']} tender(s), {c['grants']} scholarship(s), {c['misread']} card(s) misread. "
         f"Of the emitted: {c['undated']} undated, {c['no_country']} with no country established, {c['no_employer']} with no employer, "
         f"{c['sverige']} whose place is only «Sverige», {c['vara']} whose card says «Vara», {c['withheld']} with a contact withheld from the title.")
    if c["opened"] or c["unopened"]:
        top, times = next(((d, k) for d, k in closing.most_common() if d), (None, 0))
        note(f"a SAMPLE: the first {c['opened'] + c['unopened']} adverts in the window were opened, {c['unopened']} of them unread. "
             f"same_as Platsbanken {sources['platsbanken']} · Varbi {sources['varbi']} · no same_as: LinkedIn {sources['linkedin.com']}, "
             f"other {sources['other']}, no apply link {sources['no apply link']}. JSON-LD place «Vara» (suspect, kept as written) "
             f"{c['advert_vara']}. No deadline on {closing[None]}" + (f"; commonest deadline {top}, on {times}" if times > 1 else "")
             + ("; STOPPED opening, the site refused one" if turned else "")
             + ". Apply hosts: " + ", ".join(f"{h} {k}" for h, k in hosts.most_common(8)) + ".")
    if c["emitted"] > c["opened"]:
        note(f"{'no advert was' if not c['opened'] else 'the other adverts were not'} opened: those records carry no source, no deadline "
             "and no `same_as` — unread, not denied. Jobs.se relays Platsbanken, LinkedIn and others; `--details N` reads N of them.")
    if first is not None and not stop and len(seen) + c["tenders"] + c["misread"] != first:
        note(f"{len(seen)} read against {first} stated: {first - len(seen) - c['tenders'] - c['misread']:+d} not met. "
             "The list moves while it is walked" + ("; the unread pages above count too." if unread else "; no page was left unread."))
    if unread or c["unopened"] or c["misread"]:
        sys.exit(EXIT_PARTIAL)
    if not seen:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs.se: the whole list /lediga-jobb from its cards; --details opens adverts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the list to its last page")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help="days since publication; 0 for no window (default 60)")
    s_.add_argument("--details", type=int, default=0, metavar="N", help="open the first N adverts for source, same_as and deadline")
    s_.add_argument("--pages", type=int, help="stop after N list pages")
    s_.add_argument("--limit", type=int, help="stop after N emitted adverts")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
