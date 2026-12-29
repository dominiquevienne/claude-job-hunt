#!/usr/bin/env python3
"""EPAM Careers (`careers.epam.com`, worldwide): one employer's own careers site -- the jobs of ONE country, read by
walking the listing's own pager and filtering on each job's countries. Issue #2984.

  epam.py list --country Switzerland [--pages N] [--query "python"] [--limit N]

THE ROUTE (pilot, Q13 «a», 2026-12-29): `/en/jobs` is a Next.js page whose `__NEXT_DATA__` carries `jobs.total`
(3 807 on 2026-12-29), ten jobs, and a facet that counts the jobs of each country (Switzerland 32). The page links
its next page, `/en/jobs/page/<N+1>`: that link is READ from each page and followed, never composed. Past the
last page holding jobs (381) the pager still links a next one, to pages with an empty list, up to page 999 at least
(live, 2026-12-29): the walk ends at the first page with no job. Each job names its countries (`country[]`, often several); the ones naming the country asked
for are kept, counted once by id. **The country's facet is the witness**: every run sets what it found against
it.

WHAT IS NEVER ASKED: the site's filters. `robots.txt` refuses every filter parameter (`?country=`, `?city=`,
`?search=`, `?query=`, `?skill=` ...) and `/api`; `/en/jobs/<country>` is the same filter as a path, and no page
links it (pilot: «les filtres refusés par robots disent l'intention du site»). Only `/en/jobs` and
`/en/jobs/page/<N>` are requested, and `--country` filters here, on the data.

AN UNKNOWN COUNTRY is reported after the first page -- it is not in the country facet -- and nothing more is read.
It is never read as the worldwide list.

THE RECORD: the job's id (`uid`), its own page as the page links it (`/en/vacancy/<slug>-<uid>_en`), the title,
EPAM Systems as employer, the country asked for, the city or cities the job names, the work mode (Remote, Office,
Hybrid) and seniority as tags with the primary skill, `posted` (`created_at`). A job marked `is_expired` is counted
and not emitted. **`contact_email` -- the recruiters' named addresses, on almost every job -- is never emitted**;
`withheld_fields` says so.

`--pages` caps the walk (all pages by default, ~13 min at 2 s); a capped run SAYS it is partial, and its count is
not set against the facet as if it were whole. The total moves while the walk runs (3 807 / 3 808 the same
morning): a job met twice is counted once, and the run states the total read on its first and last page.

Terms: none found (2026-12-29): the site links a privacy policy, a cookie policy and an applicant privacy notice,
no terms; a web search found terms for other EPAM properties only; the privacy policy says nothing on automated
access. `robots.txt` names neither of our tokens.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
import json
import re

import _adverts
from _withheld import withheld_a_contact

HOST = "careers.epam.com"
SOURCE = "epam"
FIRST = f"https://{HOST}/en/jobs"
NEXT_DATA = re.compile(r'(?s)<script id="__NEXT_DATA__" type="application/json">(.*?)</script>')
# The only addresses ever built: a page links `/en/jobs/page/<N>`, nothing after the number; a link carrying a
# query string does not match and is not followed.
PAGE_LINK = re.compile(r'href="(/en/jobs/page/(\d{1,4}))"')
VACANCY_LINK = re.compile(r'href="(/en/vacancy/[^"?#]{1,240})"')

# The 64 country names the listing's facet used on 2026-12-29, to their ISO codes. Jobs may spell the same country
# otherwise («USA», «Turkiye»), so a job is matched to the country by the facet's `id`, never by its name.
CODES = {
    "Argentina": "AR", "Armenia": "AM", "Australia": "AU", "Austria": "AT", "Azerbaijan": "AZ", "Belarus": "BY",
    "Belgium": "BE", "Brazil": "BR", "Bulgaria": "BG", "Canada": "CA", "Chile": "CL", "China": "CN", "Colombia": "CO",
    "Croatia": "HR", "Cyprus": "CY", "Czech Republic": "CZ", "Denmark": "DK", "Ecuador": "EC", "Estonia": "EE",
    "Finland": "FI", "France": "FR", "Georgia": "GE", "Germany": "DE", "Greece": "GR", "Guernsey": "GG",
    "Hong Kong S.A.R": "HK", "Hungary": "HU", "India": "IN", "Indonesia": "ID", "Ireland": "IE", "Israel": "IL",
    "Italy": "IT", "Japan": "JP", "Kazakhstan": "KZ", "Kyrgyzstan": "KG", "Latvia": "LV", "Luxembourg": "LU",
    "Malaysia": "MY", "Malta": "MT", "Mexico": "MX", "Montenegro": "ME", "Morocco": "MA", "Netherlands": "NL",
    "Poland": "PL", "Portugal": "PT", "Qatar": "QA", "Republic of Lithuania": "LT", "Romania": "RO",
    "Saudi Arabia": "SA", "Serbia": "RS", "Singapore": "SG", "Slovakia": "SK", "Slovenia": "SI", "Spain": "ES",
    "Sweden": "SE", "Switzerland": "CH", "Thailand": "TH", "The United Kingdom": "GB", "Türkiye": "TR",
    "Ukraine": "UA", "United Arab Emirates": "AE", "United States of America": "US", "Uzbekistan": "UZ", "Vietnam": "VN",
}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en")


def data(page):
    """`(total, jobs, facet)` of one listing page, or `None` when its `__NEXT_DATA__` does not read."""
    m = NEXT_DATA.search(page or "")
    if not m:
        return None
    try:
        jobs = json.loads(m.group(1))["props"]["pageProps"]["jobs"]
        total, rows = int(jobs["total"]), jobs["jobs"]
        facet = {f["key"]: (int(f["doc_count"]), str(f["id"])) for f in jobs["facets"]["country"]}
    except (ValueError, KeyError, TypeError):
        return None
    return (total, rows, facet) if isinstance(rows, list) else None


def next_page(page, current):
    """The address of page `current + 1` when this page links it, else `None`."""
    for path, n in PAGE_LINK.findall(page or ""):
        if int(n) == current + 1:
            return f"https://{HOST}{path}"
    return None


def vacancy_links(page):
    """`{uid: absolute address}` of the job pages this listing page links."""
    out = {}
    for path in VACANCY_LINK.findall(page or ""):
        m = re.search(r"-(blt[0-9a-z]{6,40})_[a-z]{2}$", path)
        if m:
            out.setdefault(m.group(1), f"https://{HOST}{html.unescape(path)}")
    return out


def ids(v):
    return [str(x["id"]) for x in v if isinstance(x, dict) and x.get("id") is not None] if isinstance(v, list) else []


def record(job, country, cid, links):
    """One job of `country`, or `None` when it lacks an id, a title, a date or its own link on the page."""
    uid, title = job.get("uid"), _adverts.text(str(job.get("name") or ""))
    when = str(job.get("created_at") or "")[:10]
    url = links.get(uid)
    if not uid or not title or not re.match(r"^\d{4}-\d{2}-\d{2}$", when) or not url:
        return None
    cities = [c["name"] for c in (job.get("city") or []) if isinstance(c, dict) and isinstance(c.get("name"), str)
              and (not isinstance(c.get("country"), dict) or str(c["country"].get("id")) == cid)]
    tags = [t for t in (job.get("vacancy_type"), job.get("seniority"), job.get("primary_skill"))
            if isinstance(t, str) and t]
    row = {"source": SOURCE, "country": CODES[country], "id": uid, "ledger_id": f"{SOURCE}:{uid}",
           "url": url, "title": title, "employer": "EPAM Systems", "place": ", ".join(cities) or None,
           "posted": when, "tags": tags,
           "withheld_fields": ["contact_email"] if job.get("contact_email") else []}
    if withheld_a_contact(row["withheld_fields"]):
        row["contacts_withheld"] = True
    return row


def cmd_list(a, get=None):
    get = get or READER.get
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    url, current = FIRST, 1
    code, page = get(url)
    first = data(page) if code == 200 else None
    if first is None:
        READER.die(f"{url}: HTTP {code}, no `__NEXT_DATA__` job list -- a misreading, not an empty board.")
    facet = first[2]
    want = a.country.strip()
    country = next((k for k in facet if k.casefold() == want.casefold() or CODES.get(k) == want.upper()), None)
    if country is None:
        READER.die(f"--country {a.country!r}: not among the {len(facet)} countries the listing counts "
                   f"({', '.join(sorted(facet))}) -- reported, and the worldwide list is NOT read for it.")
    if country not in CODES:
        READER.die(f"--country {a.country!r}: the listing counts {country!r}, a name this script has no ISO code for "
                   f"-- add it to CODES (shared/boards/epam.md); nothing more is read.")
    stated, cid = facet[country]
    n = dict.fromkeys(("pages", "jobs", "broken", "repeated", "expired", "asked", "emitted"), 0)
    seen, totals, stop, got = set(), [first[0]], None, first
    while True:
        n["pages"] += 1
        links = vacancy_links(page)
        for job in got[1]:
            n["jobs"] += 1
            if not isinstance(job, dict) or cid not in ids(job.get("country")):
                continue
            r = record(job, country, cid, links)
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if job.get("is_expired"):
                n["expired"] += 1
                continue
            if not _adverts.wanted(" ".join(filter(None, (r["title"], r["place"], " ".join(r["tags"])))), a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        nxt = next_page(page, current)
        if not nxt or not got[1]:       # past the last page the pager still links a next one, to pages with no job
            break                       # (live, 2026-12-29: pages 382 to 999 empty) -- an empty page ends the list
        if a.pages and current >= a.pages:
            stop = f"--pages {a.pages} reached (the page links page {current + 1})"
            break
        current += 1
        code, page = get(nxt)
        got = data(page) if code == 200 else None
        if got is None:
            n["broken"] += 1
            stop = f"page {current}: HTTP {code}, " + ("no job list that reads" if code == 200 else "not read")
            break
        totals.append(got[0])
    found = len(seen)
    if stop:
        verdict = f"PARTIAL — stopped: {stop}; {found} found so far, NOT set against the facet's {stated}"
    else:
        verdict = (f"{found} found against the facet's {stated} — "
                   + ("equal" if found == stated else (f"{stated - found} short" if found < stated
                                                       else f"{found - stated} more")))
    READER.note(f"{country}: {n['pages']} page(s) read, {n['jobs']} job(s) seen (total {totals[0]} on the first page, "
                f"{totals[-1]} on the last); {verdict}. {n['repeated']} met twice, {n['expired']} expired"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f", {n['broken']} that do not read; **{n['emitted']} job(s) emitted**. "
                f"`contact_email` (the recruiters' addresses) is never emitted; no filter of the site is ever asked.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="EPAM Careers (careers.epam.com): the jobs of one country, by the "
                                            "listing's own pager, against the listing's own count for that country.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs of one country")
    s.add_argument("--country", required=True,
                   help="a country as the listing names it (Switzerland, USA, Turkiye ...) or its ISO code (CH)")
    s.add_argument("--pages", type=int, help="read at most N pages of the listing (all by default)")
    s.add_argument("--query", action="append", default=[],
                   help="emit only jobs whose title, place or tags carry these words; may be repeated")
    s.add_argument("--limit", type=int, help="stop after N jobs emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
