#!/usr/bin/env python3
"""Hacesfalta (`www.hacesfalta.org`, Spain): paid posts in NGOs and the third sector, read on
`/oportunidades/remuneradas/`, its pager, and each advert once for its dates.

  hacesfalta.py list [--pages N] [--limit N] [--max-age DAYS]

THE RULES (#2179): `*` refuses the accounts (`/usuarios`), `/voluntario`, `/denuncia` and the answer
forms (`/oportunidades/*/interes*`). The list, its pages and the adverts are open. Every URL is
guarded on its exact address. The adapter itself refuses whatever is not under
`/oportunidades/remuneradas/`: **volunteering (`/oportunidades/voluntariado/`) is never read.**

THE ROUTE

`/oportunidades/remuneradas/`, then the pager's own `Default.aspx?pageIndex=N&volver=&fOrden=
FechaPubli&fOrdenDir=Desc`, 6 cards a page, newest first. The pager names five pages and
an arrow to the next five; the walk ends on the page after which it names none. No total is written for the reader (the page shows the unfilled
template «{{numResultados}} oportunidades»), **but the page's own data says it: `"NumResultados":562`
on 2026-12-10**; the run line gives that figure. The declared sitemap is two years old and is not read.

A card has no date, so each advert is opened once: its `JobPosting` gives `datePosted`, `validThrough`
and the town; its labels give the level, the kind of contract, the duration and the pay. On its last
day the site serves an advert without its `JobPosting`; the closing day it shows is then read, and the
posting date is missing. About 100 pages and 560 adverts at 2 s each: some 25 minutes.

THE EMPLOYER comes from the card only. Where the card leaves the organisation blank, the advert's
`JobPosting` names the board itself («Fundación Hazloposible»): that is not the employer, so it is
never used; `employer` is None and counted.

INTERNSHIPS are emitted, flagged (`internship: true` on the site's own level «Becario /prácticas», its
contract «Prácticas», its category «Becas / Prácticas», or an explicit title) and counted. A post the
site itself labels «No remunerada» inside this section keeps that word in `salary`, and is counted.

The same adverts can reach the national portal (`empleate.md`): never add the two up.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _ldjson
from _decode import decode_body
from _open import Open, add_max_age, day, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _withheld import is_date, withheld_a_contact

HOST = "www.hacesfalta.org"
BASE = f"https://{HOST}"
SECTION = "/oportunidades/remuneradas/"
LIST = BASE + SECTION
PAGE = LIST + "Default.aspx?pageIndex={}&volver=&fOrden=FechaPubli&fOrdenDir=Desc"
MAX_UNREAD_IN_A_ROW = 5

CARD = re.compile(r'(?=<div id="cphContenido_ListaOportunidades_rptOportunidades_marcoItem_\d+")')
# `/becasypracticas/detalle/`: the few adverts the site badges «Becas», internships inside the same list.
TITLE = re.compile(r'<a href="(/oportunidades/remuneradas/(?:becasypracticas/)?detalle/[^"]*/(\d+))" id="[^"]*_lkTitulo_\d+">(.*?)</a>', re.S)
# «ACCEM, Asociación | España(Murcia)»; some adverts leave the organisation's side of the bar empty.
EMPLOYER = re.compile(r'<p class="color-gray-400 pb-0[^"]*">\s*(?:<a [^>]*id="[^"]*_aOng_\d+"[^>]*>(.*?)</a>)?\s*\|\s*([^<(]*?)\s*(?:\(([^<]*)\)\s*)?</p>', re.S)
BADGE = re.compile(r'<span class="badge [^>]*style="max-width[^>]*>([^<]*)</span>')
TOTAL = re.compile(r'"NumResultados":(\d+)')
# The pager shows five pages and an arrow to the next five: the last window has no arrow, so every
# page it names counts, arrow included.
PAGES = re.compile(r'class="page-link[^"]*"[^>]*href="/oportunidades/remuneradas/Default\.aspx\?pageIndex=(\d+)&'
                   r'|href="/oportunidades/remuneradas/Default\.aspx\?pageIndex=(\d+)&[^"]*" id="cphContenido_rptPag_')
CURRENT = re.compile(r'class="page-item active"><a class="page-link" href="#">(\d+)</a>')
LABEL = re.compile(r'<p class="fs-6 fw-bold mt-4 mb-1">\s*([^<:]+):\s*</p>\s*([^<]*)')
LIMIT = re.compile(r"Fecha límite Inscripción</span></div>.*?<span>\s*(\d{2})/(\d{2})/(\d{4})", re.S)
PROVINCE = re.compile(r'id="cphContenido_filaProvEsp".*?color-gray-400[^"]*">\s*<span>([^<]*)</span>', re.S)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# ES: nine digits beginning with 6, 7, 8 or 9, with or without 34; or any number with «+».
PHONE_RE = _withheld.phone(r"(?:(?:\+|00)\d(?:[\s().\-]{0,2}\d){7,13}|(?:\(?34\)?[\s.\-]?)?\(?[6789](?:[\s().\-]{0,2}\d){8})"
                           r"(?!\s*(?:€|eur))", not_after="€")

INTERN = re.compile(r"\bbecari[oa]|\bpr[áa]cticas\s+(?:en|de|para|remuneradas|profesionales|curriculares|extracurriculares)\b"
                    r"|^\W*(?:alumn\w+\S*\s+(?:en|de)\s+)?pr(?:[áa]cticas|[àa]ctiques)\b|\btrainee", re.I)
VOLUNTEER = re.compile(r"^\W*(?:voluntari[oa]s?\b|voluntariado\b)", re.I)
TENDER = re.compile(r"^\W*(?:licitaci[óo]n|concurso\s+p[úu]blico|solicitud\s+de\s+(?:ofertas|presupuestos?)"
                    r"|convocatoria\s+de\s+(?:subvenci|ayudas|proyectos)|t[ée]rminos\s+de\s+referencia)", re.I)
COURSE = re.compile(r"^\W*(?:cursos?|m[áa]ster|talleres?|taller|webinar|certificado\s+de\s+profesionalidad)\b", re.I)
ASIDE = (("volunteering", VOLUNTEER), ("tender or call", TENDER), ("course", COURSE))

# The country as the site writes it, in Spanish. A name that is not here: None, and counted.
COUNTRIES = {
    "España": "ES", "Andorra": "AD", "Portugal": "PT", "Francia": "FR", "Alemania": "DE", "Bélgica": "BE", "Italia": "IT",
    "Reino Unido": "GB", "Irlanda": "IE", "Suiza": "CH", "Países Bajos": "NL", "Holanda": "NL", "Luxemburgo": "LU", "Grecia": "GR",
    "Ucrania": "UA", "Polonia": "PL", "Rumanía": "RO", "Turquía": "TR", "Cuba": "CU", "Haití": "HT", "República Dominicana": "DO",
    "México": "MX", "Guatemala": "GT", "Honduras": "HN", "El Salvador": "SV", "Nicaragua": "NI", "Costa Rica": "CR", "Panamá": "PA",
    "Colombia": "CO", "Venezuela": "VE", "Ecuador": "EC", "Perú": "PE", "Bolivia": "BO", "Paraguay": "PY", "Chile": "CL",
    "Argentina": "AR", "Uruguay": "UY", "Brasil": "BR", "Estados Unidos": "US", "Marruecos": "MA", "Argelia": "DZ", "Túnez": "TN",
    "Mauritania": "MR", "Senegal": "SN", "Gambia": "GM", "Malí": "ML", "Níger": "NE", "Burkina Faso": "BF", "Costa de Marfil": "CI",
    "Guinea-Bissau": "GW", "Guinea Ecuatorial": "GQ", "Cabo Verde": "CV", "Camerún": "CM", "Chad": "TD", "Etiopía": "ET",
    "Kenia": "KE", "Uganda": "UG", "Ruanda": "RW", "Tanzania": "TZ", "Mozambique": "MZ", "Malawi": "MW", "Madagascar": "MG",
    "Angola": "AO", "Sudáfrica": "ZA", "Egipto": "EG", "Jordania": "JO", "Líbano": "LB", "Palestina": "PS", "Irak": "IQ", "Siria": "SY",
    "India": "IN", "Nepal": "NP", "Bangladesh": "BD", "Filipinas": "PH", "Camboya": "KH"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "category", "level", "contract",
        "duration", "salary", "posted", "closes", "internship", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "closes"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hacesfalta] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST or not parts.path.startswith(SECTION):
        die(f"{url}: not under {SECTION} — this adapter reads the paid posts and nothing else (#2179).", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "es,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""   # one request of some 650: named unread, never fatal to the rest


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


def cards(page):
    """(records without their dates, cards that could not be read)."""
    out, misread = [], 0
    for block in CARD.split(page)[1:]:
        link, who = TITLE.search(block), EMPLOYER.search(block)
        raw = text(link.group(3)) if link else ""
        if not raw or not who:
            misread += 1
            continue
        title, t1 = scrub(raw)
        employer, t2 = scrub(text(who.group(1)) or None)
        took = ["title:" + t for t in t1] + ["employer:" + t for t in t2]
        badges = [text(b) for b in BADGE.findall(block)]
        # the slug is cut from the title; without it the address still names the advert by its number
        rec = {"source": "hacesfalta", "country": COUNTRIES.get(text(who.group(2))), "ledger_id": f"hacesfalta:{link.group(2)}",
               "id": link.group(2), "url": None if t1 else BASE + link.group(1), "title": title, "employer": employer,
               "place": text(who.group(3)) or None, "category": badges[0] if badges else None,
               "withheld_fields": sorted(set(took)), "_href": BASE + link.group(1), "_badges": badges, "_raw": raw,
               "_why": next((why for why, rx in ASIDE if rx.search(raw)), None)}
        if withheld_a_contact(took):
            rec["contacts_withheld"] = True
        out.append(rec)
    return out, misread


def advert(page):
    """What the advert's own page adds, or None where it holds neither a `JobPosting` nor a closing day.
    On its last day the site serves an advert without its `JobPosting`: the day and labels are still shown."""
    got, shown = _ldjson.postings(page), LIMIT.search(page)
    if not got and not shown:
        return None
    p = got[0] if got else {}
    until = day(p.get("validThrough"))
    if not until and shown:
        until = day("-".join(reversed(shown.groups())))
    towns = []
    where = p.get("jobLocation")
    for loc in where if isinstance(where, list) else [where]:
        at = (loc or {}).get("address") if isinstance(loc, dict) else None
        town = text((at or {}).get("addressRegion") or (at or {}).get("addressLocality")) if isinstance(at, dict) else ""
        if town and town != "Ámbito Provincial" and town not in towns:   # «provincial scope», no place named
            towns.append(town)
    shown_at = PROVINCE.search(page)
    if not towns and shown_at and text(shown_at.group(1)) not in ("", "Ámbito Provincial"):
        towns.append(text(shown_at.group(1)))
    says = {text(k): text(v) for k, v in LABEL.findall(page)}
    posted = day(p.get("datePosted"))
    return {"posted": posted.isoformat() if posted else None, "closes": until.isoformat() if until else None,
            "place": "; ".join(towns) or None, "level": says.get("Nivel") or None, "contract": says.get("Tipo de contrato") or None,
            "duration": says.get("Duración") or None, "salary": says.get("Salario") or None}


def is_internship(rec):
    return bool("ecario" in (rec.get("level") or "") or rec.get("contract") == "Prácticas"
                or any(re.search(r"Becas\b", b) for b in rec["_badges"]) or INTERN.search(rec["_raw"]))


def cmd_list(a, get=None, today=None):
    get = get or fetch
    o = Open(day(today) or today_utc(), max_age=a.max_age)
    seen, n, stated, stop, ended = set(), 1, None, None, False
    unread, in_a_row, aside, repeats, misread, pages = [], 0, dict.fromkeys((w for w, _ in ASIDE), 0), 0, 0, 0
    ads_unread, ads_refused = [], []
    c = dict.fromkeys(("emitted", "internship", "unpaid", "no_country", "no_employer", "no_posted", "no_contract", "withheld"), 0)
    while not stop and not ended:
        if a.pages and n > a.pages:
            stop = f"stopped by --pages {a.pages}"
            break
        url = LIST if n == 1 else PAGE.format(n)
        code, page = get(url)
        got, bad = cards(page) if code == 200 else ([], 0)
        misread += bad
        if n == 1 and not got:
            die(f"{url}: HTTP {code}, no card read — a refusal or a changed markup; a misreading, not an empty board.",
                EXIT_REFUSED if code in (401, 403, 429) else EXIT_PARTIAL)
        here = CURRENT.search(page)
        if not got or not here or int(here.group(1)) != n:
            unread.append(n)
            in_a_row += 1
            note(f"{url}: HTTP {code}, {'no card' if not got else 'the pager does not say page ' + str(n)} — not read, named here")
            if code in (401, 403, 429) or in_a_row >= MAX_UNREAD_IN_A_ROW:
                stop = f"stopped at page {n} ({'the host refused' if code in (401, 403, 429) else 'pages unread in a row'})"
            n += 1
            continue
        in_a_row = 0
        pages += 1
        t = TOTAL.search(page)
        stated = int(t.group(1)) if t else stated
        for rec in got:
            if rec["id"] in seen:
                repeats += 1
                continue
            if a.limit and c["emitted"] >= a.limit:
                stop = f"stopped by --limit {a.limit} on page {n}"
                break
            seen.add(rec["id"])
            if rec["_why"]:
                aside[rec["_why"]] += 1
                continue
            try:
                code, ad = get(rec["_href"])
            except SystemExit as e:   # a slug that begins with «interes» falls under `/oportunidades/*/interes*`
                if e.code != EXIT_REFUSED:
                    raise
                code, ad = None, ""
                ads_refused.append(rec["id"])
            more = advert(ad) if code == 200 else None
            if not more and code is not None:
                ads_unread.append(rec["id"])
                note(f"{rec['ledger_id']}: HTTP {code}, neither a `JobPosting` nor a closing day — dates not read; the card is emitted without them")
            rec.update({k: v for k, v in (more or {}).items() if v})
            if not o.keep(rec.get("closes"), rec.get("posted")):
                continue
            rec["internship"] = is_internship(rec)
            c["internship"] += rec["internship"]
            c["unpaid"] += rec.get("salary") == "No remunerada"
            c["no_country"] += not rec["country"]
            c["no_employer"] += not rec["employer"]
            c["no_posted"] += not rec.get("posted")
            c["no_contract"] += not rec.get("contract")
            c["withheld"] += bool(rec["withheld_fields"])
            print(json.dumps({k: rec.get(k) for k in KEEP if k in rec or k != "contacts_withheld"}, ensure_ascii=False))
            c["emitted"] += 1
        ended = not stop and max([0] + [int(x or y) for x, y in PAGES.findall(page)]) <= n
        n += 1
    short = bool(ended and stated and len(seen) < 0.95 * stated)
    gap = (f"no total is written for the reader; the page's own data says {stated}, "
           f"{abs(stated - len(seen))} {'more' if stated >= len(seen) else 'fewer'} than read" if stated is not None
           else "no total is stated")
    note(f"{pages} page(s) read{', to the end of the pager' if ended else ''}, {len(unread)} unread{' ' + str(unread) if unread else ''}"
         f"{'; ' + stop if stop else ''}; {len(seen)} distinct advert(s), {repeats} repeat(s), {misread} card(s) misread; "
         f"{len(ads_unread)} advert page(s) unread{' ' + str(ads_unread[:10]) if ads_unread else ''}, "
         f"{len(ads_refused)} closed to us by the rules; **{c['emitted']} emitted**, {c['internship']} of them internships, "
         f"{c['unpaid']} labelled «No remunerada» by the site; set aside by title: {', '.join(f'{v} {k}' for k, v in aside.items())}; "
         f"{o.said()} Among the emitted: {c['no_country']} with no established country, {c['no_employer']} whose card names no organisation, "
         f"{c['no_posted']} with no posting date, {c['no_contract']} with no kind of contract, "
         f"{c['withheld']} with a contact withheld. {gap}. Volunteering is never read.")
    if unread or misread or ads_unread or short:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Hacesfalta (Spain): the paid posts of NGOs, each advert opened once for its dates.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /oportunidades/remuneradas/ to the end of its pager (about 25 minutes)")
    s_.add_argument("--pages", type=int, help="stop after this many pages (said on the run line)")
    s_.add_argument("--limit", type=int, help="stop after this many adverts (said on the run line)")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
