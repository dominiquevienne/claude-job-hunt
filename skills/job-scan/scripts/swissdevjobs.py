#!/usr/bin/env python3
"""Read swissdevjobs.ch — Swiss tech roles, with a salary on almost every ad.

A real multi-employer board, unlike the per-tenant ATS family in `ats.py`: one
request returns every live vacancy, and the employer is named on each.

    GET https://swissdevjobs.ch/api/jobsLight

No key, no cookie, no browser, no paging. `robots.txt` disallows `/api/` for
`Meta-ExternalAgent` by name and for nobody else.

Two fields make this board worth more than its size:

  * a salary range on 169 of 170 ads — an employer's own figure, tier (A), where
    most boards publish none at all;
  * latitude and longitude on 170 of 170 — so `--near` filters by real distance
    instead of guessing a commute from a place name.

The list keeps postings for years and carries no closing date: one active since
more than `--max-age` days (60; #2167) is counted and not emitted.
`--posted-within-days`, when given, is the limit instead.

Usage:
  swissdevjobs.py list [--search laravel] [--tech PHP] [--city Zurich]
                       [--remote] [--max-age 60 | --posted-within-days 30] [--salary-min 120000]
                       [--seniority Senior] [--near 46.52,6.63 --radius-km 60]
                       [--with-description]
  swissdevjobs.py ad    --slug <jobUrl slug>
  swissdevjobs.py check --slug <jobUrl slug>
"""

from __future__ import annotations
import _console  # noqa: F401  (patches argparse's writer -- see #1166)

import argparse
import datetime as dt
import json
import math
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _robots import allowed as robots_allowed, full_path
from _locations import matches_city

from _ua import UA, browser_fallback
from _open import Open, add_max_age, today_utc
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
API = "https://swissdevjobs.ch/api/jobsLight"
SITE = "https://swissdevjobs.ch"


# #1398 T5 lot 5: what a `list` run must produce to count as working — measured LIVE on
# 2026-12-07 06:12–06:16Z: title, url, ledger_id filled on every one of the 202 records it emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "swissdevjobs", "host": "swissdevjobs.ch", "by": "terms", "clause": "§ 1.26",
           "says": "Users, Customers and 3rd Parties are not permitted to use any automated tools (including but not "
                   "limited to: scripts, bots, AI, repeaters, software) in order to access the website content or it's "
                   "functionalities.",
           "note": "the clause names AI",
           "at": "https://static.swissdevjobs.ch/documents/Terms-And-Conditions-2026-current.pdf", "read": "2026-12-10"}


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
    _refusal.stop(REFUSED)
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



def get_json(url):
    _robots_gate(url, 'swissdevjobs')
    try:
        r = _gated.urlopen(
            urllib.request.Request(url, headers={
                "User-Agent": UA, "Accept": "application/json"}), timeout=60)
        return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            die(*browser_fallback("swissdevjobs.ch", True, e.code, url))
        die(f"{url} returned HTTP {e.code}")
    except Exception as e:  # noqa: BLE001 - network shape varies by platform
        die(f"could not reach {urllib.parse.urlparse(url).netloc}: {e}")


def head_status(url):
    _robots_gate(url, 'swissdevjobs')
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    try:
        return _gated.urlopen(req, timeout=30).status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:  # noqa: BLE001
        return None


def fold(s):
    """Diacritics and case only — **and deliberately not `_locations.fold`.**

    This is used for the keyword and technology filters, where the shared
    fold would be wrong: it squeezes punctuation for city names, so `C++`
    becomes `c` and `C#` becomes `c`, and a search for either would match
    every row containing the letter. City comparison uses
    `_locations.matches_city`; text search keeps this. #132.
    """
    s = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def fetch_board():
    d = get_json(API)
    if not isinstance(d, list):
        die("swissdevjobs returned something that is not the job list — the "
            "endpoint shape changed. Do not fall back to /api/jobs: it is "
            "deprecated and answers a plain-text notice with HTTP 200.")
    if not d:
        # **`0 of 0 postings kept` was the whole report** — #181, batch 5.
        # This endpoint is the entire board (193 on 2026-09-11); an empty
        # list from it is the endpoint gone quiet, not a Swiss market with
        # no developer jobs. The shape check above passes on `[]`.
        die("swissdevjobs answered with an EMPTY job list — a valid JSON "
            "list of zero entries. That is not an empty board: this endpoint "
            "serves the whole board and held 193 postings on 2026-09-11. "
            "Report it with the board-request skill.", 6)
    return d


def row(j, distance_km=None, with_description=False):
    slug = j.get("jobUrl")
    city = j.get("actualCity")
    npa = j.get("postalCode")
    out = {
        "id": j.get("_id"),
        "ledger_id": f"swissdevjobs:{j.get('_id')}",
        "url": f"{SITE}/jobs/{slug}" if slug else None,
        "apply_url": f"{SITE}/jobs/{slug}" if slug else None,
        "title": j.get("name"),
        "company": j.get("company"),
        "location": " ".join(x for x in (npa, city) if x) or None,
        # Street, postcode and town, straight from the employer. The job-room-ch
        # module records these as the fields most often missing from a PRE.
        "address": {k: v for k, v in (("street", j.get("address")),
                                      ("postal_code", npa),
                                      ("locality", city)) if v} or None,
        "published": j.get("activeFrom"),
        # An employer's own figure — tier (A) in shared/salary-estimate.md, not
        # an estimate. Present on all but one ad of the board.
        "salary_from": j.get("annualSalaryFrom"),
        "salary_to": j.get("annualSalaryTo"),
        "salary_currency": "CHF" if j.get("annualSalaryFrom") else None,
        "day_rate_from": j.get("contractRateFrom"),
        "day_rate_to": j.get("contractRateTo"),
        "technologies": j.get("technologies") or [],
        "seniority": j.get("expLevel"),
        "job_type": j.get("jobType"),
        "workplace": j.get("workplace"),
        "remote": j.get("workplace") == "remote",
        "latitude": j.get("latitude"),
        "longitude": j.get("longitude"),
        # "Yes"/"No" strings, NOT booleans — and "Yes" is rare (2 of 170
        # measured). Reading the key's presence as a yes overstates it by two
        # orders of magnitude.
        "visa_sponsorship": j.get("hasVisaSponsorship"),
        "company_size": j.get("companySize"),
        "company_type": j.get("companyType"),
    }
    if distance_km is not None:
        out["distance_km"] = round(distance_km, 1)
    if with_description:
        # jobsLight carries no description — the name says so. The ad page is
        # client-rendered, so there is no no-browser route to the body text.
        out["description"] = None
        out["description_note"] = (
            "not available: /api/jobsLight carries no body text and the ad page "
            "is client-rendered. Open the url in a browser, or paste the text "
            "into cover-letter.")
    return out


def keep(j, a):
    if a.search:
        hay = fold(f"{j.get('name')} {j.get('company')} {j.get('techCategory')}")
        if fold(a.search) not in hay:
            return False
    if a.tech:
        techs = [fold(t) for t in (j.get("technologies") or [])]
        if not any(fold(t) in techs for t in a.tech):
            return False
    if not matches_city(j.get("actualCity"), a.city):
        return False
    if a.remote and j.get("workplace") != "remote":
        return False
    if a.seniority and fold(a.seniority) != fold(j.get("expLevel")):
        return False
    if a.salary_min:
        top = j.get("annualSalaryTo") or j.get("annualSalaryFrom")
        if not top or top < a.salary_min:
            return False
    if a.posted_within_days:
        raw = (j.get("activeFrom") or "")[:10]
        try:
            age = (dt.date.today() - dt.date.fromisoformat(raw)).days
        except ValueError:
            return False
        if age > a.posted_within_days:
            return False
    return True


def cmd_list(a, today=None):
    o = Open(today or today_utc(), max_age=a.max_age)
    board = fetch_board()
    origin = None
    if a.near:
        try:
            lat, lon = (float(x) for x in a.near.split(","))
        except ValueError:
            die("--near wants 'lat,lon', e.g. --near 46.52,6.63")
        origin = (lat, lon)

    kept = []
    for j in board:
        if j.get("isPaused"):
            continue
        if not keep(j, a):
            continue
        dist = None
        if origin:
            if j.get("latitude") is None or j.get("longitude") is None:
                continue
            dist = haversine(origin[0], origin[1], j["latitude"], j["longitude"])
            if a.radius_km and dist > a.radius_km:
                continue
        if not a.posted_within_days:   # the user's own limit, when given, was applied by `keep`
            if not o.keep(None, j.get("activeFrom")):
                continue
        kept.append((dist, j))

    if origin:
        kept.sort(key=lambda p: p[0])

    print(f"[swissdevjobs] {len(kept)} of {len(board)} postings kept"
          + ("" if a.posted_within_days else "; " + o.said()), file=sys.stderr)
    if origin and a.radius_km:
        print(f"  within {a.radius_km} km of {a.near} — straight-line distance, "
              "not travel time", file=sys.stderr)
    for dist, j in kept:
        print(json.dumps(row(j, dist, a.with_description), ensure_ascii=False))

    # This board is German-speaking Switzerland. Saying so on every run beats
    # letting an empty result read as "nothing is hiring".
    if not kept:
        print("  note: swissdevjobs is overwhelmingly Zurich/Bern/Basel — on a "
              "measured full board, 2 of 170 ads were in Suisse romande and 4 "
              "were remote. An empty result here is usually the board, not the "
              "market.", file=sys.stderr)
    return 0


def find_by_slug(board, slug):
    want = fold(slug)
    return next((j for j in board if fold(j.get("jobUrl")) == want), None)


def cmd_ad(a):
    j = find_by_slug(fetch_board(), a.slug)
    if j is None:
        die(f"no live posting with slug {a.slug!r} — it was filled or pulled. "
            "Record it as discarded.", code=3)
    print(json.dumps(row(j, None, with_description=True),
                     ensure_ascii=False, indent=1))
    return 0


def cmd_check(a):
    j = find_by_slug(fetch_board(), a.slug)
    if j is not None and not j.get("isPaused"):
        verdict, why = "open", "listed in /api/jobsLight"
    elif j is not None:
        verdict, why = "paused", "listed but flagged isPaused"
    else:
        # The listing is the authority; the page is a second opinion that
        # happens to be usable here because a wrong slug really does 404
        # instead of returning the SPA shell.
        code = head_status(f"{SITE}/jobs/{a.slug}")
        verdict = "closed" if code == 404 else "unknown"
        why = (f"absent from /api/jobsLight and the ad page returned {code}"
               if code == 404 else
               f"absent from /api/jobsLight but the ad page returned {code} — "
               "not conclusive, check by hand")
    print(json.dumps({"slug": a.slug, "verdict": verdict, "why": why,
                      "url": f"{SITE}/jobs/{a.slug}"}, ensure_ascii=False))
    return 0 if verdict in ("open", "paused") else 3


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    li = sub.add_parser("list", help="the whole board, filtered locally")
    li.add_argument("--search", help="matched on title, company and category")
    li.add_argument("--tech", action="append",
                    help="technology tag, repeatable (e.g. --tech PHP --tech Laravel)")
    li.add_argument("--city")
    li.add_argument("--remote", action="store_true")
    li.add_argument("--seniority", help="Junior | Regular | Senior | Lead")
    li.add_argument("--salary-min", type=int,
                    help="keep ads whose top of range reaches this (CHF/year)")
    li.add_argument("--posted-within-days", type=int, help="the age limit you want, in place of --max-age")
    add_max_age(li)
    li.add_argument("--near", help="'lat,lon' to sort and filter by distance")
    li.add_argument("--radius-km", type=float)
    li.add_argument("--with-description", action="store_true",
                    help="adds an explicit note that no body text exists here")

    ad = sub.add_parser("ad", help="one posting in full")
    ad.add_argument("--slug", required=True)

    ck = sub.add_parser("check", help="is this posting still live?")
    ck.add_argument("--slug", required=True)

    a = p.parse_args()
    return {"list": cmd_list, "ad": cmd_ad, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
