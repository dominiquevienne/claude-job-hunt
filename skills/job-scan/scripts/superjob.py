#!/usr/bin/env python3
"""SuperJob (`www.superjob.ru`) — a Russian job board outside the HeadHunter network, read on the one search page its rules leave open: 40 cards against the figure the page states, **a declared sample that the rules, not we, bound**.

  superjob.py list [--limit N]

NOT THE HEADHUNTER NETWORK: the owner excluded the HeadHunter network on 14.09 by its
hosts (`hh.md`: `hh.ru`, `zarplata.ru`, `rabota.by`…). This host is not among them and
its pages name no `hh.ru` host.

THE RULES BOUND THE READING: `User-agent: *` allows `/vacancy/search/$` and refuses
`/vacancy/search/*` and `/*?*`; only topic pages (`*.html?page*` — filters such as «без
опыта», not the list) are paged. **The second page of the search is refused in writing**,
so one page is read and the walk never goes further. Nothing is composed around it.

THE PAGE: `/vacancy/search/` — on 2026-12-08 «Поиск работы в Москве. 11212 вакансий»: the
region the site serves by default (Moscow), 40 cards. Each card's title links
`/vakansii/<slug>-<id>.html`; the pay is `f-test-text-company-item-salary`; the badges are
`f-test-badge` (employment, «Отклик без резюме»); the employer is the text link to
`/clients/<slug>-<id>.html`; the place is the first plain line of the card that is not a
label — a metro station, a city, a region or a full street address.

THE WITNESS: the title's «N вакансий» is printed beside the 40 read — never a ratio
taken as coverage, never a total rebuilt.

THE RECORD: id, address, title, pay (as printed), employer, badges, and `place` — **the
first comma-separated part of the place line only** («Москва», «Московская область»,
«Марьина роща»): the street and the house never leave. **The card's partly masked
phone number and its description are never emitted; no advert page is opened.**
Requests go through `_gated` (#1607).

Measured for #1780, 2026-12-08 15:03–15:47 UTC.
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

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.superjob.ru"
BASE = "https://www.superjob.ru"
SEARCH = BASE + "/vacancy/search/"
CARD = re.compile(r'<a [^>]*href="https://www\.superjob\.ru/vakansii/([a-z0-9-]+)-(\d+)\.html"[^>]*>([^<]+)</a>')
SALARY = re.compile(r'f-test-text-company-item-salary">(.*?)</div>', re.S)
BADGE = re.compile(r'<span class="[^"]*f-test-badge[^"]*">(.*?)</span>', re.S)
EMPLOYER = re.compile(r'<a [^>]*href="/clients/[a-z0-9-]+-\d+\.html"[^>]*>([^<]+)</a>')
LINE = re.compile(r'<span class="_3aLuv[^"]*">(.*?)</span>', re.S)
LABELS = re.compile(r"^(?:Проверенный работодатель|Ищем кандидата из|Добавить в избранное|₽)")
STATED = re.compile(r"<title>[^<]*?(\d[\d\s\xa0]*)\s*ваканси", re.S)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the cards of the
# run of 2026-12-08 (the employer was missing on 1 card of 40, the place on none).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "pay", "place"), "sweep": ("list",)}


REFUSED = {"board": "superjob", "host": "www.superjob.ru", "by": "terms", "clause": "«Лицензиат не вправе»",
           "says": "использовать при работе с Пользовательской версией Базы данных SuperJob автоматизированные программные "
                   "средства любого происхождения для доступа к ней за пределами прав, предоставленных по настоящему "
                   "Лицензионному соглашению, в том числе осуществлять действия по несанкционированному извлечению Базы "
                   "данных SuperJob, используя внешне применяемое программное обеспечение",
           "means": "the licensee may not use automated software of any origin to access the user version of the SuperJob "
                   "database beyond the rights this licence grants, nor extract the SuperJob database without authorisation "
                   "with external software",
           "note": "the same text grants a registered job seeker the right to extract adverts for their own search, naming SuperJob; this plugin reads without an account, so the doubt is read prudently",
           "at": "https://www.superjob.ru/info/applicant_oferta.html", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[superjob] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def get(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    bare = re.sub(r"<[^>]+>", " ", (markup or "").replace("<!-- -->", ""))
    return re.sub(r"\s+", " ", htmlmod.unescape(bare).replace("\xa0", " ")).strip() or None


def cards(body):
    out, seen = [], set()
    found = list(CARD.finditer(body or ""))
    for i, m in enumerate(found):
        vid = m.group(2)
        if vid in seen:
            continue
        seen.add(vid)
        blk = body[m.end():found[i + 1].start() if i + 1 < len(found) else m.end() + 20000]
        sal, emp = SALARY.search(blk), EMPLOYER.search(blk)
        lines = [t for t in (text(x) for x in LINE.findall(blk)) if t and not LABELS.match(t)]
        place = lines[0].split(",")[0].strip() if lines else None
        out.append({
            "source": "superjob", "country": "RU", "ledger_id": f"superjob:{vid}", "id": vid,
            "url": f"{BASE}/vakansii/{m.group(1)}-{vid}.html",
            "title": text(m.group(3)),
            "pay": text(sal.group(1)) if sal else None,
            "employer": text(emp.group(1)) if emp else None,
            "badges": [t for t in (text(b) for b in BADGE.findall(blk)) if t],
            "place": place or None,
        })
    return out


def cmd_list(a):
    code, body = get(SEARCH)
    if code != 200:
        die(f"{SEARCH}: HTTP {code}")
    found = cards(body)
    if not found and "f-test-text-company-item-salary" not in (body or ""):
        die(f"{SEARCH}: HTTP 200 and no vacancy card — the page changed shape.", EXIT_PARTIAL)
    for r in found[:a.limit] if a.limit else found:
        print(json.dumps(r, ensure_ascii=False))
    s = STATED.search(body or "")
    stated = int(re.sub(r"\D", "", s.group(1))) if s else None
    note(f"the one search page the rules leave open: **{len(found)} vacancy card(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + " — **A SAMPLE**: `/vacancy/search/*` and `/*?*` are refused in writing; the next page is never asked.")
    if stated is not None:
        note(f"the page states «{stated} вакансий» — printed beside the {len(found)} read, compared with nothing.")
    else:
        note("the page stated no figure" + ("; a zero here has no witness." if not found else "."))   # #2366
    if stated == 0 and not found:
        note(stated_zero("the page's title states 0 vacancies"))   # #2366


def main():
    p = argparse.ArgumentParser(description="SuperJob (Russia, not the HeadHunter network) — the one search page its rules leave open, a declared sample; no advert page, no phone, no street address.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first search page (40 cards)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
