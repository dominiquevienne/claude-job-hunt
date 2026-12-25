#!/usr/bin/env python3
"""Fetch French ads from hays.fr — a specialist recruiter, not an interim network.

**3 193 ads** from the job sitemap the site's `robots.txt` declares. Smaller
than `crit.md` (16 175), `adecco.md` (13 293) and `randstad-fr.md` (6 755), and
a **different population**: qualified profiles — finance, audit, IT,
engineering, construction management — where the other three carry production,
logistics and warehouse work.

  GET /robots.txt                        → Sitemap: …/sitemap/fr-FR/job-sitemap.xml
  GET /sitemap/fr-FR/job-sitemap.xml     → 3 193 ads, with per-ad lastmod
  GET /description-emploi/<slug>_<id>    → the ad, JSON-LD JobPosting

**The `<loc>` elements are wrapped in CDATA** — see `locs`. That single detail
is worth more than this board.

Usage:
  hays.py discover --since 2026-08-25
  hays.py search --lieu paris --limit 20
  hays.py search --since 2026-09-01

Output: one JSON object per line.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re

from _decode import decode_body
from _ldjson import absent_reason, one, postings
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _robots import allowed as robots_allowed, full_path

# THE SAME PLATFORM ON THE SPANISH FRONT — `--host es` (#1029, 2026-12-07). `www.hays.es`
# DECLARES `/sitemap/es-ES/job-sitemap.xml` in its own `robots.txt` — the French route with
# the locale segment swapped — and the CDATA trap below is on it too (467 `<loc>`, all
# wrapped, 2026-10-05). What differs is named per board: the host, the sitemap's locale, the
# advert path (`/description-emploi/` against `/detalles-vacante/`), the language asked for,
# the ledger key and the country. `www.hays.es` writes `Crawl-delay: 10` for `*`; `Pace`
# reads it, so the spacing is the host's and not ours.
BOARDS = {
    "fr": {"host": "www.hays.fr", "locale": "fr-FR", "ad": "description-emploi",
           "lang": "fr-FR,fr;q=0.9", "key": "hays-fr", "country": "FR"},
    "es": {"host": "www.hays.es", "locale": "es-ES", "ad": "es-ES/detalles-vacante",
           "lang": "es-ES,es;q=0.9", "key": "hays-es", "country": "ES",
           "site": "www.hays.com", "index": "https://www.hays.com/jobs-siteindex.xml"},
}
# #2880 (2026-12-24 09:35–09:43Z): `www.hays.es/robots.txt` now REDIRECTS to `www.hays.com/es-ES/robots.txt`,
# byte for byte the rules of `www.hays.com`, and no longer declares `/sitemap/es-ES/job-sitemap.xml`. They
# declare `www.hays.com/jobs-siteindex.xml`, whose six children include `/sitemap/es-ES-job-sitemap.xml`
# (528 adverts under `www.hays.com/es-ES/detalles-vacante/`). So the Spanish front READS THE DECLARED INDEX and
# takes its own locale's child from it — no sitemap address is composed for it. `host` stays `www.hays.es`:
# it names the board for its terms and its config line (#2309), not the host requests go to (`site`).
# The French front still declares `/sitemap/fr-FR/job-sitemap.xml` on `www.hays.fr` (2 430 adverts) and is
# unchanged.
BOARD = dict(BOARDS["fr"], code="fr")   # rewired by --host before any request
BASE = "https://www.hays.fr"
SITEMAP = BASE + "/sitemap/fr-FR/job-sitemap.xml"
INDEX = None    # a front whose rules declare a sitemap INDEX reads its locale's child from it (#2880)
from _pace import Pace
from _ua import UA, browser_fallback
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
URL_BLOCK_RE = re.compile(r"(?s)<url>(.*?)</url>")
# **A `<loc>` can be wrapped in CDATA**, and this one is:
#
#     <loc>
#           <![CDATA[ https://www.hays.fr/description-emploi/… ]]>
#     </loc>
#
# The usual `<loc>\s*([^<\s]+)` matches **nothing at all** here, because the
# first non-space character after the tag is `<`. On a 2.37 MB, valid, 200-OK
# sitemap it returns zero URLs — a board that appears to publish nothing.
#
# What exposed it was arithmetic, not the code: the same file yielded **3 193
# `<lastmod>` and 0 `<loc>`**. A sitemap with dates and no URLs is impossible,
# so the reader was wrong. Had the file carried neither, "Hays publishes an
# empty sitemap" would have been written down and published.
# #2880: 4 of the 528 Spanish entries read `<![CDATA[ -https://www.hays.com/es-ES/… ]]>` — a stray dash
# before the scheme (2026-12-24). It is skipped, so the advert is read rather than kept as a non-URL.
LOC_RE = re.compile(r"<loc>\s*(?:<!\[CDATA\[)?\s*-?\s*([^\s\]<]+)")
MOD_RE = re.compile(r"<lastmod>\s*(?:<!\[CDATA\[)?\s*([^\s\]<]+)")
AD_RE = re.compile(r"/description-emploi/(.+)$")


def use_board(host):
    """`--host fr|es` or a hostname → BASE, SITEMAP and AD_RE rewired; an unknown one is refused before any request."""
    global BOARD, BASE, SITEMAP, AD_RE, INDEX
    h = (host or "fr").strip().lower()
    for k, b in BOARDS.items():
        if h in (k, b["host"], b["host"].replace("www.", "")):
            BOARD = dict(b, code=k)
            BASE = f"https://{b.get('site', b['host'])}"
            INDEX = b.get("index")
            SITEMAP = None if INDEX else f"{BASE}/sitemap/{b['locale']}/job-sitemap.xml"
            AD_RE = re.compile(r"/" + re.escape(b["ad"]) + r"/(.+)$")
            return BOARD
    die(f"--host {host!r}: not a front this adapter reads — " + ", ".join(f"{k} ({b['host']})" for k, b in BOARDS.items()))


# #1398 T5 lot 6: what a `search` run must produce to count as working — measured LIVE on
# 2026-12-07 06:22–06:26Z (`search --limit 20`): title, url, ledger_id filled on every one of the 20 records.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


REFUSED = {"board": "hays-fr", "host": "www.hays.fr", "by": "terms", "clause": "«Droits de propriété intellectuelle»",
           "says": "Tout cadrage, collecte, aspiration ou autre manipulation du contenu de ce Site est interdit.",
           "means": "any framing, collecting, harvesting or other handling of the content of this site is forbidden",
           "note": "the clause names the collecting, not robots",
           "boards": {"www.hays.fr": "hays-fr", "www.hays.es": "hays-es"},
           "words": {"www.hays.es": {
               "clause": "«Derechos de propiedad intelectual»",
               "says": "No está permitido ningún tipo de extracción, recopilación, eliminación o c"
                       "ualquier tipo de manipulación del contenido del Sitio.",
               "means": "no kind of extraction, collection, removal or handling of any sort of the content of the site is permitted",
               "at": "https://www.hays.com/es-ES/legal/terminos-de-uso", "read": "2026-12-11"}},
           "at": "https://www.hays.fr/legal/conditions-generales-utilisation/", "read": "2026-12-10"}


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)

def _robots_gate(url, tag, exit_code=7):
    """Ask before fetching — per host and **per path**. Issues #100, #101.

    `verdict()` answers *is this host closed in one block*. **A site that
    refuses its ad path while leaving its root open passes that and refuses
    every advertisement** — `empleate.gob.hn` does exactly that, closing
    `/Vacantes/` to `User-agent: *` with `/` absent.

    It sits **inside the fetch function**, so every request is covered rather
    than the first one, and a refusal **stops the command** with exit 7 and the
    module's own words. **This adapter decides nothing about what a refusal
    means** — deciding is what turns a check into a decoration.
    """
    parts = urllib.parse.urlsplit(url)
    if not parts.netloc:
        return None
    _refusal.stop(REFUSED, BOARD["host"])       # each front has its own terms, and its own line in config.yml (#2309)
    a = robots_allowed(parts.netloc, full_path(parts))
    # **An unknown is not a refusal, and `not None` is `True` for both.**
    # Exit 7 says *the rules refuse this path*; exit 8 says *the rules could
    # not be read*. Flattening them tells a sweep that an editor closed a host
    # when nobody knows — and 24 hosts carry the empty-`202` signature that
    # produces exactly this state, so the miscount would be 24 refusals that
    # do not exist. **Dying in both cases stays right; what the dying process
    # declares does not.**
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", 8)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", exit_code)
    if a.get("requested_host") and a["host"] != a["requested_host"]:
        # **The tag, not a name copied with the function.** Twelve
        # adapters printed `[hellowork]` here, so a cross-host redirect on
        # `stepstone.de` or `hays.fr` announced itself as another board.
        print(f"[{tag}] robots.txt for {a['requested_host']} was read from "
              f"{a['host']} — a redirect crossed hosts. A platform that has "
              f"been renamed reaches an adapter this way before it reaches it "
              f"as a rename.", file=__import__("sys").stderr)
    return a



def fold(s):
    s = unicodedata.normalize("NFKD", urllib.parse.unquote(s or "").lower())
    return re.sub(r"[^a-z0-9]", "", s.encode("ascii", "ignore").decode())


TAG = "hays"

# **One pacer per host, keyed here rather than at each call site**, so every
# request through this wrapper is spaced — including ones added later.
_PACERS = {}


def pace_for(host, own=0.0):
    if host not in _PACERS:
        _PACERS[host] = Pace(host, own=own)
        if _PACERS[host].delay:
            print(f"[{TAG}] {_PACERS[host].source()}", file=sys.stderr)
    return _PACERS[host]


def get(url, gone_is_ok=False, retries=2):
    _robots_gate(url, 'hays')           # first: the pacer reads the rules file too (#2273)
    pace_for(urllib.parse.urlsplit(url).netloc, own=0.5).wait()
    p = urllib.parse.urlsplit(url)
    safe = urllib.parse.urlunsplit(
        (p.scheme, p.netloc, urllib.parse.quote(p.path, safe="/%"),
         p.query, p.fragment))
    req = urllib.request.Request(safe, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
        "Accept-Language": BOARD["lang"],
    })
    for attempt in range(retries + 1):
        try:
            with _gated.urlopen(req, timeout=60) as r:
                return decode_body(r.read(), r.headers)[0]
        except urllib.error.HTTPError as e:
            if gone_is_ok and e.code in (404, 410):
                # Retired ads answer an honest 410. Seven of the 3 193 in the
                # sitemap were pre-2026 and every one tested was gone.
                return None
            if e.code in (403, 429):
                die(*browser_fallback(BOARD["host"], True, e.code, url))
            die(f"{BOARD['host']} returned HTTP {e.code} for {url}")
        except Exception as e:  # noqa: BLE001 - network shape varies
            if attempt == retries:
                die(f"could not reach {BOARD['host']}: {e}")
            time.sleep(2.0)
    return ""


def child_of(index):
    """The locale's job sitemap, as the declared index LISTS it — on the front's own site, never composed."""
    want = f"/sitemap/{BOARD['locale']}-job-sitemap.xml"
    for loc in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^\s\]<]+)", index or ""):
        p = urllib.parse.urlsplit(loc)
        if p.scheme == "https" and p.netloc == urllib.parse.urlsplit(BASE).netloc and p.path == want and not p.query:
            return loc
    die(f"{INDEX} lists no {want} child on {urllib.parse.urlsplit(BASE).netloc} — the index changed; "
        "a read failure, not an empty board.")


def entries():
    global SITEMAP
    if SITEMAP is None:
        SITEMAP = child_of(get(INDEX))
    page = get(SITEMAP)
    blocks = URL_BLOCK_RE.findall(page)
    if not blocks:
        die(f"{SITEMAP} parsed to zero <url> blocks out of {len(page)} "
            "characters — a read failure, not an empty board.")
    out = []
    for b in blocks:
        loc = LOC_RE.search(b)
        if not loc:
            continue
        mod = MOD_RE.search(b)
        out.append((loc.group(1), mod.group(1) if mod else None))
    if not out:
        die(f"{SITEMAP} held {len(blocks)} <url> blocks and no readable "
            "<loc>. Check the CDATA handling before believing the board is "
            "empty — see the comment on LOC_RE.")
    return out


def slug_tail(url):
    """The place written at the end of the slug, before the numeric id.

    `…-gestionnaire-formation-h-f-loire-atlantique_1453408` → the tail is what
    the ad calls its location, and it matches `addressLocality` — but see the
    doc: that field holds a town, a department or a region depending on the ad.
    """
    m = AD_RE.search(url)
    if not m:
        return None
    return urllib.parse.unquote(m.group(1)).rsplit("_", 1)[0]


def text_of(raw):
    if not raw:
        return None
    t = html_mod.unescape(raw)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html_mod.unescape(t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip() or None


def card(url, lastmod):
    page = get(url, gone_is_ok=True)
    ident = url.rstrip("/").rsplit("_", 1)[-1]
    if page is None:
        return {"id": ident, "ledger_id": f"{BOARD['key']}:{ident}", "url": url,
                "gone": True}
    # One reader for every board's ld+json: tolerant of the quote style
    # on the script tag, and strict=False on the parse. Issue #76.
    jp = (postings(page) or [None])[-1]
    if jp is None:
        # **Whose failure is this?** `absent_reason` answers it instead of
        # letting the sentence imply the board. A block that is present and
        # unreadable, or a page that says JobPosting and yields none, is our
        # bug and exits loudly; a page with no structured data is a fact about
        # the page. Issue #76.
        why = absent_reason(page)
        if why.our_fault:
            die(f"{url}: {why.text}")
        return {"id": ident, "ledger_id": f"{BOARD['key']}:{ident}", "url": url,
                "json_ld": False}
    addr = one(jp.get("jobLocation")).get("address") or {}
    # **The pay is in `baseSalary.value.value`, as prose** — not in `minValue`
    # / `maxValue`, where adecco, randstad-fr and crit all put theirs. Reading
    # only those sub-fields reports "no salary" on a board that states one on
    # every ad. `incentiveCompensation` repeats the same string.
    sal = one(jp.get("baseSalary")).get("value") or {}
    pay = sal.get("value") or jp.get("incentiveCompensation")
    post = addr.get("postalCode")
    return {
        "id": ident,
        "ledger_id": f"{BOARD['key']}:{ident}",
        "url": url,
        "reference": jp.get("identifier"),
        "title": jp.get("title"),
        # "Hays" on every ad. A specialist recruiter: the client is described
        # and never named.
        "company": one(jp.get("hiringOrganization")).get("name"),
        "employer_is_the_agency": True,
        # A town, a department or a region depending on the ad — "Paris",
        # "Loire-Atlantique", "Nord Pas-de-Calais". Not a granularity you can
        # assume.
        "location_text": addr.get("addressLocality"),
        "region": addr.get("addressRegion"),
        # The literal string "NA" on every ad measured. Emitted as None so it
        # cannot be mistaken for a postcode, and kept below so nobody
        # rediscovers it.
        "postcode": None if (post or "").strip().upper() == "NA" else post,
        "postcode_field_literal": post,
        "country": addr.get("addressCountry"),
        "employment_type": jp.get("employmentType"),
        # Real sectors — "Cabinet d'Audit et d'Expertise comptable",
        # "Construction, Bâtiment & Travaux Publics".
        "industry": jp.get("industry"),
        "salary_text": pay,
        "salary_currency": one(jp.get("baseSalary")).get("currency"),
        "published": jp.get("datePosted"),
        # datePosted + 90 days, measured at 89, 90 or 91 across 14 ads —
        # a formula, not a deadline.
        "valid_through_formula": jp.get("validThrough"),
        "lastmod": lastmod,
        "description": text_of(jp.get("description")),
        "json_ld": True,
    }


def narrow(rows, a):
    if a.lieu:
        want = fold(a.lieu)
        before = len(rows)
        rows = [r for r in rows if want in fold(slug_tail(r[0]) or "")]
        print(f"[hays] {len(rows)} of {before} match --lieu {a.lieu!r} in the "
              "slug, filtered before any fetch", file=sys.stderr)
    if a.since:
        before = len(rows)
        rows = [r for r in rows if (r[1] or "") >= a.since]
        print(f"[hays] {len(rows)} of {before} since {a.since}",
              file=sys.stderr)
    return rows


def cmd_discover(a):
    rows = narrow(entries(), a)
    for url, mod in rows[:a.limit or None]:
        ident = url.rstrip("/").rsplit("_", 1)[-1]
        print(json.dumps({"url": url, "id": ident,
                          "ledger_id": f"{BOARD['key']}:{ident}",
                          "place_from_url": slug_tail(url), "lastmod": mod},
                         ensure_ascii=False))
    print(f"[hays] {min(len(rows), a.limit or len(rows))} ad URLs",
          file=sys.stderr)


def cmd_search(a):
    rows = entries()
    print(f"[hays] {len(rows)} ads in the sitemap", file=sys.stderr)
    rows = narrow(rows, a)
    kept, gone = 0, 0
    for url, mod in rows:
        if a.limit and kept >= a.limit:
            break
        c = card(url, mod)
        if c.get("gone"):
            gone += 1
            time.sleep(a.delay)
            continue
        print(json.dumps(c, ensure_ascii=False))
        kept += 1
        time.sleep(a.delay)
    print(f"[hays] {kept} ads returned", file=sys.stderr)
    if gone:
        print(f"[hays] {gone} were already gone — the sitemap keeps a handful "
              "of pre-2026 entries and the site answers 410 for them",
              file=sys.stderr)


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, h in (("discover", cmd_discover, "ad URLs only"),
                        ("search", cmd_search, "read the ads")):
        c = sub.add_parser(name, help=h)
        c.add_argument("--lieu", help="place as written in the slug — paris, "
                                      "loire-atlantique. Free")
        c.add_argument("--since", help="lastmod >= this ISO date")
        c.add_argument("--limit", type=int)
        c.add_argument("--host", help="fr (default) · es — the country's front, or its hostname")
        if name == "search":
            c.add_argument("--delay", type=float, default=0.5)
        c.set_defaults(func=fn)
    a = p.parse_args()
    use_board(a.host)
    if a.cmd == "search" and not (a.lieu or a.since or a.limit):
        die("give --lieu, --since or --limit. Without one the sweep reads every "
            "ad in the sitemap (3 193 on the French front).")
    a.func(a)


if __name__ == "__main__":
    main()
