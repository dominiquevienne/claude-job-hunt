#!/usr/bin/env python3
"""Alerta Emprego (`www.alertaemprego.pt`, Portugal): a general board, read on its served list
`/ver-ofertas-empregos` and the list's own pager.

  alertaemprego.py list [--pages N] [--limit N] [--max-age DAYS]

THE RULES (#2140): `*` allows `/ver-ofertas-empregos` by name, refuses `/backoffice`,
`/administrators` and `/me`, and asks **`Crawl-delay: 10`**, honoured by `Pace`. Every URL is guarded
on its exact address; only the list is asked, never an advert, an account or a candidate page.

THE ROUTE

`/ver-ofertas-empregos?job_searcher[company]=&p=N`, 12 cards a page, server-rendered.

**THE STATED TOTAL IS NOT THE NUMBER OF ADVERTS.** On 2026-12-10 the page said «4247 Emprego.» and its
pager named 354 pages, but the pages past the 157th hold no card and no pager. The same page counts
its adverts by type of company (1547 + 181 + 123 + 28 = 1879), and that sum is what the walk finds.
So the walk ends on the first page that still writes the count and holds no card, and the run line
gives both figures. A walk that ends more than 5 % short of the by-company sum is a misreading: exit 6.

INTERNSHIPS: «Trainee / Estágio» and «Estágio IEFP» are filters of the list. Both are read first (two
requests or more) and the adverts they hold are flagged `internship: true`, as is an advert whose
title says so. They are emitted and counted.

THE RECORD comes from the card: title, employer, place and «Expira em N dias», written as `closes` =
the run's day + N (checked on two adverts' own `validThrough`). The card gives no posting date.
`country`: PT where the place is a Portuguese district, «Açores», «Madeira» or «Todo o país»; the
country's own code where the card names a country instead; None, and counted, otherwise. The place
of the advert's `JobPosting` is not used: it can contradict the page (#2140).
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
from _open import Open, add_max_age, day, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _withheld import is_date, withheld_a_contact

HOST = "www.alertaemprego.pt"
BASE = f"https://{HOST}"
LIST_PATH = "/ver-ofertas-empregos"
LIST = BASE + LIST_PATH + "?job_searcher%5Bcompany%5D="
TRAINEE = BASE + LIST_PATH + "?job_searcher%5Bemployment_type%5D%5B%5D="   # 2: Trainee / Estágio; 5: Estágio IEFP
TRAINEE_TYPES = (2, 5)
MAX_UNREAD_IN_A_ROW = 3

CARD = re.compile(r'(?=<li class="job-listing)')
ID = re.compile(r'data-public-job-id="(\d+)"')
LINK = re.compile(r'<a class="job-title" href="(/ofertas/[^"?]*-(\d+))(?:\?[^"]*)?">\s*<h4>(.*?)</h4>', re.S)
EMPLOYER = re.compile(r'<span class="job-company">(.*?)</span>', re.S)
REGION = re.compile(r'<span class="job-region">(.*?)</span>', re.S)
META = re.compile(r'<div class="job-meta">(.*?)</div>', re.S)
EXPIRES = re.compile(r"Expira\s+(?:em\s+)?(hoje|amanhã|\d+)(?:\s+dias?)?\b", re.I)
EXPIRED = re.compile(r"\bExpir(?:ad[oa]|ou)\b", re.I)
STATED = re.compile(r'<span class="result_count">\s*(\d+)\s*Empregos?\b')
LISTING = '<div class="results_listing">'
# The pager's own links only: `og:url` in the page's head carries `&amp;p=N` too, the empty page included.
PAGES = re.compile(r'<a (?:rel="\w+" )?href="/ver-ofertas-empregos\?[^"]*[?&;]p=(\d+)"')
COMPANY_TYPES = re.compile(r'job_searcher_company_type"><label(.*?)</div></div>', re.S)
COUNT = re.compile(r">\((\d+)\)</a>")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# PT: nine digits beginning with 2, 3, 6, 7, 8 or 9, with or without 351; or any number with «+».
PHONE_RE = _withheld.phone(r"(?:(?:\+|00)\d(?:[\s().\-]{0,2}\d){7,13}|(?:\(?351\)?[\s.\-]?)?\(?[236789](?:[\s().\-]{0,2}\d){8})"
                           r"(?!\s*(?:€|eur))", not_after="€")

INTERN = re.compile(r"\best[áa]gi[oá]|\btrainee|\bintern(?:ship)?\b(?!\s+(?:audit|control|comm|sales))", re.I)
SEEKING = re.compile(r"^\W*(?:procuro|busco)\s+(?:um\s+)?(?:emprego|trabalho|est[áa]gio)|\bofere[çc]o-me\b", re.I)
TENDER = re.compile(r"^\W*(?:concurso\s+p[úu]blico|presta[çc][ãa]o\s+de\s+servi[çc]os\s+de|pedido\s+de\s+(?:or[çc]amento|proposta)s?"
                    r"|bolsas?\s+de\s+(?:estudo|investiga[çc][ãa]o|doutoramento)|bolseir[oa]\b)", re.I)
COURSE = re.compile(r"^\W*(?:cursos?|workshops?|forma[çc][ãa]o\s+(?:gratuita|financiada|certificada|modular|inicial)|p[óo]s-gradua[çc][ãa]o)\b", re.I)
ASIDE = (("looking for work", SEEKING), ("tender or grant", TENDER), ("course", COURSE))

DISTRICTS = frozenset(("Aveiro", "Beja", "Braga", "Bragança", "Castelo Branco", "Coimbra", "Évora", "Faro", "Guarda", "Leiria",
                       "Lisboa", "Portalegre", "Porto", "Santarém", "Setúbal", "Viana do Castelo", "Vila Real", "Viseu",
                       "Madeira", "Açores", "Todo o país", "Portugal"))
# The names are the options of the site's own country filter.
COUNTRIES = {
    "Alemanha": "DE", "Andorra": "AD", "Áustria": "AT", "Bélgica": "BE", "Bulgária": "BG", "Croácia": "HR", "Chipre": "CY",
    "Dinamarca": "DK", "Eslováquia": "SK", "Eslovénia": "SI", "Espanha": "ES", "Estónia": "EE", "Finlândia": "FI", "França": "FR",
    "Gibraltar": "GI", "Grécia": "GR", "Guernsey": "GG", "Hungria": "HU", "Irlanda": "IE", "Islândia": "IS", "Itália": "IT",
    "Jersey": "JE", "Letónia": "LV", "Liechtenstein": "LI", "Lituânia": "LT", "Luxemburgo": "LU", "Malta": "MT", "Mónaco": "MC",
    "Noruega": "NO", "Países Baixos": "NL", "Polónia": "PL", "Reino Unido": "GB", "República Checa": "CZ", "Roménia": "RO",
    "Suécia": "SE", "Suíça": "CH", "Turquia": "TR", "Ucrânia": "UA", "Angola": "AO", "Moçambique": "MZ", "Cabo Verde": "CV",
    "Guiné-Bissáu": "GW", "São Tomé e Príncipe": "ST", "Timor-Leste": "TL", "Brasil": "BR", "Macau": "MO", "Marrocos": "MA",
    "África do Sul": "ZA", "Emirados Árabes Unidos": "AE", "Arábia Saudita": "SA", "Quatar": "QA", "Estados Unidos": "US",
    "Canadá": "CA", "Austrália": "AU", "Nova Zelândia": "NZ", "China": "CN", "Japão": "JP", "Índia": "IN", "Singapura": "SG",
    "México": "MX"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "closes", "internship",
        "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place", "closes"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[alertaemprego] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if (parts.netloc, parts.path) != (HOST, LIST_PATH):
        die(f"{url}: not the list of adverts — this adapter reads nothing else (#2140).", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)   # the host asks 10 s, and the longer wins


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "pt,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""   # one page of 157: named unread by the walk, never fatal to the rest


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


def country(place):
    if not place:
        return None
    if place in COUNTRIES:
        return COUNTRIES[place]
    codes = {"PT" if p in DISTRICTS else COUNTRIES.get(p) for p in (x.strip() for x in place.split(","))}
    return codes.pop() if len(codes) == 1 else None


def closes(meta, today):
    m = EXPIRES.search(text(meta))
    if not m:
        return None
    n = {"hoje": 0, "amanhã": 1}.get(m.group(1).lower())
    return (today + datetime.timedelta(days=int(m.group(1)) if n is None else n)).isoformat()


def cards(page, today):
    """(records, cards that could not be read)."""
    out, misread = [], 0
    for block in CARD.split(page)[1:]:
        block = block.split("</li>", 1)[0]
        ident, link = ID.search(block), LINK.search(block)
        raw = text(link.group(3)) if link else ""
        if not ident or not raw or link.group(2) != ident.group(1):
            misread += 1
            continue
        g = lambda rx: rx.search(block).group(1) if rx.search(block) else ""
        title, t1 = scrub(raw)
        employer, t2 = scrub(text(g(EMPLOYER)) or None)
        place = text(g(REGION)) or None
        took = ["title:" + t for t in t1] + ["employer:" + t for t in t2]
        url = BASE + link.group(1)
        if t1:   # the slug is cut from the title
            url = f"{BASE}/ofertas/{ident.group(1)}"
        rec = {"source": "alertaemprego", "country": country(place), "ledger_id": f"alertaemprego:{ident.group(1)}",
               "id": ident.group(1), "url": url, "title": title, "employer": employer, "place": place,
               "closes": closes(g(META), today), "internship": bool(INTERN.search(raw)), "withheld_fields": sorted(set(took)),
               "_closed": bool(EXPIRED.search(text(g(META)))), "_why": next((why for why, rx in ASIDE if rx.search(raw)), None)}
        if withheld_a_contact(took):
            rec["contacts_withheld"] = True
        out.append(rec)
    return out, misread


def by_company(page):
    """The sum of the list's own counters by type of company, or None."""
    m = COMPANY_TYPES.search(page)
    n = [int(x) for x in COUNT.findall(m.group(1))] if m else []
    return sum(n) or None


def internships(get, today):
    """(ids the two internship filters hold, filter pages that could not be read)."""
    ids, unread = set(), []
    for t in TRAINEE_TYPES:
        n = last = 1
        while n <= last:
            url = f"{TRAINEE}{t}" + ("" if n == 1 else f"&p={n}")
            code, page = get(url)
            s = STATED.search(page) if code == 200 else None
            got = cards(page, today)[0] if s else []
            if not s or (n == 1 and int(s.group(1)) and not got):
                unread.append(url)
                break
            ids |= {r["id"] for r in got}
            last = max([last] + [int(x) for x in PAGES.findall(page)]) if got else n
            n += 1
    return ids, unread


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = day(today) or today_utc()
    o = Open(today, max_age=a.max_age)
    trainee, trainee_unread = internships(get, today)
    for url in trainee_unread:
        note(f"{url}: internship filter not read — only titles flag an internship on this run")
    seen, n, last, stated, real, stop, ended = set(), 1, 1, None, None, None, False
    unread, in_a_row, aside, repeats, misread, pages = [], 0, dict.fromkeys((w for w, _ in ASIDE), 0), 0, 0, 0
    emitted = interns = no_country = no_employer = withheld = 0
    while not stop and not ended:
        if a.pages and n > a.pages:
            stop = f"stopped by --pages {a.pages}, the pager names {last}"
            break
        url = LIST + ("" if n == 1 else f"&p={n}")
        code, page = get(url)
        s = STATED.search(page) if code == 200 else None
        got, bad = cards(page, today) if s else ([], 0)
        misread += bad
        if n == 1:
            if not got:
                die(f"{url}: HTTP {code}, no card read — a refusal or a changed markup; a misreading, not an empty board.",
                    EXIT_REFUSED if code in (401, 403, 429) else EXIT_PARTIAL)
            stated, real = int(s.group(1)), by_company(page)
        if s and not got and not bad and LISTING in page and not PAGES.search(page):
            ended = True
            break
        if not got:
            unread.append(n)
            in_a_row += 1
            note(f"{url}: HTTP {code}, no card — not read, named here")
            if code in (401, 403, 429) or in_a_row >= MAX_UNREAD_IN_A_ROW or n >= last:
                stop = f"stopped at page {n} ({'the host refused' if code in (401, 403, 429) else 'pages unread'})"
            n += 1
            continue
        in_a_row = 0
        pages += 1
        last = max([last] + [int(x) for x in PAGES.findall(page)])
        for rec in got:
            if rec["id"] in seen:
                repeats += 1
                continue
            if a.limit and emitted >= a.limit:
                stop = f"stopped by --limit {a.limit} on page {n}"
                break
            seen.add(rec["id"])
            if rec["_why"]:
                aside[rec["_why"]] += 1
                continue
            if not o.keep(rec["closes"], closed=rec["_closed"]):
                continue
            rec["internship"] = rec["internship"] or rec["id"] in trainee
            interns += rec["internship"]
            no_country += not rec["country"]
            no_employer += not rec["employer"]
            withheld += bool(rec["withheld_fields"])
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            emitted += 1
        if n >= last and not stop:
            ended = True   # the pager's own last page still had cards
        n += 1
    short = bool(ended and real and len(seen) < 0.95 * real)
    if short:
        note(f"the walk ended after {len(seen)} adverts where the list's counters by type of company add up to {real}: "
             f"part of the list was not read.")
    gap = (f"the site states {stated}, but its own counters by type of company add up to {real if real else 'nothing readable'}; "
           f"its pager names {last} pages and those past the last card are empty")
    note(f"{pages} page(s) read{f', ended at page {n}' if ended else ''}, {len(unread)} unread{' ' + str(unread) if unread else ''}"
         f"{'; ' + stop if stop else ''}; {len(seen)} distinct advert(s), {repeats} repeat(s), {misread} card(s) misread; "
         f"**{emitted} emitted**, {interns} of them internships; set aside by title: "
         f"{', '.join(f'{v} {k}' for k, v in aside.items())}; {o.said()} Among the emitted: {no_country} with no established country, "
         f"{no_employer} with no employer, {withheld} with a contact withheld. {gap}.")
    if unread or misread or short or trainee_unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Alerta Emprego (Portugal): the list of adverts and its own pager, 10 s between requests.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the list to its last card (about 160 pages, half an hour)")
    s_.add_argument("--pages", type=int, help="stop after this many pages (said on the run line)")
    s_.add_argument("--limit", type=int, help="stop after this many adverts (said on the run line)")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
