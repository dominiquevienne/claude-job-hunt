#!/usr/bin/env python3
"""ZRSZ, Iskanje dela (`www.ess.gov.si`) — the Slovenian public employment service's vacancy search, read on the call its own widget makes, with the gateway key the page sends to every visitor, against the count the service states.

  zrsz.py list [--limit N] [--max-pages N]

THE KEY, AND THE OWNER'S DECISION: the search page
`www.ess.gov.si/iskalci-zaposlitve/iskanje-zaposlitve/iskanje-dela/` loads the
widget `zrzs-iskalnik-po-prostih-delovnih-mestih.js` from
`isk-pdm-www-prod-estoritve.apps.ess.gov.si`. That bundle carries, in plain text,
the 3scale gateway address and a `user_key`, which its HTTP interceptor adds as a
query parameter to every gateway call, from every visitor's browser, without
login. **The owner decided on 2026-12-08 (Q23, #1431: «construit pour la 23») that
this adapter sends it the way the page does** — and only under these terms:
the key is **read again from the bundle the page serves, on every run**; it is
**never written into the repository, never printed, never put in a record or a
message** (every message this script writes is scrubbed of it). If the page stops
naming the bundle, or the bundle stops carrying a key, the run stops: there is no
fallback and no stored key. This decision covers ZRSZ alone.

THE LIST: `POST /iskalnik-po-pdm/v1/delovno-mesto/prosta-delovna-mesta-filtri` with
the body the widget builds (`vacanciesParamsToJson`): every filter empty,
`stran` = the page from 1, `stZadetkov` = the page size, `urejevalniPojem` 0 (the
page's default sort), `vrniFiltre` true. The answer states `steviloDelovnihMest`
(3 275 on 2026-12-08 11:12 UTC) and its `filterDrzave` facet splits it by
country: 3 248 in Slovenia, 27 abroad (EURES relays, Austria first).

THE WITNESS: the count route the widget shows on its front,
`GET /iskalnik-po-pdm/v1/delovno-mesto/stevilo-prostih-delovnih-mest-slovenija`
(3 248 on 2026-12-08), against the distinct vacancies read **in Slovenia** (the
`SI` facet); the list's own total against all distinct vacancies read. A repeat
(the list moving under the walk) is counted once and said.

THE ADDRESS: the widget opens a vacancy at
`…/iskanje-dela/#/pdm/<id>` (`openSidePanelWithParameters`). **No detail call is
ever made** — the detail carries the way to apply, with its contact.

THE RECORD: id, address, title, employer, place, contract duration, working
time, education level, published, apply-by and changed dates (ISO), occupation,
`eures` when the vacancy is a EURES relay (the widget's own test: the id contains
«EURES»), `zrsz_referral` («zrszNapotovanje»). Rules: the page host and the bundle
host answer 404 (no rules, certain); the gateway answers 403 to `robots.txt`, an
absence of rules since #283 (`certain: False`). Requests go through `_gated`
(#1607). Two seconds between requests.

Measured for #1431, 2026-12-08 11:00–11:12 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

PAGE = "https://www.ess.gov.si/iskalci-zaposlitve/iskanje-zaposlitve/iskanje-dela/"
BUNDLE = re.compile(r'src="(https://isk-pdm-www-prod-estoritve\.apps\.ess\.gov\.si/zrzs-iskalnik-po-prostih-delovnih-mestih\.js[^"]*)"')
KEY = re.compile(r'ue_dataFor3ScaleApi_userKey=\{keyName:"([A-Za-z_]+)",keyValue:"([0-9A-Za-z]+)"\}')
GATEWAY = re.compile(r'ue_dataFor3ScaleApi_url="(https://[a-z0-9.-]+\.ess\.gov\.si)"')
ROUTE = "/iskalnik-po-pdm/v1/delovno-mesto/"
LIST, COUNT = "prosta-delovna-mesta-filtri", "stevilo-prostih-delovnih-mest-slovenija"
OFFER = PAGE + "#/pdm/{id}"
PAGE_SIZE = 100
MAX_PAGES = 100

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the vacancies of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "published"), "sweep": ("list",)}

_SECRET = []  # the key read this run, scrubbed from every message


def scrub(msg):
    for k in _SECRET:
        msg = msg.replace(k, "<user_key>")
    return msg


REFUSED = {"board": "ess-gov-si", "host": "www.ess.gov.si", "by": "terms", "clause": "«Splošni pogoji»",
           "says": "Prepovedana je uporaba avtomatskih posegov, poizvedb ali drugih robotov, ki avtomatsko pridobivajo "
                   "podatke s spletnih strani Zavoda, iz spletnih aplikacij, portalov ali programov Zavoda ali na drugačen "
                   "način avtomatsko posegajo v spletne strani, aplikacije, portale ali programe ali komunicirajo z njimi.",
           "means": "automated operations, queries or other robots that automatically obtain data from the Employment "
                   "Service's web pages, web applications, portals or programs, or otherwise act on them or communicate "
                   "with them automatically, are forbidden",
           "at": "https://www.ess.gov.si/splosni-pogoji/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {scrub(msg)}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zrsz] {scrub(msg)}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = {}


def fetch(url, data=None, accept="text/html"):
    """(code, text). `url` never carries the key: the key is added here, after the gate, and the
    message on failure names the url without it."""
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    _PACE.setdefault(host, Pace(host, own=2.0)).wait()
    wire = wire_url(url)
    if _SECRET and host == _HOST[0]:
        wire += ("&" if "?" in wire else "?") + urllib.parse.urlencode({_KEYNAME[0]: _SECRET[0]})
    headers = {"User-Agent": UA, "Accept": accept}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(wire, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


_HOST, _KEYNAME = [None], [None]


def read_key():
    """The gateway and its key, read from the bundle the page serves now. Nothing is stored."""
    code, page = fetch(PAGE)
    if code != 200:
        die(f"{PAGE}: HTTP {code}", EXIT_BROKEN)
    m = BUNDLE.search(page or "")
    if not m:
        die(f"{PAGE}: HTTP 200 and no widget bundle named — the page changed shape.", EXIT_PARTIAL)
    code, js = fetch(m.group(1), accept="*/*")
    if code != 200:
        die(f"{m.group(1)}: HTTP {code}", EXIT_BROKEN)
    k, g = KEY.search(js or ""), GATEWAY.search(js or "")
    if not k or not g:
        die("the widget bundle no longer carries a gateway key — the page's route changed; nothing stored to fall back on.", EXIT_PARTIAL)
    _KEYNAME[0], _HOST[0] = k.group(1), urllib.parse.urlsplit(g.group(1)).netloc
    _SECRET[:] = [k.group(2)]
    return g.group(1)


def body(page, size):
    return json.dumps({
        "nazivDelovnegaMesta": "", "lokacija": "", "drzave": [], "datumObjave": "", "poklicnaPodrocja": [],
        "regije": [], "referenceDelodajalca": [], "ravniIzobrazbe": [], "urnikDela": [], "podrocjaIzobrazbe": [],
        "jeziki": [], "delovniCas": "", "stran": page, "stZadetkov": size, "vrniFiltre": True, "urejevalniPojem": 0,
    }).encode()


def s(v):
    return (v.strip() or None) if isinstance(v, str) else None


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s(v) or "")
    return m.group(1) if m else None


def record(o):
    vid = str(o["idDelovnoMesto"])
    return {
        "source": "zrsz", "country": "SI", "ledger_id": f"zrsz:{vid}", "id": vid,
        "url": OFFER.format(id=urllib.parse.quote(vid)),
        "title": s(o.get("nazivDelovnegaMesta")),
        "employer": s(o.get("delodajalec")),
        "place": s(o.get("krajDM")),
        "duration": s(o.get("trajanjeZaposlitve")),
        "working_time": s(o.get("delovniCas")),
        "education": s(o.get("ravenIzobrazbe")),
        "occupation": s(o.get("poklic")),
        "published": day(o.get("datumObjave")),
        "apply_by": day(o.get("datumPrijaveDo")),
        "changed": day(o.get("datumSpremembe")),
        "eures": "EURES" in vid,
        "zrsz_referral": s(o.get("zrszNapotovanje")) == "DA",
    }


def cmd_list(a):
    gw = read_key()
    code, txt = fetch(gw + ROUTE + COUNT, accept="application/json")
    stated_si = None
    if code == 200:
        try:
            stated_si = int(json.loads(txt))
        except (ValueError, TypeError):
            note(f"the count route answered 200 and not a number — no witness.")
    else:
        note(f"the count route answered HTTP {code} — no witness.")
    rows, seen, stated, si_facet, page, repeats = [], set(), None, None, 0, 0
    while page < a.max_pages:
        page += 1
        code, txt = fetch(gw + ROUTE + LIST, data=body(page, PAGE_SIZE), accept="application/json")
        if code != 200:
            die(f"{gw + ROUTE + LIST} (page {page}): HTTP {code}", EXIT_PARTIAL if rows else EXIT_BROKEN)
        try:
            d = json.loads(txt)
            items = d["seznamDelovnihMest"]
        except (ValueError, KeyError, TypeError):
            die(f"{gw + ROUTE + LIST} (page {page}): HTTP 200 and not the search's shape.", EXIT_PARTIAL)
        if stated is None:
            stated = d.get("steviloDelovnihMest")
            si_facet = next((f.get("steviloZadetkov") for f in d.get("filterDrzave") or [] if f.get("koda") == "SI"), None)
        for o in items or []:
            if not isinstance(o, dict) or not o.get("idDelovnoMesto"):
                continue
            if str(o["idDelovnoMesto"]) in seen:
                repeats += 1
                continue
            seen.add(str(o["idDelovnoMesto"]))
            rows.append(record(o))
        if not items or len(items) < PAGE_SIZE:
            break
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    eures = sum(1 for r in rows if r["eures"])
    note(f"the search, {page} page(s) of {PAGE_SIZE}: **{len(rows)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "")
         + f"; {eures} EURES relay(s).")
    note(f"the list states {stated} in all, {si_facet} of them in Slovenia (its country facet); "
         + f"{len(rows)} read" + (" — equal." if stated == len(rows) else f" — {abs((stated or 0) - len(rows))} "
                                  + ("short." if (stated or 0) > len(rows) else "more.")))
    if stated_si is not None:
        note(f"the count route states {stated_si} vacancies in Slovenia"
             + (" — the same as the list's Slovenia facet." if stated_si == si_facet else f"; the list's facet says {si_facet}."))


def main():
    p = argparse.ArgumentParser(description="ZRSZ Iskanje dela (Slovenia) — the widget's own search, with the gateway key the page sends every visitor (read from the bundle each run, never stored or printed), against the count route; no detail, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the search returns")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
