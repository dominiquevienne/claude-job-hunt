#!/usr/bin/env python3
"""CaribbeanJobs.com (`www.caribbeanjobs.com`): one country at a time, every list its landing
page links (categories and regions), each walked with the pager the list writes, adverts
deduplicated by id across lists.

  caribbeanjobs.py list --country JM|TT|BB|DM|VC|AG|LC [--limit N]

THE RULES (#1982): **ClaudeBot is named and refused**; Claude-User falls under `*`, which allows
the landing pages, the lists, `?Page=N` and the adverts. Every URL is guarded with
`agents=("claude-user",)` and we present as Claude-User.

THE ROUTE

`/browse-all` links `/Jamaica` and `/Trinidad-and-Tobago`; `/job-locations` links `/Barbados`, `/Dominica` and
`/St-Vincent-and-the-Grenadines` (#2557, 2026-12-20), and `/Antigua-and-Barbuda` (#2821, 2026-12-23: its landing page
links one list, `/Antigua-and-Barbuda/St-John-Jobs`; 3 adverts). Jamaica, Trinidad and Barbados: each landing page links its lists,
`/<Country>/<Category-or-Region>-Jobs` (36 for Jamaica on 2026-12-09); the six adverts on the
landing page itself are site-wide features and are not read. Each list is server-rendered, 25
cards a page, and writes its pager `?Page=N`; the walk follows it to the highest page the pages
name. `?PerPage=100` is also written but not used: the default is the page as served. An advert
sits in several lists (a category AND a region), so **records are deduplicated by advert id**,
and the run line says how many list appearances were repeats. **No total is stated** anywhere
the adapter reads.

THE RECORD — FROM THE CARD

Id (`jobId`), title, company (empty when the card hides it), salary as shown, «Updated
DD/MM/YYYY» (`updated`), places, URL `/<slug>-Job-<id>.aspx`. **The card's short description is
never emitted** (#75: only `KEEP` leaves). The lists show live adverts only; no deadline is
written on the card. 2 s between requests.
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

from _invisible import visible
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.caribbeanjobs.com"
BASE = f"https://{HOST}"
AGENTS = ("claude-user",)
COUNTRIES = {"JM": "Jamaica", "TT": "Trinidad-and-Tobago", "BB": "Barbados",   # the instances exercised; others are not guessed
             "DM": "Dominica", "VC": "St-Vincent-and-the-Grenadines", "AG": "Antigua-and-Barbuda", "LC": "St-Lucia",
             "BS": "Bahamas", "BM": "Bermuda", "KY": "Cayman-Islands", "GY": "Guyana", "AI": "Anguilla",
             "VG": "British-Virgin-Islands", "GD": "Grenada", "KN": "St-Kitts-and-Nevis", "SR": "Suriname"}
# #2557: these landing pages link no category lists of their own, but ONE whole-country list,
# `/East-Caribbean/<Country>-Jobs` — read only when the landing page links it.
WHOLE_COUNTRY = {"DM", "VC", "AI", "VG", "GD", "KN"}
# #2833: a landing page that links no list but carries the site's own GET search form, «Find Jobs In <country>», whose
# place select opens on the whole country; its submission as served (Keywords empty) is a read (Q88). Measured, not guessed.
SEARCHED = {"LC", "SR"}
FORM = re.compile(r'<p class="job-finder__title">Find Jobs In ([^<]+)</p>\s*<form class="job-finder__form" method="get" '
                  r'action="/ShowResults\.aspx">(.*?)</form>', re.S)
# #2557: a PROMOTED card is `job-card highlighted`, and its link carries `?p=1|application_confirmed` then `alt=promoted`.
CARD = re.compile(r'<div class="module job-result job-card(?: highlighted)?\s*">(.*?)(?=<div class="module job-result job-card(?: highlighted)?\s*">|\Z)', re.S)
TITLE = re.compile(r"<a jobId=\"(\d+)\" href='(/[^'?]*-Job-\1\.aspx)(?:\?[^']*)?'[^>]*>(.*?)</a>", re.S)
COMPANY = re.compile(r'<h3 itemprop="name" class="job-card__company">(.*?)</h3>', re.S)
SALARY = re.compile(r'job-card__meta-item--salary">(.*?)</li>', re.S)
UPDATED = re.compile(r'job-card__meta-item--date">\s*Updated\s+(\d{2})/(\d{2})/(\d{4})')
PLACES = re.compile(r'job-card__meta-item--location">(.*?)</li>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "salary_as_shown", "locations", "updated")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[caribbeanjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    # #2824: a title served with U+200B between its letters (advert 243382, 2026-12-23) prints and never matches
    return visible(re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip())


def lists(landing, country_path, whole=False):
    """The lists the landing page links, in its order, each once; for a whole-country instance, only that one list."""
    if whole:
        p = f"/East-Caribbean/{country_path}-Jobs"
        return [p] if re.search(r"""href=["']""" + re.escape(p) + r"""["']""", landing) else []   # written in double quotes
    out = []
    for p in re.findall(r"href='(/" + re.escape(country_path) + r"/[A-Za-z0-9-]+-Jobs)'", landing):
        if p not in out:
            out.append(p)
    return out


def pages_named(page, path):
    """The page numbers the list writes for itself (its pager uses double quotes, its cards single); a search list writes
    `&amp;Page=N` after its own query, sometimes with the scheme and host."""
    return {int(n) for n in re.findall(r"""href=["'](?:https?://""" + re.escape(HOST) + r""")?""" + re.escape(path)
                                       + r"""[?&]Page=(\d+)["']""", htmlmod.unescape(page or ""))}


def searched(landing, country_path):
    """The search list the landing page's own form submits as served: its place select's FIRST option, the whole country.
    The form must name this country, or nothing is read."""
    f = FORM.search(landing or "")
    if not f or f.group(1).strip().replace(" ", "-") != country_path.replace(".", ""):
        return []
    sel = re.search(r'<select[^>]*\bname="Location"[^>]*>\s*<option[^>]*\bvalue="(\d+)"', f.group(2))
    return [f"/ShowResults.aspx?Keywords=&Location={sel.group(1)}"] if sel else []


def cards(page, cc):
    out = []
    for block in CARD.findall(page):
        t = TITLE.search(block)
        if not t:
            continue
        c, s, u, p = COMPANY.search(block), SALARY.search(block), UPDATED.search(block), PLACES.search(block)
        places = [text(x) for x in re.findall(r"<a [^>]*>(.*?)</a>", p.group(1))] if p else []
        out.append({"source": "caribbeanjobs", "country": cc, "ledger_id": f"caribbeanjobs:{t.group(1)}", "id": t.group(1),
                    "url": BASE + t.group(2), "title": text(t.group(3)) or None,
                    "employer": (text(c.group(1)) if c else "") or None, "salary_as_shown": (text(s.group(1)) if s else "") or None,
                    "locations": places, "updated": f"{u.group(3)}-{u.group(2)}-{u.group(1)}" if u else None})
    return out


def cmd_list(a, get=None):
    get = get or fetch
    cc = a.country.upper()
    if cc not in COUNTRIES:
        die(f"--country {a.country}: not an exercised instance ({', '.join(COUNTRIES)}).")
    cpath = COUNTRIES[cc]
    landing_url = f"{BASE}/{cpath}"
    code, landing = get(landing_url)
    paths = ((searched(landing, cpath) if cc in SEARCHED else lists(landing, cpath, cc in WHOLE_COUNTRY))
             if code == 200 else [])
    if not paths:
        die(f"{landing_url}: HTTP {code}, no list linked — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    seen, emitted, appearances, unread, pages_read = set(), 0, 0, [], 0
    for path in paths:
        last, n = 1, 1
        while n <= last:
            url = BASE + path + ("" if n == 1 else ("&" if "?" in path else "?") + f"Page={n}")
            code, page = get(url)
            got = cards(page, cc) if code == 200 else []
            if code != 200 or (n > 1 and not got):
                unread.append(url)
                note(f"{url}: HTTP {code}, {len(got)} card(s) — not read, named here")
                break
            pages_read += 1
            last = max([last] + list(pages_named(page, path)))
            for rec in got:
                appearances += 1
                if rec["id"] in seen:
                    continue
                seen.add(rec["id"])
                print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
                emitted += 1
                if a.limit and emitted >= a.limit:
                    break
            if a.limit and emitted >= a.limit:
                break
            n += 1
        if a.limit and emitted >= a.limit:
            break
    note(f"{cpath}: {len(paths)} list(s) linked by the landing page, {pages_read} page(s) read, {len(unread)} unread; "
         f"{appearances} card appearance(s), {appearances - len(seen)} of them an advert already met in another list; "
         f"**{emitted} emitted** — the site states no total.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="CaribbeanJobs.com: a country's lists as its landing page links them, deduplicated by advert id.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk every list of one country")
    s_.add_argument("--country", required=True, help=" | ".join(COUNTRIES))
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
