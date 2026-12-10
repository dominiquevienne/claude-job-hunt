#!/usr/bin/env python3
"""AfriCareers (`africareers.net`, mostly Uganda, Kenya and Rwanda): the lists the site serves, then each
advert's own `JobPosting`. **«100 active positions» is one page, not the total; the sitemap lists 1 914.**

  africareers.py list [--full] [--max-age DAYS] [--limit N]

THE RULES (#2038): `robots.txt` has one `*` group. It refuses `/api/`, `/Admin`, `/Employer`, `/account`,
`/profile`, `/applications` and `/apply`, and allows the rest. It declares the sitemap. 2 s between requests.
Nothing is called but pages the site serves as HTML and the sitemap files it declares.

THE STATED NUMBER. The home page says «100 active positions» and links 100 adverts. The pages of Uganda, Kenya
and Rwanda say the same 100, each with its own adverts, and all four carry a «Load More Jobs» button. So 100 is
the size of one page. A list without that button (Tanzania 64, South Africa 13) states its whole count. The
button is script only: it writes no address, so it is never followed. The sitemap's `sitemap-jobs-N.xml` files
hold 1 914 adverts on 2026-12-10.

THE ROUTE. The default run reads the home page and every `/country/jobs-in-…` page the sitemap declares, then
each advert they link, once. This is a SAMPLE of the sitemap, and the run says so. `--full` reads every advert
of `sitemap-jobs-N.xml`, about one hour. `sitemap-legacy.xml` (the old site's addresses) is never read.

THE COUNTRY is the advert's own `addressCountry`, and nothing else: not the slug, not the list that linked it.
When the advert's title or town names another country, or when the country page that linked it is another
country's, `country_disagreement` says which, and the run names the advert. Example: a Zetech University post
says «UG» with the town «Nairobi». The stated country is emitted as written; nothing is corrected.

WHAT IS EMITTED: an advert whose `validThrough` has not passed. With no `validThrough`, only when posted at
most `--max-age` days ago (60 by default). Calls for proposals, tenders, scholarships, «seeking a job» posts
and adult adverts are counted apart. A page with no `JobPosting` is counted, never guessed. «(5 Positions)» is
the field `openings`. The description is never emitted, only its length.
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

import _withheld
from _decode import decode_body
from _ldjson import absent_reason, label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.africareers.net"
BASE = f"https://{HOST}"
HOME, SITEMAP = BASE + "/", BASE + "/sitemap.xml"
MAX_AGE = 60

NAMES = {"South Sudan": "SS", "South Africa": "ZA", "Uganda": "UG", "Kenya": "KE", "Tanzania": "TZ", "Zanzibar": "TZ",
         "Rwanda": "RW", "Burundi": "BI", "Nigeria": "NG", "Ghana": "GH", "Lesotho": "LS", "Namibia": "NA",
         "Ethiopia": "ET", "Somalia": "SO", "Somaliland": "SO", "Sudan": "SD", "Malawi": "MW", "Zambia": "ZM",
         "Zimbabwe": "ZW", "Mozambique": "MZ", "Botswana": "BW", "Cameroon": "CM", "Senegal": "SN",
         "Sierra Leone": "SL", "Liberia": "LR", "Netherlands": "NL", "United Kingdom": "GB"}
TOWNS = {"Kampala": "UG", "Entebbe": "UG", "Jinja": "UG", "Mbarara": "UG", "Gulu": "UG", "Nairobi": "KE", "Mombasa": "KE",
         "Kisumu": "KE", "Nakuru": "KE", "Kigali": "RW", "Dar es Salaam": "TZ", "Arusha": "TZ", "Dodoma": "TZ",
         "Juba": "SS", "Bujumbura": "BI", "Accra": "GH", "Lagos": "NG", "Abuja": "NG", "Maseru": "LS", "Windhoek": "NA",
         "Johannesburg": "ZA", "Pretoria": "ZA", "Cape Town": "ZA", "Durban": "ZA", "Addis Ababa": "ET",
         "Mogadishu": "SO", "Hargeisa": "SO", "Lusaka": "ZM", "Lilongwe": "MW", "Amsterdam": "NL"}
PLACES = {k.lower(): v for k, v in {**NAMES, **TOWNS}.items()}
PLACE_RE = re.compile(r"\b(" + "|".join(sorted(map(re.escape, PLACES), key=len, reverse=True)) + r")\b", re.I)

# A title in one of these classes is not a vacancy -- unless it names a role («Capture and Bid Manager»).
ROLE = re.compile(r"(?i)\b(?:officers?|managers?|assistants?|coordinators?|specialists?|leads?|directors?|associates?|analysts?|"
                  r"advis[eo]rs?|consultants?|clerks?|heads?|administrators?|executives?|interns?|accountants?|writers?)\b")
CLASSES = (
    ("tenders and calls for proposals", re.compile(
        r"(?i)\btenders?\b|\b(?:call|requests?|invitation)s?\s+(?:for|to)\s+(?:proposals?|quotations?|bids?|tenders?)\b"
        r"|\bexpressions?\s+of\s+interest\b|\bpre-?qualification\b")),
    ("scholarships", re.compile(r"(?i)\bscholarships?\b|\bbursar(?:y|ies)\b")),
    ("seeking a job", re.compile(r"(?i)\b(?:seeking|looking\s+for)\s+(?:an?\s+)?(?:jobs?|employment|work)\b")),
    ("adult adverts", re.compile(r"(?i)\b(?:escort\s+girls?|call\s+girls?|erotic|adult\s+(?:models?|entertainment))\b")),
)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d", seven=True)   # Kenya writes 7-digit numbers (#1829)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "countries", "country_disagreement", "ledger_id", "id", "url", "title", "employer", "location",
        "employment_type", "openings", "posted", "closes", "description_chars", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[africareers] {msg}", file=sys.stderr)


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
    """(HTTP code, body). A transport failure is code 0: one lost page must not lose the run."""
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


def day(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10])
    except (TypeError, ValueError):
        return None


def locs(xml):
    return [htmlmod.unescape(u.strip()) for u in re.findall(r"<loc>([^<]+)</loc>", xml or "")]


def read_list(page):
    """(advert addresses, the number the page states, whether a «Load More Jobs» button makes it a window)."""
    urls = list(dict.fromkeys(BASE + p for p in re.findall(rf'href="(?:{re.escape(BASE)})?(/jobs/[^"?#]+)"', page)))
    m = re.search(r">(\d[\d,]*)(?:<!-- -->)?\s*active positions", page)
    return [htmlmod.unescape(u) for u in urls], int(m.group(1).replace(",", "")) if m else None, "Load More Jobs" in page


def not_a_vacancy(title):
    if ROLE.search(title):
        return None
    return next((name for name, rx in CLASSES if rx.search(title)), None)


def openings(title):
    m = (re.search(r"(?i)\(\s*(\d+)\s+(?:positions?|posts?|openings?|vacanc(?:y|ies)|slots?)\s*\)", title)
         or re.match(r"(?i)\s*(\d{1,3})\s+(?:jobs|positions|posts|vacancies)\b", title))
    return int(m.group(1)) if m else None


def places_of(p):
    """The distinct (country code, town) pairs of the advert, in order; the source often writes one twice."""
    raw = p.get("jobLocation")
    out = []
    for loc in raw if isinstance(raw, list) else [raw]:
        addr = one(one(loc).get("address"))
        pair = (label(addr.get("addressCountry")), text(label(addr.get("addressLocality"))))
        if any(pair) and pair not in out:
            out.append(pair)
    return out


def disagreements(countries, title, towns, listed):
    """What the advert itself, or the country page that linked it, says against `addressCountry`."""
    out = []
    for where, s in [("title", title)] + [("town", t) for t in towns]:
        named = [(m, PLACES[m.lower()]) for m in PLACE_RE.findall(s or "")]
        if named and not any(c in countries for _, c in named):
            out += [f"{where}: {m} ({c})" for m, c in named]
    return out + [f"listed under: {c}" for c in sorted(listed) if c not in countries]


def scrub(s):
    """Contacts out of an emitted field, and the names of what left."""
    if not s:
        return s, []
    a = MAIL_RE.sub("[e-mail withheld]", s)
    b = PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", a)
    return b, ["e-mail"] * (a != s) + ["telephone"] * (b != a)


def record(url, p, listed):
    found = places_of(p)
    countries = list(dict.fromkeys(c for c, _ in found if c))
    towns = list(dict.fromkeys(t for _, t in found if t))
    took, clean = [], {}
    for k, v in (("title", text(p.get("title"))), ("employer", text(label(p.get("hiringOrganization")))),
                 ("location", ", ".join(towns) or None)):
        clean[k], t = scrub(v)
        took += t
    ident = label(p.get("identifier"), "value") or url.rsplit("/", 1)[1]
    posted, closes = day(p.get("datePosted")), day(p.get("validThrough"))
    r = {"source": "africareers", "country": countries[0] if len(countries) == 1 else None, "countries": countries,
         "country_disagreement": disagreements(countries, clean["title"], towns, listed) or None,
         "ledger_id": f"africareers:{ident}", "id": ident, "url": url, **clean,
         "employment_type": label(p.get("employmentType")), "openings": openings(clean["title"] or ""),
         "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
         "description_chars": len(text(p.get("description")) or ""), "withheld_fields": sorted(set(took))}
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def tally(counter):
    return ", ".join(f"{k} {n}" for k, n in sorted(counter.items(), key=lambda x: (-x[1], x[0]))) or "none"


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    unread, listed, stated = [], {}, []

    def read(url):
        code, body = get(url)
        if code != 200:
            unread.append(url)
            note(f"{url}: HTTP {code} — not read, named here")
            return None
        return body

    # 1. the lists: what each states against the addresses it links
    def a_list(url, country, body):
        urls, n, window = read_list(body)
        stated.append((country or "home", n, window, len(urls)))
        if n is None or n != len(urls):
            unread.append(url)
            note(f"{url}: states {'no number' if n is None else n} and links {len(urls)} advert(s) — the list does not read "
                 f"as it did; named here")
        for u in urls:
            listed.setdefault(u, set()).update([country] if country else [])

    code, home = get(HOME)
    if code != 200 or not read_list(home)[0]:
        die(f"{HOME}: HTTP {code}, no advert link — a misreading or an outage, not an empty board.", EXIT_PARTIAL)
    a_list(HOME, None, home)

    index = locs(read(SITEMAP))
    declared = []
    for u in index:
        if re.search(r"/sitemap-jobs-\d+\.xml$", u):
            declared += [x for x in locs(read(u)) if x.startswith(BASE + "/jobs/")]
    declared = list(dict.fromkeys(declared))
    if not declared:
        unread.append("sitemap-jobs-N.xml")
        note("the declared sitemap gave no advert address — the total is not established in this run")
    if not a.full:
        for u in index:
            if u.endswith("/sitemap-landings.xml"):
                for page in locs(read(u)):
                    m = re.search(r"/country/jobs-in-([a-z-]+)$", page)
                    if not m:
                        continue
                    body = read(page)
                    if body is not None:
                        name = m.group(1).replace("-", " ")
                        a_list(page, PLACES.get(name, name), body)

    # 2. the adverts, each read once
    urls = list(dict.fromkeys(list(listed) + (declared if a.full else [])))
    n, aside, per, split = collections.Counter(), collections.Counter(), collections.Counter(), []
    ids, twins = set(), collections.Counter()
    for url in urls:
        code, body = get(url)
        if code in (404, 410):
            n["gone"] += 1
            continue
        if code != 200:
            unread.append(url)
            note(f"{url}: HTTP {code} — not read, named here")
            continue
        p = next(iter(postings(body)), None)
        if p is None or not text(p.get("title")):
            why = absent_reason(body)
            if p is not None or why.our_fault:
                unread.append(url)
                note(f"{url}: {'a JobPosting with no title' if p is not None else why.text} — not read, named here")
            else:
                n["bare"] += 1
            continue
        r = record(url, p, listed.get(url, ()))
        if r["id"] in ids:
            n["again"] += 1
            continue
        ids.add(r["id"])
        kind = not_a_vacancy(r["title"])
        if kind:
            aside[kind] += 1
            continue
        if r["closes"] and r["closes"] < today.isoformat():
            n["closed"] += 1
            continue
        if not r["closes"] and (not r["posted"] or r["posted"] < cut.isoformat()):
            n["old"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            n["limited"] += 1
            continue
        if r["country_disagreement"]:
            split.append(r["id"])
            note(f"{url}: addressCountry says {'+'.join(r['countries']) or 'nothing'}, but {'; '.join(r['country_disagreement'])} "
                 f"— emitted as stated, not corrected")
        print(json.dumps({k: r[k] for k in KEEP if k in r}, ensure_ascii=False), flush=True)
        n["emitted"] += 1
        per["+".join(r["countries"]) or "no country"] += 1
        twins[(r["title"].lower(), (r["employer"] or "").lower(), "+".join(r["countries"]))] += 1

    missing = [u for u in listed if declared and u not in set(declared)]
    for c, s, window, got in stated:
        note(f"{c}: states «{s} active positions», {got} linked" + (" — a window, its «Load More Jobs» button is not followed"
                                                                     if window else ""))
    scope = (f"the {len(declared)} adverts of the sitemap" if a.full else
             f"a SAMPLE: {len(urls)} adverts linked by the lists, of {len(declared)} in the sitemap (`--full` reads them all)")
    note(f"{scope}; {len(missing)} linked advert(s) not in the sitemap. **emitted {n['emitted']} · per country: {tally(per)}** "
         f"against «{stated[0][1]} active positions» on the home page"
         + (" (a window, not a total)" if stated[0][2] else "") + f". Set aside: {tally(aside)} · {n['closed']} past their "
         f"closing date · {n['old']} with no closing date and older than {a.max_age} days (`--max-age`) · {n['bare']} page(s) "
         f"with no JobPosting · {n['gone']} gone (404/410) · {n['again']} with an id already read · {len(unread)} unread"
         + (f" · {n['limited']} held back by --limit" if a.limit else "")
         + f". Country disagreements: {len(split)}. Repeats of a title, employer and country under another id: "
         f"{sum(v - 1 for v in twins.values())}, all emitted.")
    if unread:
        sys.exit(EXIT_PARTIAL)
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="AfriCareers: each advert's JobPosting, its own country, «100 active positions» "
                                            "read as the window it is.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the home page and the country pages, then each advert they link")
    s_.add_argument("--full", action="store_true", help="every advert of the declared sitemap instead (about one hour)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"an advert with no closing date is emitted only at most this many days old (default {MAX_AGE})")
    s_.add_argument("--limit", type=int, help="print at most N records")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
