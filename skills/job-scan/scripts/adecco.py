#!/usr/bin/env python3
"""Fetch French ads from adecco.com — the largest interim network here.

**13 293 ads**, read from the country sitemap the site's own `robots.txt`
declares. Not the 20 000 its home page advertises: that number is marketing,
this one is counted.

  GET /robots.txt                        → Sitemap: …/jobsindex.xml
  GET /jobsindex.xml                     → 60 country sitemaps (2026-10-31; it
                                         was 59 — a COUNT is a dated reading,
                                         never a property of the site)
  GET /sitemap-jobs-france-fr.xml        → 13 293 ads + per-ad lastmod
  GET /fr-fr/offres-emploi/<slug>/<id>   → the ad, with a JSON-LD JobPosting

**The country is in the sitemap's filename**, which is the cleanest geography
this repository has met — no locale to mistake for a country, as on `wttj.md`.

**Every ad names `adecco` as the employer.** Not sometimes: on every one of the
17 measured. This is an agency board, so there is no employer to research and
no key to deduplicate against a company's own ATS — the same terms
`michaelpage.md` ships on. What it does carry is a **salary on two ads in
three** — the field is on every ad, and says nothing on a third of them.

Usage:
  adecco.py discover --since 2026-09-01
  adecco.py search --region Morbihan --pages 3
  adecco.py search --all --limit 40

Output: one JSON object per line.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re

from _decode import decode_body
from _ldjson import one, postings
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _robots import allowed as robots_allowed, full_path

BASE = "https://www.adecco.com"
# THE SAME PLATFORM FOR OTHER COUNTRIES — `--host no`, `--host fi` (#369, #380, 2026-09-14).
# `www.adecco.no` and `www.adecco.fi` answer 301 to `www.adecco.com/nb-no` and `/fi-fi`; the
# country's ads are one file of `jobsindex.xml` each (`sitemap-jobs-norway-nb.xml`,
# `sitemap-jobs-finland-fi.xml`, beside `sitemap-jobs-france-fr.xml`), with the same JobPosting
# on the ad (the agency as `hiringOrganization`, «null» strings, zero salaries). What differs is
# named per board: the sitemap file, the language asked for, the ledger key and the country.
BOARDS = {
    "fr": {"file": "sitemap-jobs-france-fr.xml", "lang": "fr-FR,fr;q=0.9", "key": "adecco", "country": "FR", "name": "France"},
    "no": {"file": "sitemap-jobs-norway-nb.xml", "lang": "nb-NO,nb;q=0.9", "key": "adecco-no", "country": "NO", "name": "Norway"},
    "fi": {"file": "sitemap-jobs-finland-fi.xml", "lang": "fi-FI,fi;q=0.9", "key": "adecco-fi", "country": "FI", "name": "Finland"},
    # Italy, 2026-10-31 (#1078). The file is **DECLARED** in `jobsindex.xml`,
    # which lists 60 children — the card had it as guessed from the shape of
    # the other three, and reading the index upgraded that. Note the index
    # also carries `sitemap-jobs-switzerland-it.xml`: `it` here is the
    # COUNTRY Italy, never the Italian-language Swiss front, and no card
    # claims the latter.
    "it": {"file": "sitemap-jobs-italy-it.xml", "lang": "it-IT,it;q=0.9", "key": "adecco-it", "country": "IT", "name": "Italy"},
    # Spain, 2026-12-07 (#1025). **DECLARED** in `jobsindex.xml` beside
    # `sitemap-jobs-unitedstates-es.xml` — `es` here is the COUNTRY Spain, never
    # the Spanish-language US front. `www.adecco.es/robots.txt` serves the home
    # page (305 111 o, the same md5 as `/`, 2026-10-05): the rules that bind are
    # `www.adecco.com`'s, where the sitemap and the ads live.
    "es": {"file": "sitemap-jobs-spain-es.xml", "lang": "es-ES,es;q=0.9", "key": "adecco-es", "country": "ES", "name": "Spain"},
}
BOARD = dict(BOARDS["fr"], code="fr")   # rewired by --host before any request
SITEMAP = BASE + "/" + BOARD["file"]
from _ua import UA
from _withheld import taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# French 06 12 34 56 78 / +33 …, Norwegian 991 29 992 / +47 …, Finnish 040 123 4567 / +358 …
# **Italian mobiles are matched only with a PREFIX or after a cue word, and
# that is measured and not cautious.** A bare `3\d{2} \d{3} \d{3,4}` reads
# exactly like a large amount written in threes: it destroyed `350 000 000`,
# `320 500 000` and `380 000 000` in three of five money samples — a rule on
# PROSE whose cost is to FABRICATE a detection, which is the one cost a
# redaction rule may not have (a nine-digit rule once destroyed 113 of 115
# salaries on another board). Both branches below leave all eight money and
# real-prose samples intact and add NOTHING to the FR/NO/FI forms, measured
# on 6 of 6. **DECLARED LIMIT: a bare `348 123 4567`, with neither prefix nor
# cue, is NOT withheld** — the cost of this limit is to MISS, never to
# destroy, and the Italian front published ZERO contact on three witnesses
# (7 959 characters of prose), so it guards a day that has not come.
PHONE_RE = re.compile(r"(?<![\d+])(?:\+33[\s ]?\(?0?\)?[\s ]?\d(?:[\s .-]?\d{2}){4}|0\d(?:[\s .-]?\d{2}){4}|(?:\+47[\s ]?)?(?:\d{2}[\s ]?\d{2}[\s ]?\d{2}[\s ]?\d{2}|\d{3}[\s ]?\d{2}[\s ]?\d{3})|(?:\+358[\s ]?\(?0?\)?[\s ]?|0)\d{1,3}[\s -]?\d{2,4}[\s -]?\d{2,4}(?:[\s -]?\d{1,3})?|(?:\+39|0039)[\s . -]?3\d{2}[\s . -]?\d{3}[\s . -]?\d{3,4}|(?:cell|cel|tel|telefono|cellulare|contattare|chiamare|numero|recapito)[^\d\n]{0,24}3\d{2}[\s . -]?\d{3}[\s . -]?\d{3,4})(?!\d)", re.I)


# #1398 T5: what a `search` run must produce to count as working — the three keys were
# filled on every one of the 10 records this command emitted in the suite on 2026-12-04.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def use_board(host):
    """`--host fr|no|fi`, a country code or a hostname (`www.adecco.no`) → the board; an unknown one is refused before any request."""
    global BOARD, SITEMAP
    h = (host or "fr").strip().lower()
    for k, b in BOARDS.items():
        if h in (k, f"www.adecco.{k}", f"adecco.{k}", b["country"].lower()):
            BOARD = dict(b, code=k)
            SITEMAP = BASE + "/" + b["file"]
            return BOARD
    die(f"--host {host!r}: not a front this adapter reads — " + ", ".join(f"{k} ({b['name']}, {b['file']})" for k, b in BOARDS.items()))


# **Spain, and only Spain** (#1025, 2026-12-07): nine digits opening on 6–9 (mobile 6/7,
# landline 8/9), `+34`/`0034` optional, separated by spaces or dashes — `612 345 678`,
# `91 123 45 67`, `+34612345678`. None of them was caught by `PHONE_RE` (measured). It runs
# on the ES front alone, so the FR/NO/FI/IT forms and their measured money samples are not
# touched. **DECLARED LIMIT: a DOTTED number (`91.123.45.67`) is NOT withheld** — the dot is
# the Spanish thousands separator, and `900.000.000` must survive; the cost is to MISS, never
# to destroy. 0 contacts on the 8 Spanish ads sampled that evening.
ES_PHONE_RE = re.compile(r"(?<![\d+/.,-])(?:(?:\+|00)34[\s-]?)?[6789](?:[\s-]?\d){8}(?![\d.,])")


def scrub(t):
    """The description names the consultant with e-mail and telephone («anette…@adecco.no, 991 29 992»): withheld."""
    if not t:
        return t
    t = MAIL_RE.sub("[e-mail withheld]", t)
    t = PHONE_RE.sub("[telephone withheld]", t)
    if BOARD.get("code") == "es":
        t = ES_PHONE_RE.sub("[telephone withheld]", t)
    return t
URL_BLOCK_RE = re.compile(r"(?s)<url>(.*?)</url>")
# Reads the plain `<loc>https://…</loc>` and the CDATA-wrapped form both.
# hays.fr serves the second, where the first non-space character after the tag
# is `<` and the strict pattern `<loc>\s*([^<\s]+)` matches nothing at all —
# 0 URLs from a valid 2.37 MB sitemap. See issue #55 and `hays-fr.md`.
LOC_RE = re.compile(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^\s\]<]+)")
MOD_RE = re.compile(r"<lastmod>([^<]*)")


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
        print(f"[{BOARD['key']}] robots.txt for {a['requested_host']} was read from "
              f"{a['host']} — a redirect crossed hosts. A platform that has "
              f"been renamed reaches an adapter this way before it reaches it "
              f"as a rename.", file=__import__("sys").stderr)
    return a



def safe_url(url):
    """Percent-encode the path.

    **3 339 of the 13 293 URLs in the sitemap carry raw UTF-8** — `puy-de-dôme`,
    `côtes-darmor`, `drôme`. Requested as they stand, urllib raises an ascii
    codec error and a quarter of the board is lost. Other clients fail more
    quietly. Encoded, they answer 200.
    """
    p = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(
        (p.scheme, p.netloc, urllib.parse.quote(p.path, safe="/"),
         p.query, p.fragment))


def get(url, retries=2, gone_is_ok=False):
    _robots_gate(url, 'adecco')
    req = urllib.request.Request(safe_url(url), headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
        "Accept-Language": BOARD["lang"],
    })
    for attempt in range(retries + 1):
        try:
            with _gated.urlopen(req, timeout=60) as r:
                waf = r.headers.get("x-amzn-waf-action")
                if waf:
                    die(f"a WAF challenged {url}: HTTP {r.status}, "
                        f"x-amzn-waf-action: {waf}. A 2xx carrying no ad.")
                return decode_body(r.read(), r.headers)[0]
        except urllib.error.HTTPError as e:
            if gone_is_ok and e.code in (404, 410):
                # The sitemap lists ads the site has since retired, and it
                # says so properly: **410 Gone**, not a soft 404 and not a
                # 200 with an empty page. One dead ad is not a dead board,
                # so the sweep counts it and carries on.
                return None
            die(f"adecco returned HTTP {e.code} for {url}")
        except Exception as e:  # noqa: BLE001 - network shape varies
            if attempt == retries:
                die(f"could not reach adecco: {e}")
            time.sleep(2.0)
    return ""


def entries():
    """(url, lastmod) for every French ad.

    The sitemap writes **`<lastmod>` before `<loc>`**, which is the reverse of
    the usual order and of `wttj.py`'s source. A regex written as
    `<loc>…<lastmod>` matches **nothing at all** here and yields an empty board
    with no error — so each `<url>` block is taken whole and its tags looked up
    inside it, in whatever order they come.
    """
    page = get(SITEMAP)
    blocks = URL_BLOCK_RE.findall(page)
    if not blocks:
        die(f"{SITEMAP} parsed to zero <url> blocks out of {len(page)} "
            "characters. That is a read failure, not an empty board: check "
            "the document before believing the count.")
    out = []
    for b in blocks:
        loc = LOC_RE.search(b)
        if not loc:
            continue
        mod = MOD_RE.search(b)
        out.append((loc.group(1), (mod.group(1).strip() if mod else None)))
    if not out:
        # Zero <loc> inside a non-zero number of <url> blocks is impossible in
        # a valid sitemap, so the reader is wrong rather than the board empty.
        # That arithmetic — not the pattern — is what exposed the CDATA trap
        # on hays.fr. Issue #55.
        die(f"{SITEMAP} gave zero URLs out of {len(blocks)} <url> blocks. "
            "That combination cannot occur in a valid sitemap: it is a "
            "reading fault, not an empty board. Check <loc> for a wrapper "
            "this extractor does not handle.")
    return out


def description_text(raw):
    """The ad body as readable text.

    It arrives **escaped twice**: `&#60;div class&#61;&#34;…` is `<div
    class="…` written with numeric entities, so one unescape yields HTML and
    the tags then have to come out. Passed through as it stands, a cover letter
    would be written from `&#60;strong&#62;`.
    """
    if not raw:
        return None
    txt = html_mod.unescape(raw)
    txt = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>", "\n", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html_mod.unescape(txt)
    txt = re.sub(r"[ \t]+", " ", txt)
    return re.sub(r"\n{3,}", "\n\n", txt).strip()


def clean(v):
    """Trim the trailing spaces this board puts on almost every value."""
    if isinstance(v, str):
        v = v.strip()
        # The literal four-character string, not JSON null. A truthiness test
        # passes it; see the adapter doc.
        return None if v.lower() == "null" or v == "" else v
    return v


def money(v):
    """A salary figure, or None when the board wrote zero.

    `12.46 → 0 → Heure` is not a range from 12.46 to nothing; it is an hourly
    rate with no ceiling given. `0 → 0` is not a wage at all. Passing either
    through as a number invites a reader to print "12.46 to 0 €".
    """
    v = clean(v)
    if v is None:
        return None
    try:
        return None if float(str(v)) == 0 else v
    except ValueError:
        return v


def card(url, lastmod):
    page = get(url, gone_is_ok=True)
    ident = url.rstrip("/").rsplit("/", 1)[-1]
    if page is None:
        return {"id": ident, "ledger_id": f"{BOARD['key']}:{ident}", "url": url,
                "gone": True}
    # One reader for every board's ld+json: tolerant of the quote style
    # on the script tag, and strict=False on the parse. Issue #76.
    jp = (postings(page) or [None])[-1]
    if jp is None:
        return {"id": ident, "ledger_id": f"{BOARD['key']}:{ident}", "url": url,
                "json_ld": False}
    addr = one(jp.get("jobLocation")).get("address") or {}
    sal = one(jp.get("baseSalary")).get("value") or {}
    _emis = {
        "id": ident,
        "ledger_id": f"{BOARD['key']}:{ident}",
        "source": BOARD["key"],
        "url": url,
        "job_id": clean(jp.get("jobId")),
        "title": clean(jp.get("title")),
        # Always the agency. Kept so nobody re-derives it, and flagged so
        # nobody mistakes it for the workplace.
        "company": clean(one(jp.get("hiringOrganization")).get("name")),
        "employer_is_the_agency": True,
        "locality": clean(addr.get("addressLocality")),
        # The department, spelled out. This is the only reliable one —
        # never the URL, see the doc.
        "region": clean(addr.get("addressRegion")),
        # Present on every ad and empty on every ad.
        "postcode": clean(addr.get("postalCode")),
        "country": clean(addr.get("addressCountry")) or clean(jp.get("country")),
        # French free text — "Temps plein" — or the string "null". Never the
        # schema.org vocabulary this field is supposed to carry.
        "contract_text": clean(jp.get("employmentType")),
        "remote": clean(jp.get("isRemote")),
        # `baseSalary` is present on every ad and **means something on two
        # thirds of them**: 0–0 came back on 6 of 17, and `maxValue` is 0 on
        # every hourly ad measured. Zero is not a wage, so it is emitted as
        # absent rather than as a number a reader would put in a range.
        "salary_min": money(sal.get("minValue")),
        "salary_max": money(sal.get("maxValue")),
        # "Heure", "Annuel", or absent. Not a schema unitText either.
        "salary_unit": clean(sal.get("unitText")),
        # `currency` holds **"France "** on every ad — the country, in the
        # currency field. Emitted under a name that says what it is.
        "currency_field_holds_a_country": one(jp.get("baseSalary")).get(
            "currency"),
        "sector": clean(jp.get("industryTypeTitle")),
        "published": clean(jp.get("datePosted")),
        # Not a formula: 46 to 62 days across the sample, nine of seventeen at
        # 60. A real per-ad date, which is rare enough to say.
        "valid_through": clean(jp.get("validThrough")),
        "lastmod": lastmod,
        "description": scrub(description_text(jp.get("description"))),
        "json_ld": True,
    }
    # #1321 : the declaration was a CONSTANT `True` on every record; it is now READ
    # off the markers `scrub` wrote in this record, through the one point.
    _emis["withheld_fields"] = taken(_emis) or None
    if withheld_a_contact(_emis["withheld_fields"] or ()):
        _emis["contacts_withheld"] = True
    return _emis


def cmd_discover(a):
    rows = entries()
    n = 0
    for url, mod in rows:
        if a.since and (mod or "") < a.since:
            continue
        ident = url.rstrip("/").rsplit("/", 1)[-1]
        print(json.dumps({"url": url, "id": ident,
                          "ledger_id": f"{BOARD['key']}:{ident}", "source": BOARD["key"], "lastmod": mod},
                         ensure_ascii=False))
        n += 1
        if a.limit and n >= a.limit:
            break
    print(f"[{BOARD['key']}] {n} of {len(rows)} ads in the {BOARD['name']} sitemap",
          file=sys.stderr)
    print(f"[{BOARD['key']}] these are URLs. The department in the slug is truncated "
          "and unusable — read the doc before filtering on it.",
          file=sys.stderr)


def cmd_search(a):
    rows = entries()
    print(f"[{BOARD['key']}] {len(rows)} ads in the {BOARD['name']} sitemap", file=sys.stderr)
    if a.since:
        rows = [r for r in rows if (r[1] or "") >= a.since]
        print(f"[{BOARD['key']}] {len(rows)} since {a.since}", file=sys.stderr)
    if a.ville:
        v = a.ville.strip().lower()
        before = len(rows)
        rows = [r for r in rows if v in r[0].lower()]
        print(f"[{BOARD['key']}] {len(rows)} of {before} match --ville {a.ville!r} "
              "in the slug, filtered before any fetch", file=sys.stderr)
    want = (a.region or "").strip().lower() or None
    kept, dropped, read, gone = 0, 0, 0, 0
    for url, mod in rows:
        if a.limit and kept >= a.limit:
            break
        if read >= a.pages * 20:
            break
        c = card(url, mod)
        read += 1
        if c.get("gone"):
            gone += 1
            time.sleep(a.delay)
            continue
        if want:
            got = (c.get("region") or "").lower()
            if got != want:
                dropped += 1
                time.sleep(a.delay)
                continue
        print(json.dumps(c, ensure_ascii=False))
        kept += 1
        time.sleep(a.delay)
    print(f"[{BOARD['key']}] {kept} kept, {read} ads read", file=sys.stderr)
    if gone:
        print(f"[{BOARD['key']}] {gone} were already gone — the sitemap lists retired "
              "ads and the site answers 410 for them, which is honest and "
              "worth saying rather than hiding", file=sys.stderr)
    if dropped:
        print(f"[{BOARD['key']}] {dropped} dropped by --region. The department cannot "
              "be known before reading the ad: the sitemap slug truncates it "
              "— 'seine-et-marne' becomes 'marne' — so filtering costs a "
              "fetch per ad. Narrow with --since first.", file=sys.stderr)


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("discover", help="ad URLs from the country's sitemap")
    d.add_argument("--host", help="fr (default) · no · fi · it · es — the country's front, or its hostname")
    d.add_argument("--since", help="keep lastmod >= this ISO date")
    d.add_argument("--limit", type=int)
    d.set_defaults(func=cmd_discover)

    s = sub.add_parser("search", help="read ads, optionally by department")
    s.add_argument("--host", help="fr (default) · no · fi · it · es — the country's front, or its hostname")
    s.add_argument("--region", help="department spelled out, e.g. Morbihan — "
                   "checked on the ad, so it costs one fetch per candidate")
    s.add_argument("--ville", help="substring of the URL slug, e.g. lorient. "
                   "Free: it filters before fetching. The commune is in the "
                   "slug; the department in it is truncated and unusable")
    s.add_argument("--all", action="store_true", help="no department filter")
    s.add_argument("--since", help="keep lastmod >= this ISO date")
    s.add_argument("--pages", type=int, default=3, help="20 ads read each")
    s.add_argument("--limit", type=int)
    s.add_argument("--delay", type=float, default=0.6)
    s.set_defaults(func=cmd_search)

    a = p.parse_args()
    use_board(getattr(a, "host", None))
    if a.cmd == "search" and a.region and BOARD["code"] != "fr":
        die("--region is the French department spelled out; the Norwegian and Finnish fronts carry no such field — use --ville on the slug, or --all")
    if a.cmd == "search" and not (a.region or a.ville or a.since or a.all):
        die("give --ville, --region, --since or --all. Without one of them the "
            "sweep reads all 13 293 ads one page load at a time.")
    a.func(a)


if __name__ == "__main__":
    main()
