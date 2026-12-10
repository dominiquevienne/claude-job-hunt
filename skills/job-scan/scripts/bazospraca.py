#!/usr/bin/env python3
"""Bazoš Práca (`praca.bazos.sk`, Slovakia): the jobs section of a classifieds site, where private people and
firms write their own notices. One row per vacancy notice.

  bazospraca.py list [--max-pages N] [--max-age DAYS] [--with-massage] [--limit N]

THE RULES (#2121): the group `*` refuses the search parameters (`hledat=`, `hlokalita=`, `order=`, `rubriky=`,
…), the pages that reveal a telephone or an e-mail (`/ad-phone.php`, `/ad-mail.php`) and the site's forms.
The list `/` and its written pages `/40/`, `/80/`… are open. Every URL is guarded with
`agents=("claude-user",)`. 2 s between requests.

THE ROUTE: the list and its own «Ďalšia» link, 40 notices a page, 157 pages on 2026-12-10. It states its own
total («Zobrazených 1-40 inzerátov z 6 262»). The list moves while it is read, and promoted notices («TOP»)
come first: each id is counted once. A notice's own page is NEVER opened: it adds the full text, and the
advertiser's name and telephone.

A RECORD is the card: title, town and postcode, «Mzda/plat» as shown («5 600 €», «V texte», «Dohodou»), the
date. There is no employer field, because the board has none: what stands there is a person or a nickname.
The site writes «Zahraničie 123 45» or «Česká republika» where the work is abroad: `abroad` is true, the
country is null or CZ, and the false postcode is dropped.

WHAT IS NOT A VACANCY IS COUNTED APART, BY THE NOTICE'S OWN WORDS (its title and the excerpt on the card),
never by a first name:
- people who offer their own work: «Hľadám prácu», «vodič hľadá brigádu», «Ponúkam svoje služby», «Hľadáme
  zákazky». «Hľadám na dlhodobú brigádu spoľahlivého…» is an employer and stays.
- night clubs, escort, erotic work.
- massage. Most are tantra parlours; some are a spa's or a hairdresser's: `--with-massage` emits them, with
  `kind`.
A notice that uses none of these words stays in the list: the words are a floor, not a proof.

DATES. The board writes no closing date. The card's date is the notice's, and it never showed one older than
60 days. A promoted notice shows today's, whatever its age. «Platí do» is the end of the promotion, not of
the vacancy. Older than `--max-age` (60 days by default, strict) is counted, never emitted.

WHAT IS NEVER EMITTED OR PRINTED: the excerpt, the photo, the advertiser's nickname. Telephones and e-mail
addresses are scrubbed from the title and declared in `withheld_fields`. The web address repeats the title:
a notice whose address spells a telephone number or an e-mail is counted and not emitted.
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
import _withheld
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "praca.bazos.sk"
BASE = f"https://{HOST}"
HOME = BASE + "/"
PAGE = re.compile(r"^https://praca\.bazos\.sk/\d+/$")
AD = re.compile(r'<h2 class="?nadpis"?>\s*<a href="(/inzerat/(\d+)/([^"/]*)\.php)"[^>]*>(.*?)</a>', re.S)
STATED = re.compile(r"Zobrazených\s+\d+-\d+\s+inzerátov\s+z\s+(\d[\d\s\xa0]*)")
EMAIL_RE = re.compile(r"[\w.+-]+\s?(?:@|\(at\)|\[at\])\s?[\w-]+(?:\.[\w-]+)+", re.I)
# nine digits or more, at most two separators between two of them: «0900 123 456», «+421 900/123 456», «0 9 0 0 …».
# Counted in digits, so a pay range («2 000 - 2 500 €», «2500-3000») is not one.
DIGITS = r"\+?\(?\d(?:[\s().\-/]{0,2}\d){8,14}"
PHONE_RE = _withheld.phone(DIGITS)
# a date, or a pay range of two five-digit amounts («25000-30000 Kč»): set aside before telephones are looked for
SPARED = re.compile(r"(?<![\d.])((?:0?[1-9]|[12]\d|3[01])\.\s?(?:0?[1-9]|1[0-2])\.\s?20\d\d(?!\d)|[1-9]\d{4}\s?[-–]\s?[1-9]\d{4}(?!-?\d))")
SLUG_DATE = re.compile(r"(?<!\d)(?:0?[1-9]|[12]\d|3[01])(?:0?[1-9]|1[0-2])20\d\d(?!\d)")
IN_SLUG = re.compile(r"(?<!\d)(?:0(?:-?\d){8,14}|42[01](?:-?\d){9})(?!\d)")
ABROAD = {"Zahraničie": None, "Česká republika": "CZ"}      # what the board writes in place of a town, and its country
# The notice's own words, without accents. Never a first name, never the advertiser.
NOT_FOR = r"(?:(?!(?:na|pre|do|za|k|ku|pri) )\w+ ){0,2}"      # «hladam ludi na dlhodobu brigadu» is an employer
SEEKER = re.compile(r"\b(?:hladam (?:si )?" + NOT_FOR + r"(?:pracu|brigadu|zamestnanie|robotu|privyrobok)"
                    r"|hledam (?:si )?" + NOT_FOR + r"(?:praci|pracu|brigadu|zamestnani)"
                    r"|(?<!kto )(?<!ktory )(?<!ktora )hlada (?:si )?(?:pracu|brigadu)|hlada(?:m|me) (?:\w+ )?zakazk[uy]"
                    r"|ponukam (?:sa|svoj\w*|moj\w*))\b")
NIGHT = re.compile(r"\b(?:nocn\w+ (?:klub|privat|podnik|bar)\w*|(?:zabehnut|sukromn|luxusn)\w+ privatu?\b|escort\w*|striptiz\w*)")
MASSAGE = re.compile(r"\b(?:mas(?:az|er)\w*|massage)\b")
EROTIC = re.compile(r"\berotic\w+")                        # after MASSAGE: «neposkytujeme ziadne eroticke sluzby» is a massage notice
BRATISLAVA = datetime.timezone(datetime.timedelta(hours=1))       # winter time; an hour early in summer

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "abroad", "ledger_id", "id", "url", "title", "place", "postcode", "pay_as_shown", "posted",
        "promoted", "kind", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bazospraca] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sk-SK,sk;q=0.9"})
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


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if not unicodedata.combining(c)).lower()


def scrub(s):
    """Dates are set aside first: «30.10.2026-06.03.2027» is eleven digits in a row and more to a counter."""
    s = EMAIL_RE.sub("[e-mail withheld]", s or "")
    return "".join(p if SPARED.fullmatch(p) else PHONE_RE.sub("[telephone withheld]", p) for p in SPARED.split(s)).strip()


def address_tells(title, slug):
    """True when the web address, which repeats the title, spells a telephone number or an e-mail address."""
    if IN_SLUG.search(SLUG_DATE.sub("-", slug)):         # a date glued in it («07122026») is not a number
        return True
    digits = re.sub(r"\D", "", slug)
    numbers = [re.sub(r"\D", "", m.group(0)) for p in SPARED.split(title) if not SPARED.fullmatch(p) for m in PHONE_RE.finditer(p)]
    mails = [re.sub(r"\W+", "-", fold(re.split(r"@|\(at\)|\[at\]", m.group(0), flags=re.I)[0])).strip("-") for m in EMAIL_RE.finditer(title)]
    return any(n in digits for n in numbers) or any(m in slug for m in mails)


def kind(title, excerpt):
    """What the notice says of ITSELF: "seeker", "night", "massage", or None for a vacancy."""
    t = fold(title + " \n " + excerpt)
    if SEEKER.search(t):
        return "seeker"
    if NIGHT.search(t):
        return "night"
    if MASSAGE.search(t):
        return "massage"
    return "night" if EROTIC.search(t) else None


def cards(page):
    """The notices of one list page, in its order; a card that does not read is None."""
    out = []
    for block in re.split(r'<div class="inzeraty inzeratyflex">', page or "")[1:]:
        m = AD.search(block)
        if not m:
            out.append(None)
            continue
        d = re.search(r"\[(\d{1,2})\.(\d{1,2})\.\s*(\d{4})\]", block[m.end():])      # a title can hold a date in brackets too
        pay = re.search(r'class="inzeratycena">(.*?)</div>', block, re.S)
        lok = re.search(r'class="inzeratylok">(.*?)</div>', block, re.S)
        place, _, code = (lok.group(1) if lok else "").partition("<br>")
        pop = re.search(r"class=\"?popis\"?>(.*?)</div>", block, re.S)
        try:
            posted = datetime.date(int(d.group(3)), int(d.group(2)), int(d.group(1))) if d else None
        except ValueError:
            posted = None
        out.append({"id": m.group(2), "url": BASE + m.group(1), "slug": m.group(3), "title": text(m.group(4)), "posted": posted,
                    "pay": text(pay.group(1)) if pay else "", "place": text(place), "code": text(code),
                    "top": "ztop" in block, "excerpt": text(pop.group(1)) if pop else ""})
    return out


def next_page(page):
    m = re.search(r'<a href="([^"]*)"[^>]*>\s*<b>\s*Ďalšia', page or "")
    u = urllib.parse.urljoin(HOME, m.group(1)) if m else None
    return u if u and PAGE.match(u) else None


def record(c):
    title = scrub(c["title"])
    abroad = c["place"] in ABROAD
    rec = {"source": "bazospraca", "country": ABROAD[c["place"]] if abroad else "SK", "abroad": abroad, "ledger_id": f"bazospraca:{c['id']}", "id": c["id"],
           "url": c["url"], "title": title, "place": c["place"] or None, "postcode": None if abroad else c["code"] or None,
           "pay_as_shown": scrub(c["pay"]) or None, "posted": c["posted"].isoformat() if c["posted"] else None, "promoted": c["top"],
           "kind": kind(c["title"], c["excerpt"])}
    rec["withheld_fields"] = _withheld.taken(rec) or None
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(BRATISLAVA).date()
    url, seen, asked, stated, unread = HOME, {}, set(), None, []
    emitted, old, undated, addressed, misread, again = 0, 0, 0, 0, 0, 0
    apart = {"seeker": 0, "night": 0, "massage": 0}
    capped = False
    while url and url not in asked:
        if (a.max_pages and len(asked) >= a.max_pages) or (a.limit and emitted >= a.limit):
            capped = True
            break
        asked.add(url)
        code, page = get(url)
        found = cards(page) if code == 200 else []
        if not found:
            unread.append(url)
            note(f"{url}: HTTP {code}, no notice — not read, named here; the walk stops, its pager is the only way on")
            break
        m = STATED.search(text(page))
        stated = int(re.sub(r"\D", "", m.group(1))) if m else stated
        for c in found:
            if c is None:
                misread += 1
                continue
            if c["id"] in seen:
                again += 1
                continue
            seen[c["id"]] = c["url"]
            k = kind(c["title"], c["excerpt"])
            if k and not (k == "massage" and a.with_massage):
                apart[k] += 1
            elif c["posted"] and (today - c["posted"]).days > a.max_age:
                old += 1
            elif address_tells(c["title"], c["slug"]):
                addressed += 1
            elif not (a.limit and emitted >= a.limit):
                rec = record(c)
                undated += c["posted"] is None
                print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
                emitted += 1
        url = next_page(page)
    note(f"{len(asked)} page(s) read, {len(seen)} distinct notice(s) ({again} shown again and counted once, {misread} that do not read); the "
         f"site states {stated if stated is not None else 'no readable total'}" + (" — the walk was bounded, not the board" if capped else "")
         + f". **{emitted} emitted** ({undated} undated). Set aside: {apart['seeker']} by people who offer their own work, {apart['night']} night-club "
         f"or erotic, {apart['massage']} massage, each by its own words; {old} older than {a.max_age} days (--max-age); {addressed} whose web "
         f"address itself spells a contact.")
    if unread or misread:
        sys.exit(EXIT_PARTIAL)
    if not emitted:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Bazoš Práca: the notices of the list, page by page, one row per vacancy notice.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, 2 s apart (157 pages on 2026-12-10, about six minutes)")
    s_.add_argument("--max-pages", type=int, help="read at most this many pages of 40")
    s_.add_argument("--max-age", type=int, default=60, help="days since the date shown (default 60)")
    s_.add_argument("--with-massage", action="store_true", help="emit the massage notices too, with `kind: massage` (some are a spa's or a salon's)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
