#!/usr/bin/env python3
"""Le Nouvelliste — Emploi (`emploi.lenouvelliste.com`, Haiti): the daily's job board, read on the site it rebuilt in late 2026. Issue #777.

  emploilenouvelliste.py jobs [--country-code HT] [--max-age DAYS]     the list, then each open advert's own page
  emploilenouvelliste.py ad --url https://emploi.lenouvelliste.com/offre/<slug>

WHAT IT IS. *Le Nouvelliste* is Haiti's oldest daily, and its board carries the posts of the
ministries, of the projects financed by the World Bank, the IDB and the EU, of the cooperatives
and of private employers.

**THE SITE WAS REBUILT, AND THIS FILE WITH IT (2026-12-10).** Until November the list was one page
at `/recherche/offres-emploi` carrying the board's whole history — 118 adverts, numbered 1 to 118,
no date, no count. That address now redirects to `/liste_offres`, a new application with other
markup, another address for each advert (`/offre/<slug>`, no number) and FIVE adverts. What became
of the other adverts is not established. **The ledger key is now the slug**: a number kept from
before names nothing on this site.

WHAT THE SITE STATES NOW, and did not before: its own count («5 offres»), a publication date on every
card (`<time dateTime>`), the mark «Clôturée» on an advert whose date has passed, and on the
advert's page «Publiée le» and, when the employer gave one, «Date limite» and a reference. The
three template numbers the old pages printed are gone with them.

WHAT IS EMITTED. A card marked «Clôturée» is set aside. Every other advert's page is read (one
request each, 3 s apart) because only it carries the closing date: an advert past «Date limite» —
or, without that field, past the date its own prose gives after «au plus tard», «date limite»… —
is set aside; one with no closing date at all is emitted only within `--max-age` days of its
publication (60). **Every set-aside is counted on the run line, beside the site's own count.** On
2026-12-10 the five came out 0 emitted: two marked closed, and three of November 2024, unmarked,
whose own text gives a closing date of 2024.

THE ADVERT. The title is the `<h1>`, the fields are a `<dl>`, the text is one `<section>` per
heading («Responsabilités», «Qualifications requises», «Pièces à fournir», «Comment postuler»).
Images are embedded in the text as base64 and come out before anything is read. The «Postuler»
panel beside the advert is a mailbox: it is outside what is read.

**THE PHONE MOTIF IS ANCHORED, AND THE ANCHOR IS THE WHOLE POINT.** Haiti's public-procurement
adverts are built out of long reference numbers, and the bare motif used elsewhere in this
repository eats them: on 13 adverts of 2026-11-03 it took **7 strings of which 5 were not
telephones** — the grant numbers `2000004110` and `200005176`, the contract number `106-2026`, the
publication reference `527-05/19`, and a date followed by a list numeral. Anchored on the Haitian
dialling code `+509` or on a written label, it took **2 of the 2 real numbers and 0 of the 5
references**, which are how a candidate names the post he is applying for.

E-mail addresses and telephone numbers are withheld; `withheld_fields` says what was taken on
every record, so a silence is never read as an absence.

`--country-code` STAMPS: the adverts name a commune and a department, not a country.

THE RULES (2026-12-10). `robots.txt` is `User-agent: *`, `Allow: /`, one sitemap — which lists the
same five adverts; no `Crawl-delay`, 3 s is ours. The guard is taken on the exact path.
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
from _withheld import withheld_a_contact
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "emploi.lenouvelliste.com"
LIST = f"https://{HOST}/liste_offres"
MAX_AGE = 60
TZ_HT = datetime.timezone(datetime.timedelta(hours=-5))   # Haiti's standard time
EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# the base64 payloads come out BEFORE anything is read: they pollute every text extraction downstream
B64_RE = re.compile(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+")
COMMENT_RE = re.compile(r"(?s)<!--.*?-->")
STRIP_RE = re.compile(r"(?s)<style.*?</style>|<script.*?</script>")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# ANCHORED on the Haitian dialling code or a written label. The bare motif takes five
# reference numbers for every two telephones on this board, and the date guard used
# elsewhere saves none of them -- a grant number is neither a date nor a phone.
PHONE_RE = re.compile(
    r"\+\s?509[\s.\-]?\d[\d\s.\-]{6,}\d"
    r"|(?:T[ée]l(?:[ée]phone)?|Cell|Whatsapp|WhatsApp)\s*:?\s*\(?\+?\d[\d\s().\-]{5,}\d")
# the list: one <article> per advert, read inside <main> — the same cards are printed a second
# time as escaped data in the page's scripts, which STRIP_RE takes out first
CARD_RE = re.compile(r"<article\b[^>]*>(.*?)</article>", re.S)
HREF_RE = re.compile(r'<h3\b[^>]*>\s*<a\b[^>]*href="/offre/([^"/?#]+)"[^>]*>(.*?)</a>', re.S)
EMPLOYER_RE = re.compile(r'<p class="news-summary[^"]*">(.*?)</p>', re.S)
META_RE = re.compile(r'<p class="news-meta[^"]*">(.*?)</p>', re.S)
META_ITEM_RE = re.compile(r"<span\b[^>]*>(.*?)</span>", re.S)
PILL_RE = re.compile(r'<span class="rounded-full[^"]*">(.*?)</span>', re.S)
TIME_RE = re.compile(r'<time\b[^>]*dateTime="(\d{4}-\d{2}-\d{2})', re.I)
CLOSED_RE = re.compile(r">\s*Cl[ôo]tur[ée]e\s*<|offre est cl[ôo]tur[ée]e", re.I)
STATED_RE = re.compile(r'aria-live="polite"[^>]*>\s*(\d[\d\s]*)(?:<!--.*?-->|\s)*offres?\b', re.I)
# the advert
AD_RE = re.compile(r"^/offre/([^/?#]+)/?$")
AD_ARTICLE_RE = re.compile(r"<article\b[^>]*>(.*)</article>", re.S)
AD_TITLE_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S)
FIELD_RE = re.compile(r"<dt\b[^>]*>(.*?)</dt>\s*<dd\b[^>]*>(.*?)</dd>", re.S)
# a section left empty is written as a bare full stop: it is null, never «.»
FILLED_RE = re.compile(r"[0-9A-Za-z\u00c0-\u024f]")
SECTION_RE = re.compile(r"<section\b[^>]*>\s*<h2\b[^>]*>(.*?)</h2>(.*?)</section>", re.S)
MONTHS = ("Janvier|F[ée]vrier|Mars|Avril|Mai|Juin|Juillet|Ao[ûu]t|"
          "Septembre|Octobre|Novembre|D[ée]cembre")
# re.I is load-bearing, not tidiness: advert 118 writes «16 octobre 2026» in lower case
# where 1 and 60 write «28 Septembre 2024», and the capitalised motif rendered ZERO on it
DATE_FR_RE = re.compile(r"\b(\d{1,2}\s+(?:%s)\s+\d{4})\b" % MONTHS, re.I)
DEADLINE_RE = re.compile(
    r"date limite|au plus tard|avant le|dernier d[ée]lai|cl[ôo]ture|date de cl", re.I)
MONTH_KEYS = ("jan", "fev", "mar", "avr", "mai", "juin", "juil", "aou", "sep", "oct", "nov", "dec")
_PACES = {}


# #1398 T5 lot 3: what a `jobs` run must produce to count as working — the three keys were
# filled on every one of the 11 records this command emitted in the suite on 2026-12-06.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "emploi-lenouvelliste", "host": "emploi.lenouvelliste.com", "by": "terms", "clause": "§ 7",
           "says": "de collecter, copier ou extraire de façon automatisée les offres ou les profils du registre",
           "means": "it is forbidden to collect, copy or extract automatically the adverts or the profiles of the register",
           "at": "https://emploi.lenouvelliste.com/conditions-d-utilisation", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[emploilenouvelliste] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=3.0)).wait()   # no Crawl-delay written; 3 s is ours
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def th(n):
    return f"{n:,}".replace(",", " ")


def text(markup):
    t = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>", "\n", markup or "")
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    """Contacts out, and the record says which kinds were there."""
    if not s:
        return None, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub("[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return (out.strip() or None), took


def deadline_of(prose):
    """The closing date as the advert's PROSE states it, with the phrase it was read from.

    Never a field: this board declares none. A date counts only when a deadline phrase
    stands within 120 characters before it, so a project's start date or a reference
    year does not become a closing date.
    """
    if not prose:
        return None, None
    for m in DATE_FR_RE.finditer(prose):
        before = prose[max(0, m.start() - 120):m.start()]
        p = DEADLINE_RE.search(before)
        if p:
            return m.group(1), p.group(0).lower()
    return None, None


def iso_day(s):
    """«4 décembre 2026» → `2026-12-04`; None when it is not a day, a French month and a year."""
    m = re.search(r"\b(\d{1,2})(?:er)?\s+([^\W\d]+)\s+(\d{4})\b", s or "")
    if not m:
        return None
    name = unicodedata.normalize("NFD", m.group(2).lower())
    name = "".join(c for c in name if not unicodedata.combining(c))
    month = next((i for i, k in enumerate(MONTH_KEYS, 1) if name.startswith(k)), None)
    try:
        return datetime.date(int(m.group(3)), month, int(m.group(1))).isoformat() if month else None
    except ValueError:
        return None


def today():
    return datetime.datetime.now(TZ_HT).date()


def stated(markup):
    m = STATED_RE.search(STRIP_RE.sub("", markup or ""))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cards_of(markup):
    """The list page → [(slug, fields)], in the order the page serves them (newest first)."""
    out = []
    for block in CARD_RE.findall(STRIP_RE.sub("", B64_RE.sub(" ", markup or ""))):
        h = HREF_RE.search(block)
        if not h:
            continue
        e, meta, t = EMPLOYER_RE.search(block), META_RE.search(block), TIME_RE.search(block)
        items = [text(x) for x in META_ITEM_RE.findall(meta.group(1))] if meta else []
        # «Pétion-Ville, Ouest» then «CDD»; a card without a place has the contract alone
        place = next((x for x in items if x and "," in x), None)
        contract = next((x for x in items if x and "," not in x), None)
        pills = [text(x) for x in PILL_RE.findall(block)]
        out.append((h.group(1), {
            "title": text(h.group(2)), "employer": text(e.group(1)) if e else None,
            "location": place, "contract": contract,
            "category": next((p for p in pills if p and not p.startswith("Publié")), None),
            "published": t.group(1) if t else None,
            "closed": bool(CLOSED_RE.search(block)),
        }))
    return out


def advert_of(markup):
    """One advert's page → its fields and its text blocks, or None when it is not an advert's page."""
    clean = COMMENT_RE.sub("", STRIP_RE.sub("", B64_RE.sub("[image]", markup or "")))
    art = AD_ARTICLE_RE.search(clean)
    t = AD_TITLE_RE.search(art.group(1)) if art else None
    if not t:
        return None
    body = art.group(1)
    fields = {text(k): text(v) for k, v in FIELD_RE.findall(body)}
    blocks = {}
    for label, inner in SECTION_RE.findall(body):
        key = unicodedata.normalize("NFD", (text(label) or "").lower())
        key = re.sub(r"[^a-z]+", "_", "".join(c for c in key if not unicodedata.combining(c))).strip("_")
        if key:
            value = text(inner)
            blocks[key] = value if value and FILLED_RE.search(value) else None
    prose, basis = deadline_of("\n".join(v for v in blocks.values() if v))   # read BEFORE the scrub, which moves the words
    return {"title": text(t.group(1)), "employer": fields.get("Organisation"), "location": fields.get("Lieu"),
            "contract": fields.get("Contrat"), "positions": fields.get("Postes"), "reference": fields.get("Référence"),
            "published": iso_day(fields.get("Publiée le")), "closes": iso_day(fields.get("Date limite")),
            "deadline_stated_in_prose": prose, "deadline_basis": basis,
            "closed": bool(CLOSED_RE.search(body)), "blocks": blocks}


def why_aside(ad, max_age, day):
    """Why this advert is not emitted — "closed" or "old" — or None. The field first, then the prose, then the age."""
    closes = ad.get("closes") or iso_day(ad.get("deadline_stated_in_prose"))
    if ad.get("closed") or (closes and closes < day.isoformat()):
        return "closed"
    if not closes and max_age and ad.get("published"):
        if ad["published"] < (day - datetime.timedelta(days=max_age)).isoformat():
            return "old"
    return None


def record(slug, f, stamp, blocks=None):
    took, r = [], {
        "source": "emploilenouvelliste", "country": stamp,
        "ledger_id": f"emploilenouvelliste:{slug}", "id": slug,
        "title": None, "employer": None, "url": f"https://{HOST}/offre/{slug}",
    }
    for key in ("title", "employer", "location", "contract", "category", "positions", "reference"):
        r[key], tk = scrub(f.get(key))
        took += tk
    for key in ("published", "closes", "deadline_stated_in_prose", "deadline_basis"):
        r[key] = f.get(key)
    for key, value in (blocks or {}).items():
        r[key], tk = scrub(value)
        took += tk
    r["withheld_fields"] = sorted(set(took))
    if withheld_a_contact(r["withheld_fields"]):
        r["contacts_withheld"] = True
    return r


def cmd_jobs(a):
    stamp = a.country_code.upper() if a.country_code else None
    code, body = request(LIST)
    if code == 404:
        die(f"{LIST}: HTTP 404 — the list is gone", EXIT_GONE)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL)
    found, says = cards_of(body), stated(body)
    if not found and says != 0:
        die(f"{LIST}: 200 without a single advert card this reader knows"
            + (f", while the page states {th(says)}" if says else "")
            + " — the page changed; not an empty board", EXIT_PARTIAL)
    day, seen, emitted, aside = today(), set(), 0, {"closed": 0, "old": 0, "gone": 0}
    for slug, f in found:
        if slug in seen:        # raw and distinct must be able to differ
            continue
        seen.add(slug)
        if f["closed"]:
            aside["closed"] += 1
            continue
        url = f"https://{HOST}/offre/{slug}"
        code, page = request(url)
        if code in (404, 410):
            aside["gone"] += 1
            continue
        ad = advert_of(page) if code == 200 else None
        if ad is None:
            die(f"{url}: HTTP {code} and no advert this reader knows — its closing date is not read, so it is neither emitted nor set aside.", EXIT_PARTIAL)
        ad = {**f, **{k: v for k, v in ad.items() if v not in (None, "")}}
        why = why_aside(ad, a.max_age, day)
        if why:
            aside[why] += 1
            continue
        print(json.dumps(record(slug, ad, stamp), ensure_ascii=False))
        emitted += 1
    note(f"{th(len(seen))} distinct advert(s) read on the list, the site states "
         + (th(says) if says is not None else "no count this reader found")
         + ("" if says is None or says == len(seen) else f" — {th(abs(says - len(seen)))} {'short' if says > len(seen) else 'over'}")
         + f"; {th(aside['closed'])} set aside as closed (the site's «Clôturée», or a closing date past), "
         + f"{th(aside['old'])} with no closing date and published over {a.max_age} days ago"
         + (f", {th(aside['gone'])} whose page is gone" if aside["gone"] else "")
         + f"; {th(emitted)} emitted."
         # `checked_run.py` takes a zero for the board's state only with the number of adverts read beside it
         + (f" 0 open today among the {aside['closed'] + aside['old']} read." if aside["closed"] + aside["old"] and not emitted else ""))
    if stamp:
        note(f"country {stamp} is the user's stamp — the adverts name a commune and a department, not a country.")


def cmd_ad(a):
    url = a.url.strip()
    parts = urllib.parse.urlsplit(url)
    m = AD_RE.match(parts.path)
    if parts.scheme != "https" or parts.netloc != HOST or not m:
        die(f"--url {url}: a https://{HOST}/offre/<slug> advert (the /offre-emploi/<id>/ addresses were the old site's)")
    code, body = request(url)
    if code in (404, 410):
        die(f"{url}: HTTP {code} — the advert is gone", EXIT_GONE)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL)
    ad = advert_of(body)
    if ad is None:
        die(f"{url}: 200 without the advert's title — the page changed", EXIT_PARTIAL)
    r = record(m.group(1), ad, a.country_code.upper() if a.country_code else None, ad["blocks"])
    r["closed"] = why_aside(ad, 0, today()) == "closed"
    print(json.dumps(r, ensure_ascii=False))
    filled = sorted(k for k, v in ad["blocks"].items() if v)
    note(f"{th(len(ad['blocks']))} block(s), {th(len(filled))} filled: {', '.join(filled) or 'none'}. "
         + (f"Closing date {ad['closes']}, the site's own field." if ad["closes"] else
            f"No «Date limite» field; the prose gives «{ad['deadline_stated_in_prose']}» after «{ad['deadline_basis']}»." if ad["deadline_stated_in_prose"] else
            "No closing date, neither as a field nor in the prose.")
         + (" **This advert is closed.**" if r["closed"] else ""))


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Le Nouvelliste — Emploi (Haiti): the daily's board, its list read against the count "
                    "the site states, closed and old adverts set aside and counted. Issue #777.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the open adverts — the list, then each one's page for its closing date")
    j.add_argument("--country-code", dest="country_code", metavar="ISO2",
                   help="STAMP a country on every record (the adverts name a commune, not a country)")
    j.add_argument("--max-age", type=int, default=MAX_AGE, metavar="DAYS",
                   help=f"an advert with no closing date is emitted only this many days after its publication (default {MAX_AGE}; 0 keeps all)")
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one advert, its fields and its text blocks, contacts withheld")
    d.add_argument("--url", required=True, help="the advert's own address")
    d.add_argument("--country-code", dest="country_code", metavar="ISO2",
                   help="STAMP a country on the record")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
