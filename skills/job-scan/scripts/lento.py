#!/usr/bin/env python3
"""Lento.pl (`www.lento.pl`, Poland): free classifieds, the site's own «Dam pracę» (I offer work)
section alone, walked by the `?page=N` pager it writes.

  lento.py list [--max-age 60] [--pages N] [--limit N]

THE RULES (#2047): Claude-User falls under `*`, which allows `/praca/dam-prace.html` and `?page=N`
(`/*?hash=`, `/szukaj.html`, `/*?response` and the account pages are refused). Every URL is
guarded with `agents=("claude-user",)`. **`gate()` then refuses any address that is not that
section**, before any request: «Szukam pracy» is people looking for work, never read. No advert
page is opened.

THE ROUTE — TWO BLOCKS, SO THE WALK NEVER STOPS ON A DATE

The section is server-rendered, 35 cards a page plus a few promoted ones that repeat from page to
page. On 2026-12-10 the pager ended at 780 and the page stated 27293 adverts. **The list is not
one newest-first run**: pages 1 to about 650 go from that day back to 19 January, then a second
block starts again at the day before and goes back to 1 October. Stopping at the first page past
the posting window would lose the second block, so the walk goes to the pager's end. Past it the
site serves the last page again; the page number it marks `current` is checked.

**A CARD WITHOUT AN ADDRESS.** In the second block, and on old cards of the first, the title is a
`<span class="alike title-list-item">`: the served HTML writes no advert link, only an encoded id
for the site's script. It is not decoded and no address is made up: such an advert leaves with
`url` null and `listed_on`, the town-and-category list its card links, and is counted.

THE RECORD — from the card: id, title, employer, place, category (the last path segment of the
link under the place; the first tag of the card is NOT read, it repeats one category on every card
of a page), employment, salary as shown, posted day. «dzisiaj» and «wczoraj» are counted from the
run's day; «04 gru» carries no year and is read as the latest such day. It is the day the site
shows, which a renewal moves. No deadline is given: past `--max-age` days an advert is counted,
not emitted.

COUNTRY — the place is the Polish town an advert is filed under, even for a job in Austria. So:
the country the title names (one only, and never for transport, where it may be the route); else
`PL` when the site files the advert outside «Praca za granicą» and the title quotes no pay in euros
or francs and, in transport, no international haul; else None, counted.

ADULT CONTENT (pilot, 2026-12-09) — counted apart and never emitted when the title says so
explicitly; a title that only may be (hostess, club, massage by a woman) is emitted with
`doubtful` true and counted.

CONTACTS — the card's excerpt is never read. Telephones and e-mails are scrubbed from the title
and the employer, and an address whose slug repeats the number is dropped. An employer field that
reads as a private person's name is withheld and declared. 2 s between requests.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _withheld import is_date, withheld_a_contact

HOST = "www.lento.pl"
BASE = f"https://{HOST}"
SECTION = "/praca/dam-prace.html"
MAX_AGE = 60
MAX_UNREAD_IN_A_ROW = 5
ABROAD, TRANSPORT = "praca-za-granica", "transport-spedycja"

ROW = re.compile(r'(?=<div class="tablelist-tr )')
ROW_END = '<div class="atr-list-row'
ID = re.compile(r'data-id="(\d+)"')
LINKED = re.compile(r'<a href="(https://[a-z0-9-]+\.lento\.pl/[^"]*,(\d+)\.html)" class="title-list-item">(.*?)</a>', re.S)
UNLINKED = re.compile(r'<span class="alike title-list-item">(.*?)</span>', re.S)
LABEL = re.compile(r'<span class="label-important">.*?(?:</span>|\Z)', re.S)
EMPLOYER = re.compile(r'<span class="mark-pointer licon-house-l[^"]*">(.*?)</span>', re.S)
PLACE = re.compile(r'class="mark-pointer licon-pin-f">((?:[^<]|<span[^>]*>[^<]*</span>)*)')
FILED = re.compile(r'<a href="(https://[a-z0-9-]+\.lento\.pl/praca/dam-prace/([a-z-]+)\.html(?:\?d=[^"]*)?)" class="mark-pointer licon-pin-f"')
TAG = re.compile(r'<span class="list-atrr-item-tab">([^<]+)</span>')
SALARY = re.compile(r'<div class="param-list-row"><div class="padding-top-2">(.*?)</div>', re.S)
DAY = re.compile(r'<div class="data-list-item[^"]*"><span>\s*(.*?)\s*</span>')
STATED = re.compile(r'Znaleziono ogłoszeń <em>\(<span class="cnt">(\d+)</span>\)')
CURRENT = re.compile(r'class="current button">(\d+)')
PAGES = re.compile(r'aria-label="Strona (\d+)"')
MONTHS = {m: i for i, m in enumerate("sty lut mar kwi maj cze lip sie wrz paź lis gru".split(), 1)}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# PL: nine digits, with or without 48 or an old leading 0; or any number written with «+». Counted
# in digits and never before a currency, so a pay range («5 000-10 000 zł») is not one.
PHONE_RE = _withheld.phone(r"(?:(?:\+|00)\d(?:[\s().\-]{0,2}\d){7,13}|(?:\(?48\)?[\s.\-]?|0)?\(?\d(?:[\s().\-]{0,2}\d){8})"
                           r"(?!\s*(?:zł|pln|eur|€))")

# «explicit title»: it names the trade itself. «doubtful»: the same word also names ordinary work.
ADULT = re.compile(r"film\w*\s+(?:dla\s+doros|erot|porno)|\bporno|\berotyc|\bsex(?!uolog|\W?shop)|\bseks(?!uolog|ualn|\W?shop)|\bescort|\bprostytu"
                   r"|agencj\w+\s+towarzysk|\bstriptiz", re.I)
DOUBTFUL = re.compile(r"\bhostess|\btancer(?:k|ek)|\b(?:foto)?model(?:k|ek)|\bmasa[żz]yst(?:k|ek)|\bkamerk|\btowarzysk"
                      r"|\bklub\w*\s+nocn|\bnocn\w+\s+klub|\bklubow[aey]\b|\bpromotor\w*\s+klubu|\bdyskre|\bdo\s+towarzystwa|\bsponsoring|\bse(?:x|ks)(?!uolog)", re.I)
SEEKING = re.compile(r"\b(?:szukam|poszukuj[ęe]|podejm[ęe])\s+(?:(?:pilnie|jakiejkolwiek|dodatkow\w+|dorywcz\w+|sta[łl]ej)\s+)?prac[yęe]\b", re.I)
TENDER = re.compile(r"^\W*(?:przetarg|zapytanie\s+ofertowe|stypendi)", re.I)

COUNTRIES = {
    "AT": r"Austria|Austrii", "DE": r"Niemcy|Niemczech|do\s+Niemiec|Bawaria|Bawarii", "NL": r"Holandia|Holandii|Niderlandy|Niderlandach",
    "BE": r"Belgia|Belgii", "CH": r"Szwajcaria|Szwajcarii", "NO": r"Norwegia|Norwegii", "SE": r"Szwecja|Szwecji",
    "DK": r"w\s+Danii|Dania(?=\s*(?:$|[,)|–-]))", "FI": r"Finlandia|Finlandii", "FR": r"Francja|Francji", "ES": r"Hiszpania|Hiszpanii",
    "IT": r"Włochy|we\s+Włoszech", "IE": r"Irlandia|Irlandii", "GB": r"Anglia|Anglii|Wielka\s+Brytania|Wielkiej\s+Brytanii|Szkocja|Szkocji",
    "CZ": r"Czechy|Czechach", "SK": r"Słowacja|Słowacji", "IS": r"Islandia|Islandii", "LU": r"Luksemburg|Luksemburgu",
    "GR": r"Grecja|Grecji", "PL": r"w\s+Polsce"}
COUNTRIES = {k: re.compile(r"\b(?:" + v + r")(?!\w)", re.I) for k, v in COUNTRIES.items()}
FOREIGN_PAY = re.compile(r"€|\d\s*(?:euro?|chf)\b|\beuro?\s+(?:netto|brutto)", re.I)

# An employer field that is a person: no mark of an organisation, and a first name (or a surname's
# ending) among at most three words. The label is free text, so this is a net, not a proof.
ORG = re.compile(r"sp[\s.,ó]*(?:z|k|j)\b|spółk|s\.\s?[ac]\b|\bs\.?a\.?$|\bgmbh|\bltd|\bfundacj|\bstowarzysz|\bzakład|\busług|\bfirma"
                 r"|\bgrupa|\bgroup|\bagencj|\bprac(?:a|y|ownia)\b|\bpolska\b|\bpoland|\bszko[łl]|\bprzedszk|\bszpital|\bhotel|\bserwis"
                 r"|\bservice|\btrans|\bbud\b|\bbau\b|\bmed\b|\bstudio|\bsklep|\bgosp|\bcentrum|\bsalon|\bp\.?h\.?|\bf\.?h\.?|\bapt\b|\bhr\b", re.I)
FIRST = frozenset("""adam adrian agata agnieszka aleksander aleksandra alicja alina amelia andrzej andrii andrij anastazja aneta
angelika ania anita anna antoni arek arkadiusz artur asia barbara bartek bartłomiej bartosz basia beata bernadeta bernadetta bogdan
bogumiła bogusław bogusława bożena cezary cecylia czesław damian daniel danuta darek dariusz dawid dominik dominika dorota edward edyta
elżbieta emil emilia ewa ewelina filip franciszek gabriel gabriela genowefa grażyna grzegorz halina hanna helena henryk hubert iga
igor ilona irena ireneusz iryna iwan iwona iza izabela jacek jadwiga jagoda jakub jan janina janusz jarek jarosław jerzy joanna john
jola jolanta józef jozef julia julian justyna kacper kamil kamila karol karolina kasia katarzyna kazimierz kinga klaudia konrad
krystian krystyna krzysiek krzysztof kuba lech lena leszek lidia lucyna ludwik łukasz lukasz maciej maciek magda magdalena maja
małgorzata malgorzata marcel marcelina marcin marek maria marian mariola mariusz marlena marta martyna maryla marzena mateusz
michał michal mikołaj milena mirek mirosław miroslaw mirosława monika natalia nikodem nikola nina norbert ola oksana olena olga oliwia
oskar patrycja patryk paulina paweł pawel piotr przemek przemysław radek radosław rafał rafal renata robert roman ryszard sandra
sebastian sergiusz sławek slawek sławomir slawomir stanisław stefan sylwia szymon tadeusz tamara teresa tetiana tomasz tomek urszula
viktor volodymyr waldemar wanda wiesław wiesława wiktor wiktoria wioletta violetta witold władysław włodzimierz wojciech wojtek zbigniew
zbyszek zdzisław zenon zofia zuzanna zygmunt żaneta ivan klaudiusz sylwester luiza eugeniusz eugenia
ada aga ala andruś anka błażej brajan czarek diana dmytro eliza ernest eryk hieronim iweta izka janek jaga judyta julita karina
korneliusz leon leonid lotar lukas mikolaj miłosz olha pavlo piotrek przemo sabina teodor tomas victoria victor viktoriia wincenty
zinovii""".split())
SURNAME = re.compile(r"(?:ski|ska|cki|cka|dzki|dzka|wicz|czyk)$", re.I)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "listed_on", "title", "employer", "place", "category", "employment",
        "salary", "posted", "doubtful", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[lento] {msg}", file=sys.stderr)


def in_section(url):
    """True only for `/praca/dam-prace.html` on the board's own host, bare or with `?page=N`."""
    p = urllib.parse.urlsplit(url)
    return (p.scheme, p.netloc, p.path) == ("https", HOST, SECTION) and bool(re.fullmatch(r"(?:page=\d+)?", p.query))


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not in_section(url):
        die(f"{url}: not the «Dam pracę» section — this adapter reads no other (#2047).", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "pl,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""   # one page of 780: named unread by the walk, never fatal to the rest


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    """(text, what left it) — telephones and e-mails."""
    took = []
    if not s:
        return None, took
    out = MAIL_RE.sub("[e-mail withheld]", s)
    if out != s:
        took.append("e-mail")
    res = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", out)
    if res != out:
        took.append("telephone")
    return res, took


def is_person(label):
    words = re.findall(r"[^\W\d_]+", label or "")
    if not words or len(words) > 3 or ORG.search(label):
        return False
    return (any(w.lower() in FIRST for w in words) or (len(words) <= 2 and bool(SURNAME.search(words[-1])))
            or bool(re.fullmatch(r"[^\W\d_]\.\s?[^\W\d_]{3,}", label.strip())))


def posted(shown, today):
    """The day a card shows, or None. No year on the card: the latest such day, one day of grace
    for the Polish clock being ahead of ours."""
    s = (shown or "").strip().lower()
    if s in ("dzisiaj", "dziś"):
        return today
    if s == "wczoraj":
        return today - datetime.timedelta(days=1)
    m = re.fullmatch(r"(\d{1,2}) (\S+)(?: (\d{4}))?", s)
    if not m or m.group(2) not in MONTHS:
        return None
    for year in ([int(m.group(3))] if m.group(3) else range(today.year + 1, today.year - 5, -1)):
        try:
            d = datetime.date(year, MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            continue
        if m.group(3) or d <= today + datetime.timedelta(days=1):
            return d
    return None


def country(title, category):
    """ISO-2 only where the advert establishes it. A pay quoted in euros or francs, or a cross-border
    haul, contradicts the Polish town as the place of work: None."""
    named = {c for c, rx in COUNTRIES.items() if rx.search(title or "")}
    if named and category != TRANSPORT:
        return named.pop() if len(named) == 1 else None
    if named or not category or category == ABROAD or FOREIGN_PAY.search(title or ""):
        return None
    if category == TRANSPORT and re.search(r"mi[eę]dzynarod|zagrani|europ", title or "", re.I):
        return None
    return "PL"


def cards(page, today):
    """(records, rows whose id or title could not be read). `_why` names a set-aside reason."""
    out, misread = [], 0
    for row in ROW.split(page)[1:]:
        row = row.split(ROW_END)[0]
        i, a, s = ID.search(row), LINKED.search(row), UNLINKED.search(row)
        raw = text(LABEL.sub("", (a.group(3) if a else s.group(1) if s else "")))
        if not i or not raw or (a and a.group(2) != i.group(1)):
            misread += 1
            continue
        g = lambda rx: text(rx.search(row).group(1)) if rx.search(row) else None
        filed = FILED.search(row)
        category = filed.group(2) if filed else None
        title, t1 = scrub(raw)
        employer, t2 = scrub(g(EMPLOYER))
        took = ["title:" + t for t in t1] + ["employer:" + t for t in t2]
        if employer == "[telephone withheld]":
            employer = None   # some put the number itself in the field
        if is_person(employer):
            employer = None
            took.append("employer:name")
        url = a.group(1) if a else None
        # the slug is cut from the title: the title's own numbers are looked for, since a slug's bare
        # digits also read «141-135-136-111» (welding methods) or «01-12-26-2100» (a date and a pay)
        if url and any(re.sub(r"\D", "", m.group(0))[-9:] in re.sub(r"\D", "", url.rsplit("/", 1)[1].rsplit(",", 1)[0])
                       for m in PHONE_RE.finditer(raw) if not is_date(m.group(0))):
            url = None
            took.append("url:telephone")
        day = DAY.search(row)
        d = posted(text(day.group(1)), today) if day else None
        r = {"source": "lento", "country": country(raw, category), "ledger_id": f"lento:{i.group(1)}", "id": i.group(1),
             "url": url, "listed_on": htmlmod.unescape(filed.group(1)) if filed and not url else None, "title": title,
             "employer": employer, "place": re.sub(r"\(\s+|\s+(?=\))", lambda m: m.group(0).strip(), g(PLACE) or "") or None, "category": category,
             "employment": ", ".join(text(x) for x in TAG.findall(row)) or None, "salary": g(SALARY) or None,
             "posted": d.isoformat() if d else None, "doubtful": bool(DOUBTFUL.search(raw)),
             "withheld_fields": sorted(set(took)),
             "_why": "adult" if ADULT.search(raw) else "seeking" if SEEKING.search(raw) else "tender" if TENDER.search(raw) else None}
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
        out.append(r)
    return out, misread


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    seen, n, last, stated, stop = set(), 1, 1, None, None
    unread, in_a_row, refused = [], 0, False
    c = dict.fromkeys(("emitted", "repeats", "misread", "adult", "seeking", "tender", "old", "undated", "doubtful", "no_url",
                       "no_country", "named", "pages"), 0)
    while n <= last:
        if a.pages and n > a.pages:
            stop = f"stopped by --pages {a.pages}, the pager goes to {last}"
            break
        url = BASE + SECTION + ("" if n == 1 else f"?page={n}")
        code, page = get(url)
        got, misread = cards(page, today) if code == 200 else ([], 0)
        if not got:
            if n == 1:
                die(f"{url}: HTTP {code}, no card read — a refusal or a changed markup; a misreading, not an empty board.",
                    EXIT_REFUSED if code in (401, 403, 429) else EXIT_PARTIAL)
            unread.append(n)
            in_a_row += 1
            note(f"{url}: HTTP {code}, no card — not read, named here")
            if code in (401, 403, 429) or in_a_row >= MAX_UNREAD_IN_A_ROW:
                stop = f"stopped at page {n} of {last} ({'the host refused' if code in (401, 403, 429) else 'pages unread in a row'})"
                break
            n += 1
            continue
        in_a_row = 0
        here = CURRENT.search(page)
        if here and int(here.group(1)) != n:
            last = int(here.group(1))   # past its end the site serves its last page again
            break
        s = STATED.search(page)
        stated = int(s.group(1)) if s else stated
        last = max([last] + [int(x) for x in PAGES.findall(page)])
        c["pages"] += 1
        c["misread"] += misread
        for rec in got:
            if rec["id"] in seen:
                c["repeats"] += 1
                continue
            if a.limit and c["emitted"] >= a.limit:
                stop = f"stopped by --limit {a.limit} on page {n} of {last}"
                break
            seen.add(rec["id"])
            if rec["_why"]:
                c[rec["_why"]] += 1
                continue
            if rec["posted"] and rec["posted"] < cut:
                c["old"] += 1
                continue
            c["undated"] += not rec["posted"]
            c["doubtful"] += rec["doubtful"]
            c["no_url"] += not rec["url"]
            c["no_country"] += not rec["country"]
            c["named"] += "employer:name" in rec["withheld_fields"]
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            c["emitted"] += 1
        if stop:
            break
        n += 1
    paged = last > 1 or not stated or stated <= len(seen)
    if not paged:
        note(f"the page states {stated} adverts and no pager was read — the markup changed; a misreading, not a one-page board.")
    gap = (f"the site states {stated}, {abs(stated - len(seen))} {'more' if stated >= len(seen) else 'fewer'} than read"
           if stated is not None else "no total is stated")
    note(f"{c['pages']} page(s) read of {last}, {len(unread)} unread{' ' + str(unread[:20]) if unread else ''}{'; ' + stop if stop else ''}; "
         f"{len(seen)} distinct advert(s), {c['repeats']} repeat(s), {c['misread']} card(s) misread; {gap}; "
         f"**emitted {c['emitted']}, adult content counted apart {c['adult']}, doubtful {c['doubtful']}**; not emitted: {c['old']} posted "
         f"before {cut} (--max-age {a.max_age}), {c['seeking']} looking for work, {c['tender']} tender(s) or grant(s); among the emitted: "
         f"{c['undated']} undated, {c['no_url']} without an address, {c['no_country']} without an established country, "
         f"{c['named']} whose employer reads as a person (withheld).")
    if not seen:
        sys.exit(EXIT_BROKEN)
    if unread or c["misread"] or not paged:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Lento.pl: the «Dam pracę» section and its own pager.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the «Dam pracę» section to the end of its pager")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"days since the posted day (default {MAX_AGE})")
    s_.add_argument("--pages", type=int, help="stop after this many pages (said on the run line)")
    s_.add_argument("--limit", type=int, help="stop after this many adverts (said on the run line)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
