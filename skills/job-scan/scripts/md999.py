#!/usr/bin/env python3
"""999.md (Moldova) — the national classifieds' job VACANCIES, group by group, through the page's own query.

  md999.py jobs [--group N] [--limit N]

WHERE THE LIST COMES FROM

The work sitemap the rules declare (`/sitemaps/sitemap-work-ro.xml`) names 23
group pages, `/ro/work/list/<id>` («Afaceri auto», «Vânzări și servicii
clienți» …). Each group page is a Next.js page whose server payload carries
`searchAdsVariables.input`, the exact search it runs: its trades
(`subCategoryIds`), the vacancy filter (`filterId 16, featureId 1, optionIds
[983]` = «Post vacant», so CVs are left out), the date sort, 60 a page. The
browser pages it through `POST /graphql`, operation `SearchAds`, which answers
`ads` and `count` (1 078 for «Afaceri auto» on 2026-12-08). The adapter takes
that input AS THE PAGE WRITES IT and pages it the same way, until the `count`.

THE QUERY ASKS FOR NOTHING PERSONAL

The page's own query asks for the owner's login, the contact person, the
phone numbers and the body (which carries telephones too). This adapter's
query, built from the field names the page uses, asks for id, title, date,
trade, offer type, city, salary, schedule and company only. **No contact, no
owner, no body is ever requested**, so none can be carried.

THE SALARY

`salary` is a structured value: `value`, `value_to`, `unit` (`UNIT_MDL`) and
`is_hidden`. The currency is the unit's own code; a hidden salary, or a unit
that names no currency, is not carried as a number.

The title is the advertiser's own text and goes through the telephone and
e-mail scrub; any marker is declared (`contacts_withheld`).

`url` is `/ro/<id>`, the address the list links. The rules address `*` with
`Disallow: /api/` and others that do not touch these paths; no `Crawl-delay`;
2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _withheld import taken, withheld_a_contact
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "999.md"
ROOT = f"https://{HOST}"
SITEMAP = f"{ROOT}/sitemaps/sitemap-work-ro.xml"
GRAPHQL = f"{ROOT}/graphql"
GROUP = re.compile(r"^https://999\.md/ro/work/list/(\d+)$")
LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")
PUSH = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
VACANCY = 983                         # «Post vacant», the offer type the page filters on
CURRENCY_UNIT = re.compile(r"^UNIT_([A-Z]{3})$")
# Moldovan numbers: +373 or 0, then 8 digits (one title of 4 852 carried one on 2026-12-08)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?373[\s-]?|0)\d{2}[\s-]?\d{3}[\s-]?\d{3}(?!\d)")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

QUERY = """query SearchAds($input: Ads_SearchInput!, $locale: Common_Locale) {
  searchAds(input: $input) {
    ads {
      id
      title
      reseted(input: {format: "2 Jan. 2006, 15:04", locale: $locale, timezone: "Europe/Chisinau", getDiff: false})
      subCategory { id title { translated } parent { id title { translated } } }
      offerType: feature(id: 1) { id value }
      city: feature(id: 8) { id value }
      salary: feature(id: 2508) { id value }
      workSchedule: feature(id: 260) { id value }
      company: feature(id: 2563) { id value }
    }
    count
  }
}"""

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1505: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every vacancy emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "999-md", "host": "999.md", "by": "terms", "clause": "the rule on users' content",
           "says": "Fără acordul 999.md, este interzisă utilizarea (inclusiv extragerea din baza de date, colectarea, "
                   "înregistrarea, sistematizarea, transferul, distribuirea, copierea, reproducerea) conținutului generat "
                   "de către utilizatori […] prin orice mijloace și în orice scopuri",
           "means": "without the agreement of 999.md, using the content its users generate is forbidden by any means and for "
                   "any purpose, extraction from the database, collection, recording, sorting, transfer, distribution, "
                   "copying and reproduction included",
           "held": "its terms have not been read again in full, so nobody can say whether they set a penalty against the user",
           "note": "the clause names no robot: it names the act a sweep performs, and the doubt is read prudently",
           "at": "https://999.md/ro/info/rules", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[md999] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url, payload=None):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept-Language": "ro-RO,ro;q=0.9,en;q=0.8"}
    data = None
    if payload is not None:
        headers.update({"Content-Type": "application/json", "Accept": "*/*", "lang": "ro", "source": "desktop"})
        data = json.dumps(payload).encode()
    req = urllib.request.Request(wire_url(url), data=data, headers=headers)
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def page_input(page):
    """The `searchAdsVariables.input` the group page runs — None when the payload does not carry it."""
    p = "".join(json.loads('"' + c + '"') for c in PUSH.findall(page)) if PUSH.search(page) else ""
    i = p.find('"searchAdsVariables":')
    if i < 0:
        return None
    try:
        v, _ = json.JSONDecoder().raw_decode(p, i + len('"searchAdsVariables":'))
    except ValueError:
        return None
    inp = v.get("input") if isinstance(v, dict) else None
    if not isinstance(inp, dict) or not inp.get("subCategoryIds"):
        return None
    vac = [f for f in inp.get("filters") or [] if f.get("filterId") == 16
           and any(VACANCY in (x.get("optionIds") or []) for x in f.get("features") or [])]
    return inp if vac else None


def translated(fv):
    v = (fv or {}).get("value") if isinstance(fv, dict) else None
    if isinstance(v, dict):
        return v.get("translated") or None
    return str(v).strip() or None if v not in (None, "") else None


def salary(fv):
    v = (fv or {}).get("value") if isinstance(fv, dict) else None
    if not isinstance(v, dict) or v.get("is_hidden"):
        return {}
    unit = CURRENCY_UNIT.match(str(v.get("unit") or ""))
    lo, hi = v.get("value"), v.get("value_to")
    nums = [x for x in (lo, hi) if isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0]
    if not unit or not nums:
        return {}
    return {"salary_min": nums[0], "salary_max": nums[-1] if len(nums) > 1 else None,
            "salary_currency": unit.group(1)}


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s))


def record(ad, group_id):
    aid = str(ad.get("id") or "")
    title = scrub((ad.get("title") or "").strip())
    if not aid.isdigit() or not title:
        return None
    offer = ((ad.get("offerType") or {}).get("value") or {}) if isinstance(ad.get("offerType"), dict) else {}
    sub = ad.get("subCategory") or {}
    rec = {
        "source": "md999", "country": "MD",
        "ledger_id": f"md999:{aid}", "id": aid, "url": f"{ROOT}/ro/{aid}",
        "title": title,
        "employer": translated(ad.get("company")),
        "location": translated(ad.get("city")),
        "schedule": translated(ad.get("workSchedule")),
        "trade": ((sub.get("title") or {}).get("translated")) if isinstance(sub, dict) else None,
        "group_id": group_id,
        "posted_text": ad.get("reseted") or None,
        "vacancy": isinstance(offer, dict) and offer.get("value") == VACANCY,
    }
    rec.update(salary(ad.get("salary")))
    held = taken(rec)
    if held:
        rec["withheld_fields"] = held
        if withheld_a_contact(held):
            rec["contacts_withheld"] = True
    return rec


def groups():
    code, xml = fetch(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}.")
    out = []
    for loc in LOC.findall(xml):
        m = GROUP.match(loc)
        if m and m.group(1) not in out:
            out.append(m.group(1))
    if not out:
        die(f"{SITEMAP}: no `/ro/work/list/<id>` — the sitemap changed; a misreading.", EXIT_PARTIAL)
    return out


def cmd_jobs(a):
    gids = [str(a.group)] if a.group else groups()
    seen, emitted, bad, not_vacancy, stated, failed = set(), 0, 0, 0, 0, []
    for gid in gids:
        url = f"{ROOT}/ro/work/list/{gid}"
        code, page = fetch(url)
        inp = page_input(page) if code == 200 else None
        if inp is None:
            failed.append(f"group {gid}: " + (f"HTTP {code}" if code != 200 else "no search input with the vacancy filter"))
            continue
        size = int(((inp.get("pagination") or {}).get("limit")) or 60)
        skip, count = 0, None
        while count is None or skip < count:
            inp = dict(inp, pagination={"limit": size, "skip": skip})
            code, body = fetch(GRAPHQL, {"operationName": "SearchAds", "query": QUERY,
                                         "variables": {"input": inp, "locale": "ro_RO"}})
            try:
                res = json.loads(body)["data"]["searchAds"] if code == 200 else None
            except (ValueError, KeyError, TypeError):
                res = None
            if not isinstance(res, dict) or not isinstance(res.get("ads"), list):
                failed.append(f"group {gid} skip {skip}: " + (f"HTTP {code}" if code != 200 else "no searchAds"))
                break
            if count is None:
                count = res.get("count") if isinstance(res.get("count"), int) else 0
                stated += count
            if not res["ads"]:
                break
            for ad in res["ads"]:
                rec = record(ad, gid) if isinstance(ad, dict) else None
                if rec is None:
                    bad += 1
                    continue
                if rec["id"] in seen:
                    continue
                seen.add(rec["id"])
                if not rec.pop("vacancy"):
                    not_vacancy += 1
                    continue
                if a.limit and emitted >= a.limit:
                    continue
                print(json.dumps(rec, ensure_ascii=False))
                emitted += 1
            skip += size
            if a.limit and emitted >= a.limit:
                break
        if a.limit and emitted >= a.limit:
            break
    short = stated - len(seen) if not a.limit else 0
    note(f"{len(gids)} group(s); the groups state {stated} vacancies; {len(seen)} distinct, {emitted} emitted, "
         f"{bad} unreadable, {not_vacancy} not marked «Post vacant» (left out)"
         + (f"; FAILED: {'; '.join(failed)}" if failed else "")
         + (f". **{short} fewer than the groups state.**" if short > 0 else ".")
         + " No contact, owner or body is requested.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="999.md job vacancies, group by group, through the page's own search.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every vacancy the 23 group pages search, against the count they state")
    j.add_argument("--group", type=int, help="one group page id (/ro/work/list/<id>)")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
