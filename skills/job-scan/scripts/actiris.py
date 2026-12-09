#!/usr/bin/env python3
"""Actiris (`www.actiris.brussels`, Belgium — the Brussels-Capital Region's public employment
service): the newest offers, page by page, through the call its own offers page makes.

  actiris.py list [--pages N] [--limit N]

THE RULES: `www.actiris.brussels/robots.txt` answers 404 (2026-12-09) — a certain absence of
rules.

THE LIST: `/fr/citoyens/offres-d-emploi/` renders no offer; its bundle calls
`POST /api/Offer/GetAllOffers` on the same host with a JSON body whose default state the
bundle holds — `pageOption {page, from: 0, pageSize: 10}` and `offreFilter` with every filter
empty, `localisation "Tout"`, `keywordSearchType "Partout"`. The only headers are
`Content-Type` and `Accept-Language`; no token. The page's reCAPTCHA guards form submission,
never the list. This script sends that body and changes only `page`.

THE ANSWER: `{"total": N, "offers": [...]}`, newest first. Each offer carries reference,
titles in French and Dutch, employer, company number, postcode, municipality, country,
contract type and label, working regime, duration, domain code, offer type, creation and
modification times; no contact field was seen. The record is an allow-list all the same.

THE WITNESS: `total` is printed beside the pages read — never this run's denominator.

Measured for #1876, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.actiris.brussels"
BASE = "https://www.actiris.brussels"
LIST = BASE + "/api/Offer/GetAllOffers"
DETAIL = BASE + "/fr/citoyens/detail-offre-d-emploi/?reference={}&type={}"
PAGE_SIZE = 10
RETRY_WAIT = 10
sleep = time.sleep
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def body(page):
    """The default state the offers page's bundle builds, with only `page` set."""
    return {"pageOption": {"page": page, "from": 0, "pageSize": PAGE_SIZE},
            "offreFilter": {"texte": "", "regimesTravail": [], "dateDerniereModification": None, "langue": None,
                            "codesPostal": [], "codesContrat": [], "domainesImt": [], "secteursPanorama": [],
                            "references": [], "localisation": "Tout", "keywordSearchType": "Partout",
                            "isOffreVdabForem": False, "isOffreHandicap": False, "employers": [],
                            "isOffreActiris": False, "isOfferPartner": False}}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[actiris] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def post(page):
    """(code, parsed JSON or None)."""
    gate(LIST)
    _PACE.wait()
    req = urllib.request.Request(wire_url(LIST), data=json.dumps(body(page)).encode(), method="POST",
                                 headers={"User-Agent": UA, "Content-Type": "application/json",
                                          "Accept": "application/json", "Accept-Language": "fr"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            text = decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{LIST}: {type(e).__name__}: {e}")
    try:
        return 200, json.loads(text)
    except ValueError:
        return 200, None


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(v):
    if not isinstance(v, str):
        return None
    v = html.unescape(v).strip()
    return None if v in ("", "None") else v


def day(v):
    m = DAY.match(v or "")
    return m.group(0) if m else None


def offers(doc):
    """The page's offers, or None when the answer is not the list's shape."""
    if not isinstance(doc, dict) or not isinstance(doc.get("offers"), list):
        return None
    return doc["offers"]


def record(o):
    ref = text(str(o.get("reference")) if isinstance(o.get("reference"), (str, int)) else None)
    if not ref or not ref.isdigit():
        return None
    title, t1 = scrub(text(o.get("titreFr")) or text(o.get("titreNl")))
    title_nl, t2 = scrub(text(o.get("titreNl")))
    employer, t3 = scrub(text(o.get("employer")))
    kind = text(o.get("typeOffer"))
    took = t1 + t2 + t3
    r = {"source": "actiris", "country": text(o.get("codePays")) or "BE", "ledger_id": f"actiris:{ref}", "id": ref,
         "url": DETAIL.format(ref, urllib.parse.quote(kind or "")),
         "title": title, "title_nl": title_nl if title_nl != title else None, "employer": employer,
         "postcode": text(o.get("codePostal")), "locality": text(o.get("communeFr")) or text(o.get("communeNl")),
         "contract": text(o.get("typeContratLibelle")) or text(o.get("typeContrat")),
         "regime": text(o.get("regimeTravail")), "duration": text(o.get("dureeContratLibelle")),
         "offer_type": kind, "posted": day(text(o.get("dateCreation"))), "modified": day(text(o.get("dateModification")))}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, total, unread, failed = set(), [], None, 0, None
    pages = 0
    for page in range(1, a.pages + 1):
        code, doc = post(page)
        rows = offers(doc) if code == 200 else None
        if page == 1 and rows is None:
            sleep(RETRY_WAIT)
            code, doc = post(page)
            rows = offers(doc) if code == 200 else None
            if rows is None:
                die(f"{LIST} page 1: " + (f"HTTP {code}" if code != 200 else "the answer carries no `offers` list") + ".")
        if rows is None:
            failed = f"page {page}: " + (f"HTTP {code}" if code != 200 else "no `offers` list")
            break
        pages += 1
        if total is None and isinstance(doc.get("total"), int):
            total = doc["total"]
        if not rows:
            break
        for o in rows:
            r = record(o) if isinstance(o, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) of {PAGE_SIZE} read, {len(out)} distinct offer(s)"
         + (f", **{unread} unreadable**" if unread else "")
         + f" — a declared sample (--pages {a.pages}); the site states total {total if total is not None else '(none)'}, "
         "never this run's denominator" + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Actiris (Belgium, Brussels) — the newest offers through the call its own page makes; never a contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest offers, page by page")
    s_.add_argument("--pages", type=int, default=5)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
