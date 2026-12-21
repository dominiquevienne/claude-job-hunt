#!/usr/bin/env python3
"""TopTrabajos (`www.toptrabajos.com`), one board with an instance per country: each instance's
`/<cc>/empleos` list and the `?pagina=N` pager it writes; the cards of OTHER instances that a list
also shows are counted apart, never emitted under the wrong country.

  toptrabajos.py list --country AR [--limit N]
  toptrabajos.py list --country AR,CR,DO,EC,NI,PE,PY,GT,SV,BO,UY,VE,HN [--max-age 60]

THE RULES (#1996): Claude-User falls under `*`, and ClaudeBot under its own group; both allow
`/<cc>/empleos`. `/curriculum` is never asked. Every URL is guarded with `agents=("claude-user",)`.
2 s between requests.

THE ROUTE: the entry is the UNFILTERED `/<cc>/empleos` (search results name some instances with a
`?type=full_time` filter; the unfiltered list is the one that page links). It prints «N empleos
encontrados» and 20 cards `<div data-row="<id>">` a page, newest first, and writes `?pagina=N`.
The walk follows the pages written until none names a page not yet read; no number is composed.

THE OTHER INSTANCES: a list also shows adverts of other countries' instances (on `/ar/empleos`,
2026-12-09: 9 of 20 cards were `/ar/`, the rest `/ve/`, `/sv/`, `/co/`, `/mx/`, remote roles). The
walk keeps only `/<cc>/` cards, counts the rest by instance, and the run line sets
emitted + set aside against the board's own count.

THE RECORD comes from the card: title, employer and place («Aramayo & Asociados · Buenos Aires»),
salary and contract type as shown, and the posting date as shown — read around the «employer ·
place» span, because a card with a logo has no initials span, a featured one («vacante destacada»,
`featured`) adds an icon, and the date may be empty (then `posted` is null, emitted and counted) — («Hoy», «Ayer», «7 dic»,
«7 de dic»), read as `posted` (a month later than this one is last year's). `independent` is true
when the title says «independiente» — the board lists at-home gigs as adverts, and they are emitted
as it shows them. No advert page is opened. The board writes no close date, so an
advert posted more than `--max-age` days ago (60 by default) is counted apart and not emitted.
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

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.toptrabajos.com"
BASE = f"https://{HOST}"
# Instances exercised (#1996); the slug is the board's own path segment.
INSTANCES = {"AR": "ar", "CR": "cr", "DO": "do", "EC": "ec", "NI": "ni", "PE": "pe", "PY": "py", "GT": "gt", "SV": "sv", "BO": "bo", "UY": "uy", "VE": "ve", "HN": "hn"}
CARD = re.compile(r'<div data-row="([^"]+)"[^>]*>\s*<div[^>]*>\s*<a [^>]*?href="/([a-z]{2})/empleos/([^"/?#]+)"[^>]*>(.*?)</a>', re.S)
MONTHS = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6, "jul": 7, "ago": 8, "sep": 9, "set": 9,
          "oct": 10, "nov": 11, "dic": 12}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "salary_as_shown",
        "contract_as_shown", "posted_as_shown", "posted", "featured", "independent")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "toptrabajos", "host": "www.toptrabajos.com", "by": "terms", "clause": "Sección 9",
           "says": "se prohíbe el uso del sitio o su contenido: […] Para generar correo no deseado, suplantación de "
                   "identidad o rastreo automatizado no autorizado.",
           "means": "it is forbidden to use the site or its content […] to produce spam, identity theft or unauthorised "
                   "automated crawling",
           "at": "https://www.toptrabajos.com/blog/terminos-del-servicio/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[toptrabajos] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    if parts.path.startswith("/curriculum"):
        die(f"{url}: /curriculum is never asked (#1996)", EXIT_REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "es"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def posted(shown, today):
    s = (shown or "").strip().lower()
    if s == "hoy":
        return today
    if s == "ayer":
        return today - datetime.timedelta(days=1)
    m = re.fullmatch(r"(\d{1,2})\s+(?:de\s+)?([a-z]{3})[a-z.]*", s)
    if not m or m.group(2) not in MONTHS:
        return None
    mo = MONTHS[m.group(2)]
    try:
        return datetime.date(today.year - (1 if mo > today.month else 0), mo, int(m.group(1)))
    except ValueError:
        return None


def stated(page):
    m = re.search(r">\s*([\d.,]+)\s*</span>\s*empleos encontrados", page)
    return int(re.sub(r"[.,]", "", m.group(1))) if m else None


def cards(page, today):
    out = []
    for row, cc, slug, inner in CARD.findall(page):
        raw = re.findall(r"<span[^>]*>((?:[^<]|<!-- -->)*)</span>", inner)
        leaves = [text(x.replace("<!-- -->", "")) for x in raw]
        # [initials — absent when the card shows a logo —, title, "employer · place", salary, contract,
        # date]. Read from the «employer · place» leaf: the title is the leaf before it, salary,
        # contract and date the last three after it. The date leaf may be EMPTY, and a featured card
        # puts an icon (not a leaf) before the salary; a first version read the fields by position.
        # the «employer · place» leaf is the one React writes as `name<!-- --> · <!-- -->place`; a
        # title may hold « · » itself («Core Network Engineer (IMS/HSS) · Presencial San José»)
        at = next((k for k, x in enumerate(raw) if "<!-- --> · <!-- -->" in x), None)
        if at is None or at < 1 or len(leaves) - at - 1 < 3 or not leaves[at - 1]:
            out.append({"cc": cc, "id": row, "slug": slug, "title": None})
            continue
        title, where = leaves[at - 1], leaves[at]
        salary, contract, shown = leaves[-3:]
        emp, _, place = where.partition(" · ")
        d = posted(shown, today)
        out.append({"cc": cc, "id": row, "url": f"{BASE}/{cc}/empleos/{slug}", "title": title,
                    "employer": emp or None, "location": place or None, "salary_as_shown": salary or None,
                    "contract_as_shown": contract or None, "posted_as_shown": shown or None,
                    "posted": d.isoformat() if d else None, "featured": "vacante destacada" in inner,
                    "independent": "independiente" in title.lower()})
    return out


def pages_named(page):
    return {int(n) for n in re.findall(r'href="\?(?:[^"]*&amp;|[^"]*&)?pagina=(\d+)"', page)}


def walk(country, a, get, today):
    cc = INSTANCES[country]
    entry = f"{BASE}/{cc}/empleos"
    seen, emitted, dup, missed, unread, undated, old = set(), 0, 0, 0, [], 0, 0
    others = collections.Counter()
    todo, done, count = [1], set(), None
    while todo:
        n = todo.pop(0)
        done.add(n)
        url = entry if n == 1 else f"{entry}?pagina={n}"
        code, page = get(url)
        got = cards(page, today) if code == 200 else []
        if not got:
            if n == 1:
                note(f"{country}: {url}: HTTP {code}, no card — the markup changed; a misreading, not an empty board.")
                return "partial"
            unread.append(url)
            note(f"{country}: {url}: HTTP {code}, no card — not read, named here")
            continue
        if n == 1:
            count = stated(page)
        todo = sorted(set(todo) | (pages_named(page) - done))
        for c in got:
            if c["id"] in seen:
                dup += 1
                continue
            seen.add(c["id"])
            if c["cc"] != cc:
                others[c["cc"]] += 1
                continue
            if c["title"] is None:
                missed += 1
                continue
            if c["posted"] is None:
                undated += 1
            elif (today - datetime.date.fromisoformat(c["posted"])).days > a.max_age:
                old += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            rec = dict(c, source="toptrabajos", country=country, ledger_id=f"toptrabajos:{c['id']}")
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
    aside = sum(others.values())
    note(f"{country}: {len(done)} page(s) read as the pager wrote them, {len(unread)} unread; {len(seen)} distinct card(s) "
         f"({dup} repeated); set aside: {aside} of other instances ({', '.join(f'/{k}/ {v}' for k, v in others.most_common()) or 'none'}), "
         f"{old} posted more than {a.max_age} days ago, {missed} card(s) that do not read; {undated} with no readable date (emitted, `posted` null); "
         f"**{emitted} emitted**; " + ("the board states no total" if count is None else f"the board states «{count} empleos encontrados»")
         + ("" if count is None or count == emitted + aside + missed + old else f" (emitted + set aside = {emitted + aside + missed + old})") + ".")
    if unread or missed:
        return "partial"
    return "ok" if emitted else "empty"


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    asked = [c.strip().upper() for c in a.country.split(",") if c.strip()]
    bad = [c for c in asked if c not in INSTANCES]
    if bad:
        die(f"unknown instance(s) {', '.join(bad)}; exercised: {', '.join(INSTANCES)}")
    results = [walk(c, a, get, today) for c in asked]
    if all(r == "empty" for r in results):
        sys.exit(EXIT_BROKEN)
    if any(r in ("partial", "empty") for r in results):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="TopTrabajos: each instance's list and the pager it writes.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk /<cc>/empleos and every ?pagina=N it writes")
    s_.add_argument("--country", required=True, help=f"one or more of {','.join(INSTANCES)}, comma-separated")
    s_.add_argument("--max-age", type=int, default=60, help="the board writes no close date: adverts posted more than N days ago are counted, not emitted (60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
