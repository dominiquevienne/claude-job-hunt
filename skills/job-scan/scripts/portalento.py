#!/usr/bin/env python3
"""Portalento (`www.portalento.es`) — Inserta Empleo / Fundación ONCE, Spain's disability-employment board.

  portalento.py sitemap [--limit N]
  portalento.py jobs    [--limit N] [--include-closed]
  portalento.py ad      --url <advert URL>

THE ENUMERATOR IS DECLARED, AND IT DATES NOTHING

`robots.txt` declares `sitemap_ofertas.xml`: 637 `<loc>` on 2026-12-07 (582 on
2026-10-05) — 594 `/Candidatos/Ofertas/Detalle/<slug>/<guid>` and 43
`/Universitarios/…` of the same shape — and **no `lastmod` at all**. The listing page is ASP.NET WebForms whose results arrive by
postback — zero advert links in its markup is its signature, not an empty board
(#971). The sitemap goes around it.

EACH ADVERT STATES ITS OWN DEADLINE, AND THAT DECIDES

Every advert page carries labelled fields, `<strong>Label: </strong>value</p>`.
`Inscripción hasta: dd/mm/yyyy` is the deadline to apply. **`jobs` emits an
advert only while that date is today or later** (UTC); a passed deadline is
counted on stderr, and `--include-closed` emits it with `open: false`. An
advert without the field is emitted with `open: null` and counted — never
guessed.

*`datePosted` does not decide*: an advert published 2025-06-24 read
`Inscripción hasta: 30/12/2026` on 2026-12-07.

THE SALARY IS ON THE PAGE, NOT IN THE JSON-LD

`JobPosting.baseSalary` is absent, and `Salario bruto: Entre dd.ddd € y dd.ddd €`
is on the page (3 of 3 read on 2026-12-07). It is carried as the text and as
`salary_min`/`salary_max` in `salary_currency` EUR (the figures are read only
where «€» follows them); **the period is not stated, so no period is set.**

THE EMPLOYER FIELD MAY NAME THE INTERMEDIARY

`hiringOrganization` is a bare string. When it reads «Inserta Empleo» — the ONCE
foundation's placement body, which owns the board — it names who PLACES the
worker, not who employs them, so it is carried as `placed_by` and `employer`
stays empty. Any other name is carried as `employer`. Measured 2026-12-07: two
of three adverts read «Inserta Empleo», one named an employer.

WHAT IS NEVER CARRIED

The recruiters' contacts. The description is counted, not copied.

The host declares no `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import locs as sitemap_locs
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

BASE = "https://www.portalento.es"
SITEMAP = BASE + "/sitemap_ofertas.xml"
# two sections, one shape: 594 `/Candidatos/` and 43 `/Universitarios/` (graduates) on 2026-12-07
AD_RE = re.compile(r"^/(Candidatos|Universitarios)/Ofertas/Detalle/([^/]+)/([0-9a-fA-F-]{36})/?$")
FIELD = re.compile(r"<strong>\s*([^<:]{2,40}?)\s*:\s*</strong>\s*([^<]{0,200})</p>")
DATE = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$")
MONEY = re.compile(r"(\d{1,3}(?:\.\d{3})+|\d+)\s*€")
INTERMEDIARY = "Inserta Empleo"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #971: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every advert the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[portalento] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host declares no `Crawl-delay`; this spacing is ours, and declared as ours.
_PACE = Pace("www.portalento.es", own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    })
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def split_ad(url):
    """(guid, slug, section) for an advert address on this host, or None."""
    p = urllib.parse.urlsplit(url)
    if p.netloc and p.netloc != "www.portalento.es":
        return None
    m = AD_RE.match(p.path)
    return (m.group(3).lower(), m.group(2), m.group(1)) if m else None


def sitemap_ads():
    """[(guid, slug, section, url)] from the declared sitemap, in its order, without repeats."""
    code, body = get(SITEMAP)
    if code == 404:
        die(f"{SITEMAP}: HTTP 404 — the declared adverts sitemap is gone", EXIT_GONE)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    urls = sitemap_locs(body)
    if not urls:
        die(f"{SITEMAP}: {len(body)} characters and no `<loc>`. **A reading that failed, "
            f"not an empty board.**", EXIT_PARTIAL)
    out, seen, odd = [], set(), 0
    for u in urls:
        got = split_ad(u)
        if got is None:
            odd += 1
            continue
        if got[0] in seen:
            continue
        seen.add(got[0])
        out.append((got[0], got[1], got[2], u))
    note(f"{len(urls)} `<loc>` in {SITEMAP}; {len(out)} distinct advert(s), {odd} not of the "
         f"advert shape. **The sitemap dates nothing** — `jobs` reads each advert's deadline.")
    return out


def iso(day):
    m = DATE.match(day or "")
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def amount(s):
    return int(s.replace(".", ""))


def record(guid, slug, url, page, today, section=None):
    """The record, or (None, why) when the page cannot be read as an advert."""
    found = postings(page)
    if not found:
        return None, "no JobPosting"
    jp = found[0]
    fields = {html_mod.unescape(k).strip(): html_mod.unescape(v).strip() for k, v in FIELD.findall(page)}
    deadline = iso(fields.get("Inscripción hasta"))
    salary_text = fields.get("Salario bruto") or None
    money = [amount(x) for x in MONEY.findall(salary_text or "")]
    org = jp.get("hiringOrganization")
    org = org.get("name") if isinstance(org, dict) else org
    org = org.strip() if isinstance(org, str) else None
    loc = jp.get("jobLocation")
    loc = loc[0] if isinstance(loc, list) and loc else loc
    addr = loc.get("address") if isinstance(loc, dict) else None
    if isinstance(addr, dict):
        addr = addr.get("addressLocality")
    try:
        positions = int(fields.get("Número de puestos") or "")
    except ValueError:
        positions = None
    return {
        "source": "portalento", "country": "ES",
        "ledger_id": f"portalento:{guid}", "id": guid, "url": url, "slug": slug,
        "section": section,
        "title": jp.get("title"),
        # the board's owner, the placement body, is not the employer (#971)
        "employer": org if org and org != INTERMEDIARY else None,
        "placed_by": INTERMEDIARY if org == INTERMEDIARY else None,
        "location": (addr if isinstance(addr, str) and addr.strip() else None) or fields.get("Lugar de trabajo") or None,
        "employment_type": jp.get("employmentType") or fields.get("Tipo contrato") or None,
        "posted": jp.get("datePosted") or iso(fields.get("Fecha publicación")),
        "deadline": deadline,
        "open": (deadline >= today) if deadline else None,
        "positions": positions,
        "salary_text": salary_text,
        "salary_min": min(money) if money else None,
        "salary_max": max(money) if money else None,
        # the figures are read only where the text writes «€» after them, so the unit is stated
        "salary_currency": "EUR" if money else None,
        "description_chars": len(jp.get("description") or ""),
    }, None


def today_utc():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def cmd_sitemap(a):
    rows = sitemap_ads()
    for guid, slug, section, url in rows[: a.limit] if a.limit else rows:
        print(json.dumps({"source": "portalento", "country": "ES", "ledger_id": f"portalento:{guid}",
                          "id": guid, "url": url, "slug": slug, "section": section}, ensure_ascii=False))


def cmd_jobs(a):
    rows = sitemap_ads()
    todo = rows[: a.limit] if a.limit else rows
    today = today_utc()
    count, unreadable, gone, emitted = collections.Counter(), [], 0, 0
    for guid, slug, section, url in todo:
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        if code != 200:
            unreadable.append((guid, f"HTTP {code}"))
            continue
        rec, why = record(guid, slug, url, page, today, section)
        if rec is None:
            unreadable.append((guid, why))
            continue
        state = {True: "open", False: "closed", None: "no deadline"}[rec["open"]]
        count[state] += 1
        if rec["open"] is False and not a.include_closed:
            continue
        emitted += 1
        print(json.dumps(rec, ensure_ascii=False))
    note(f"{len(todo)} of {len(rows)} sitemap advert(s) read on {today}: {dict(count)}; {emitted} "
         f"emitted; {gone} gone (404/410); {len(unreadable)} unreadable"
         + (": " + "; ".join(f"{g} ({w})" for g, w in unreadable[:5]) if unreadable else "")
         + ". **This board states no running total**, so nothing external checks these figures.")
    if unreadable and not emitted:
        sys.exit(EXIT_BROKEN)
    if unreadable:
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    got = split_ad(a.url)
    if got is None:
        die(f"{a.url}: not an advert address — expected {BASE}/<Candidatos|Universitarios>/Ofertas/Detalle/<slug>/<guid>")
    code, page = get(a.url)
    if code in (404, 410):
        die(f"{a.url}: HTTP {code}", EXIT_GONE)
    if code != 200:
        die(f"{a.url}: HTTP {code}. **A readable body is not an answer.**")
    rec, why = record(got[0], got[1], a.url, page, today_utc(), got[2])
    if rec is None:
        die(f"{a.url}: {why} — a misreading here, not a closed advert.")
    if rec["open"] is False:
        note(f"deadline {rec['deadline']} has passed: **this advert is closed**; emitted so the ledger can say so.")
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description="Spanish disability-employment adverts from Portalento, through the sitemap it "
                    "declares and each advert's own deadline.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sitemap", help="advert addresses, one request — never a status")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_sitemap)
    j = sub.add_parser("jobs", help="each sitemap advert read; open ones emitted")
    j.add_argument("--limit", type=int)
    j.add_argument("--include-closed", action="store_true", dest="include_closed",
                   help="also emit adverts whose deadline has passed, with open: false")
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one advert, with its deadline")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
