#!/usr/bin/env python3
"""Russia, Раберу (`raberu.ru`) — vacancies by city, optionally by specialisation, against the count each list
states (#2797). OFF BY DEFAULT: the site's user agreement forbids scripts and parsers (§ 4.2.2).

  raberu.py list --city moscow [--spec barista] [--pages 40] [--limit N]

THE ROUTE: `/<city>/vacancies` and `/<city>/vacancies/<spec>`, pages `?page=N` — rendered on the server (Nuxt). Each
page carries a schema.org `ItemList` (`numberOfItems` = the count the heading states, «Найдено 11 244 вакансии в
Москве»; the page's vacancies as `url` + `name`) and the Nuxt payload with each vacancy's company, city, salary and
publication time. The run follows the pager's link to the next page only.

THE SITE'S OWN CEILING: past its 40th page, the site answers with page 1 (measured 2026-12-23: `?page=41` lands
on `/moscow/vacancies`). A page that brings nothing new ends the run, and the run says how many of the stated count
the site let it read — narrow with `--spec` to read a list whole.

THE RECORD: id, address (never opened), title, company (None when the vacancy is anonymous), city, metro, salary
bounds and their period, schedule, employment, experience, specialisation, the day of publication. **The recruiter's
name, telephone and e-mail sit in the payload and are not kept** (`withheld_fields`, `contacts_withheld`).

THE RULES (2026-12-23): `User-agent: *` leaves these paths and `?page=` open; it refuses the filter and sort
parameters, which this script never sends.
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

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact

HOST = "raberu.ru"
MAX_PAGES = 40
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+){0,8}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the reading of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place"), "sweep": ("list",)}

REFUSED = {"board": "raberu", "host": "raberu.ru", "by": "terms", "clause": "§ 4.2.2",
           "says": "использовать программы, скрипты, боты, парсеры, краулеры и иные автоматизированные средства для "
                   "сканирования страниц Сайта и извлечения данных о вакансиях (наименование должности, описание, "
                   "условия, контакты работодателя, заработная плата и иные сведения)",
           "means": "the user may not use programs, scripts, bots, parsers, crawlers or other automated means to scan the "
                    "Site's pages and extract data about vacancies (job title, description, conditions, the employer's "
                    "contacts, salary and other information).",
           "note": "§ 4.2.7 of the same agreement forbids automated data collection (parsing, scraping, bots) without "
                   "Raberu's prior written consent, and § 7.2 of /info/terms forbids collecting data with parsing and "
                   "scraping programs and any software other than browsers and the built-in search",
           "at": "https://raberu.ru/info/user-agreement", "read": "2026-12-23"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[raberu] {msg}", file=sys.stderr)


def list_url(city, spec=None, n=1):
    return f"https://{HOST}/{city}/vacancies" + (f"/{spec}" if spec else "") + (f"?page={n}" if n > 1 else "")


def is_list(url):
    """A city's list, or a specialisation's, or one of their pages — nothing else is ever asked."""
    return re.fullmatch(rf"https://{re.escape(HOST)}/{SLUG.pattern}/vacancies(?:/{SLUG.pattern})?(?:\?page=[1-9]\d{{0,3}})?",
                        url or "") is not None


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a vacancy list of {HOST} — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def item_list(body):
    """`(stated, [(id, url, name)])` from the page's schema.org ItemList, or `(None, [])`."""
    for raw in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', body or "", re.S):
        try:
            g = json.loads(raw)
        except ValueError:
            continue
        for n in (g.get("@graph") or [g]) if isinstance(g, dict) else []:
            if isinstance(n, dict) and n.get("@type") == "ItemList" and isinstance(n.get("numberOfItems"), int):
                out = []
                for e in n.get("itemListElement") or []:
                    m = re.fullmatch(rf"https://{re.escape(HOST)}/{SLUG.pattern}/vacancy/([0-9a-f-]{{36}})", str(e.get("url") or ""))
                    out.append((m.group(1) if m else None, e.get("url"), (str(e.get("name") or "").strip() or None)))
                return n["numberOfItems"], out
    return None, []


def payload(body):
    """The Nuxt payload's vacancies, resolved, by id."""
    m = re.search(r'<script[^>]*id="__NUXT_DATA__"[^>]*>(.*?)</script>', body or "", re.S)
    try:
        d = json.loads(m.group(1)) if m else []
    except ValueError:
        return {}
    if not isinstance(d, list):
        return {}

    def at(i, depth=0):
        if not isinstance(i, int) or not 0 <= i < len(d) or depth > 6:
            return None
        v = d[i]
        if isinstance(v, dict):
            return {k: at(j, depth + 1) for k, j in v.items()}
        if isinstance(v, list):
            if len(v) == 2 and v[0] in ("Reactive", "ShallowReactive", "Ref", "ShallowRef"):
                return at(v[1], depth)
            return [at(j, depth + 1) for j in v]
        return v
    out = {}
    for i, v in enumerate(d):
        if isinstance(v, dict) and "publicId" in v and "title" in v and "manager" in v:
            o = at(i)
            if isinstance(o.get("id"), str):
                out[o["id"]] = o
    return out


def name_of(o, k):
    v = (o or {}).get(k)
    return (str(v.get("name") or v.get("title") or "").strip() or None) if isinstance(v, dict) else None


def record(ident, url, name, o):
    o = o or {}
    company = None if o.get("isAnonymous") else name_of(o, "company")
    mgr = o.get("manager") if isinstance(o.get("manager"), dict) else {}
    withheld = []
    if mgr.get("name"):
        withheld.append("manager:name")
    if mgr.get("phone"):
        withheld.append("manager:phone")
    if mgr.get("email"):
        withheld.append("manager:e-mail")
    published = str(o.get("publishedAt") or "")
    r = {
        "source": "raberu", "ledger_id": f"raberu:{ident}", "id": ident, "public_id": o.get("publicId"), "url": url,
        "title": (str(o.get("title") or "").strip() or name), "employer": company,
        "place": name_of(o, "city"), "metro": name_of(o, "metro"), "country": "RU",
        "salary_min": o.get("salaryMin"), "salary_max": o.get("salaryMax"), "salary_currency": "RUB" if o.get("salaryMin") or o.get("salaryMax") else None,
        "salary_period": o.get("paymentPeriod"),
        "salary_basis": o.get("paymentFormat"), "schedule": o.get("schedule"), "employment": o.get("employment"),
        "experience": o.get("experience"), "specialisation": name_of(o, "specialization"),
        "posted": published[:10] if re.match(r"\d{4}-\d{2}-\d{2}", published) else None,
        "withheld_fields": withheld,
    }
    if withheld_a_contact(withheld):
        r["contacts_withheld"] = True
    return r


def next_page(body, city, spec, n):
    want = list_url(city, spec, n + 1)
    path = want[len(f"https://{HOST}"):]
    for h in re.findall(r'href="([^"]+)"', body or ""):
        h = htmlmod.unescape(h)
        if h == path or h == want:
            return want
    return None


def cmd_list(a, get=fetch):
    city, spec = (a.city or "").strip(), (a.spec or "").strip() or None
    if not SLUG.fullmatch(city) or (spec is not None and not SLUG.fullmatch(spec)):
        die("--city (and --spec): the slug of the site's own address, e.g. `moscow`, `barista`.", EXIT_REFUSED)
    url = list_url(city, spec)
    out, seen, broken, n, total, how = [], set(), 0, 0, None, "end"
    while url:
        if n >= a.pages:
            how = "bound"
            break
        n += 1
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        stated, items = item_list(body)
        if stated is None:
            die(f"{url}: HTTP 200 and no vacancy list (schema.org ItemList) — the page changed, or a challenge was served.")
        if n == 1:
            total = stated
            if total and not items:
                die(f"{url}: HTTP 200, the site states {total} and the list carries no vacancy — the markup changed.")
        new = 0
        full = payload(body)
        for ident, link, name in items:
            if ident is not None and ident in seen:
                continue
            new += 1
            if ident is None or not name:
                broken += 1
                continue
            seen.add(ident)
            out.append(record(ident, link, name, full.get(ident)))
        if n > 1 and not new:
            how = "ceiling"
            break
        url = next_page(body, city, spec, n)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{city}{'/' + spec if spec else ''}: {len(out)} vacancy(ies) read on {n} page(s), the site states {total}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} vacancy(ies) in the list without their own address or title.")
        sys.exit(EXIT_PARTIAL)
    if how == "bound":
        note(f"stopped at the --pages bound ({a.pages}) with a next page still linked.")
        return
    if how == "ceiling":
        note(f"page {n} brought nothing new: the site serves no page past {n - 1}, so {len(out)} of the {total} it "
             f"states are readable here — narrow the list with --spec to read it whole.")
        return
    if len(out) < total:
        note(f"{total - len(out)} fewer than the site states.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Russia, Raberu: a city's vacancies, optionally a specialisation's. "
                                            "Off by default (terms § 4.2.2).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies of a city (and specialisation), against the count the site states")
    s_.add_argument("--city", required=True)
    s_.add_argument("--spec")
    s_.add_argument("--pages", type=int, default=MAX_PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
