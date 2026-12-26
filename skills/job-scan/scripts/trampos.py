#!/usr/bin/env python3
"""Trampos (Brazil) — the offers listed in the site's declared sitemap, completed from the offers
page's embedded data (#2915). **Off by default**: the terms forbid robots and crawlers (Q46/Q56).

  trampos.py jobs [--limit N]

OFF BY DEFAULT

The «Condições Gerais de Uso» (read 2026-12-25), § 2.5, list among what a candidate may not do
«Utilizar mecanismos, software ou scripts em relação à utilização do site» and say that copies
made «mediante tecnologias de buscador tipo "Robot/Crawler"» are expressly forbidden. The adapter
stays off until the user writes `terms_acknowledged: true` for `trampos` in config.yml (owner's
rulings Q46 and Q56).

TWO READS

`/oportunidades` is an Ember app. Its HTML carries `window.initialLoad` with a `config` object:
`highlighted_opportunities` and `opportunity_groups[].opportunities`, each with `id`, `name`,
`company_name`, `city`, `state` (or `home_office`), `type_name`, `category_name`, `published_at`
— **but no offer address**, which the app builds in the browser. The bundle that would say how
lives on `cdn0.trampos.co`, whose `robots.txt` is `Disallow: /` for everyone: never asked for.

`robots.txt` declares `Sitemap: https://trampos.co/sitemaps/sitemap.xml.gz`, which lists every
offer as `https://trampos.co/oportunidades/<id>-<slug>` with its `lastmod` (pilot's ruling of
2026-12-26: one read of the declared sitemap, CVs filtered, no address composed). Only those
entries are read; the other entries (company and profile pages at the root) are never emitted.

Measured 2026-12-26: `/oportunidades` (03:06:44Z, 76 872 B): 27 highlighted and 13 «mais
recentes!» offers, 39 distinct. The sitemap (04:08:00Z, 95 473 B gzip, 939 120 B XML): 6 073
entries, **147** offer addresses, all 39 of the page among them. **No adapter run was made
against the host.**

THE RECORDS: one per offer address of the sitemap. Where the page carries the same id, its
title, company, place, type, category and `published_at` are used; elsewhere the title is the
slug in words (`title_from_address: true`) and nothing else is known. An offer of the page that
the sitemap does not list has no address, and is counted, never emitted. `country` is BR.

PARTIAL (exit 6): an offers page that fails or carries no `initialLoad` (the records are then
all from the addresses). A sitemap that fails is broken; a sitemap with no offer address is a
misreading.

The rules (2026-12-25): `robots.txt` refuses only `/admin/` to `*`. No `Crawl-delay`; the adapter
paces itself at 2 s and makes two requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "trampos.co"
BASE = f"https://{HOST}"
LIST = f"{BASE}/oportunidades"
SITEMAP = f"{BASE}/sitemaps/sitemap.xml.gz"     # as `robots.txt` declares it
SOURCE_NAME = "Trampos"

URL = re.compile(r"<url>(.*?)</url>", re.S)
LOC = re.compile(r"<loc>\s*([^<]+?)\s*</loc>")
LASTMOD = re.compile(r"<lastmod>\s*(\d{4}-\d{2}-\d{2})")
OFFER = re.compile(r"^https://trampos\.co/oportunidades/(\d+)-([a-z0-9-]+)$")
INITIAL = re.compile(r"window\.initialLoad\s*=\s*function\s*\(\s*store\s*\)\s*\{\s*return\s*\{\s*config:\s*")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every offer address of the declared sitemap.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

REFUSED = {"board": "trampos", "host": "trampos.co", "by": "terms", "clause": "§ 2.5",
           "says": "cópias mediante tecnologias de buscador tipo \"Robot/Crawler\" não é necessário para a "
                   "correta utilização dos serviços do site, pelo que está expressamente proibido",
           "means": "copies made by search technologies of the \"Robot/Crawler\" type are not needed to use "
                    "the site's services properly, and are therefore expressly forbidden",
           "note": "the same list forbids a candidate to use mechanisms, software or scripts in relation to "
                   "the use of the site",
           "boards": {"trampos.co": "trampos", "www.trampos.co": "trampos"},
           "at": "https://trampos.co/legal/termos-uso-condicoes-legais", "read": "2026-12-25"}

_pace = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[trampos] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, parts.netloc)       # the FIRST line: before the rules file is asked for
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _pace.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml,application/gzip", "Accept-Language": "pt-BR,pt;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]     # decode_body un-gzips
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def first(v):
    """The groups give `type_name` and `category_name` as one-element lists, the highlights as strings."""
    if isinstance(v, list):
        v = v[0] if v else None
    return str(v).strip() or None if v is not None else None


def page_offers(html):
    """{id: offer} of the page's `initialLoad.config`, or None when the page carries none."""
    m = INITIAL.search(html or "")
    if not m:
        return None
    try:
        config, _ = json.JSONDecoder().raw_decode(html, m.end())
    except ValueError:
        return None
    if not isinstance(config, dict):
        return None
    found = list(config.get("highlighted_opportunities") or [])
    for g in config.get("opportunity_groups") or []:
        found += (g or {}).get("opportunities") or []
    return {o["id"]: o for o in found if isinstance(o, dict) and isinstance(o.get("id"), int)}


def words(slug):
    return re.sub(r"-+", " ", slug).strip()


def record(oid, url, slug, lastmod, o):
    if o and scrub(o.get("name")):
        place = ", ".join(x for x in (o.get("city"), o.get("state")) if x) or None
        r = {"title": scrub(o.get("name")), "title_from_address": False,
             "employer": scrub(o.get("company_name")) or None,
             "location": place or ("home office" if o.get("home_office") else None),
             "contract": first(o.get("type_name")), "category": first(o.get("category_name")),
             "posted": str(o.get("published_at") or "")[:10] or None}
    else:
        r = {"title": words(slug), "title_from_address": True, "employer": None, "location": None,
             "contract": None, "category": None, "posted": None}
    return declare({"source": "trampos", "country": "BR", "ledger_id": f"trampos:{oid}", "id": str(oid),
                    "url": url, **r, "changed": lastmod, "published_by": SOURCE_NAME})


def cmd_jobs(a, get=fetch):
    partial = []
    code, html = get(LIST)
    offers = page_offers(html) if code == 200 else None
    if offers is None:
        partial.append(f"{LIST}: HTTP {code}, no initialLoad — every title is read from its address")
        offers = {}
    code, xml = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}")
    seen, emitted, completed = set(), 0, 0
    for block in URL.findall(xml or ""):
        lm = LOC.search(block)
        m = OFFER.match(lm.group(1)) if lm else None
        if not m:
            continue                    # a company or profile page: never read, never emitted
        oid = int(m.group(1))
        if oid in seen:
            continue
        seen.add(oid)
        dm = LASTMOD.search(block)
        r = record(oid, m.group(0), m.group(2), dm.group(1) if dm else None, offers.get(oid))
        completed += not r["title_from_address"]
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if not seen:
        die(f"{SITEMAP}: no offer address — a misreading, not an empty board.", EXIT_PARTIAL)
    missing = len(set(offers) - seen)
    note(f"{emitted} offer(s) emitted of {len(seen)} offer addresses in the sitemap; {completed} completed from the "
         f"offers page, the others titled from their address"
         + (f"; {missing} offer(s) of the page not in the sitemap, so with no address, not emitted" if missing else "")
         + ".")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Trampos (Brazil): the offers of the declared sitemap. Off by default.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer address of the sitemap, completed from the offers page")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
