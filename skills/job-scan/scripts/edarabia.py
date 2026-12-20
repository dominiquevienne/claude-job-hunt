#!/usr/bin/env python3
"""Edarabia's jobs in Kuwait and in Oman (`www.edarabia.com`), each advert opened for its posting day (#2237).

  edarabia.py list [--country kuwait|oman|lebanon|bahrain|qatar] [--pages N] [--max-age DAYS]

`/jobs/<country>/` states its total («446 Jobs in Kuwait») and names 25 adverts in its data, with a link to the next page
(`rel="next"`, `?pg=2`), which the run follows as the page writes it. Each advert is opened for its `JobPosting`.

**The day that counts is `datePosted`.** `validThrough` is not credible: on 2026-12-12 the 10 adverts opened, in both countries,
were posted in June 2019 and all said they were valid until January 2027. It is never emitted as a closing day. An advert posted
more than `--max-age` days ago (60) is counted and not emitted, so on that day a run emits nothing, and says so.

**The board's order is not the order of posting**, so the first page is the board's first page, not its newest adverts. By
default the run reads the first page of each country, 25 adverts each; `--pages 0` reads every page (21 pages and 521 adverts on
2026-12-12, about half an hour at 3 seconds a request).

The text of the advert is never emitted; a contact written in it is declared as withheld. Applying goes through an account; this script never goes there.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import urllib.parse

from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("edarabia", "www.edarabia.com", "en", own=3.0)
COUNTRIES = {"kuwait": ("KW", "Kuwait"), "oman": ("OM", "Oman"), "lebanon": ("LB", "Lebanon"), "bahrain": ("BH", "Bahrain"), "qatar": ("QA", "Qatar")}
LD = re.compile(r'(?s)<script type="application/ld\+json"[^>]*>(.*?)</script>')
NEXT = re.compile(r'<link rel="next" href="([^"]+)"')
# An advert lives at /<slug>/ or /<number>/<slug>/; nothing under an account, a form or the site's own machinery.
ADVERT = re.compile(r"^/(?:\d+/)?[a-z0-9][a-z0-9-]*/$")
NEVER = ("login", "register-listing", "applicants", "inquiries", "wp-", "jobs", "search", "tag")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def listed(page, slug):
    """(stated total, [advert addresses], next page or None) of a list page, or None when it does not read."""
    total = re.search(rf"(\d[\d,]*) Jobs? in {COUNTRIES[slug][1]}\b", page)
    urls = None
    for block in LD.findall(page):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        if isinstance(d, dict) and "ItemList" in (d.get("@type") or []):
            urls = [((x or {}).get("item") or {}).get("url") for x in d.get("itemListElement") or []]
    if not total or urls is None:
        return None
    nxt = NEXT.search(page)
    nxt = nxt.group(1) if nxt else None
    if nxt:
        u = urllib.parse.urlsplit(nxt)
        if u.netloc != S.host or u.path != f"/jobs/{slug}/" or not re.fullmatch(r"pg=\d+", u.query):
            nxt = None
    return int(total.group(1).replace(",", "")), [x for x in urls if advert(x)], nxt


def advert(url):
    u = urllib.parse.urlsplit(url or "")
    return u.scheme == "https" and u.netloc == S.host and not u.query and ADVERT.match(u.path) and u.path.split("/")[1] not in NEVER \
        and not u.path.startswith("/wp-")


def posting(page):
    for block in LD.findall(page):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


def record(url, page):
    """One advert, or None when its `JobPosting`, its title or its posting day does not read."""
    d = posting(page)
    if not d:
        return None
    posted, title = str(d.get("datePosted") or "")[:10], scrub(d.get("title"))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", posted) or not title:
        return None
    ident = str(((d.get("identifier") or {}).get("value")) or "").strip()
    place = ((d.get("jobLocation") or {}).get("address")) or {}
    org = d.get("hiringOrganization") or {}
    return declare({
        "source": "edarabia", "country": place.get("addressCountry") or None, "ledger_id": f"edarabia:{ident or url}", "id": ident or None,
        "url": url, "title": title, "employer": scrub(org.get("name")), "location": flat(place.get("addressLocality") or "") or None,
        "employment_type": d.get("employmentType") or None, "posted": posted,
    }, never_emitted=contacts_in(flat(str(d.get("description") or ""))))


def cmd_list(a, get=None, today=None):
    get = get or S.get
    keep, emitted, failed, part, said = Open(today or today_utc(), max_age=a.max_age), 0, [], False, []
    seen = set()
    for slug in ([a.country] if a.country else list(COUNTRIES)):
        url, n, total, found = f"https://{S.host}/jobs/{slug}/", 0, None, []
        while url and (not a.pages or n < a.pages):
            n += 1
            code, page = get(url)
            got = listed(page, slug) if code == 200 else None
            if got is None:
                if n == 1:
                    S.die(f"{url}: HTTP {code}, no list with a stated total — the page did not read; this is not an empty board.", EXIT_PARTIAL)
                failed.append(f"{slug} page {n} (HTTP {code}); the pages after it were not asked")
                break
            total, urls, url = got[0], got[1], got[2]
            found += [u for u in urls if u not in seen]
            seen.update(urls)
        for u in found:
            code, page = get(u)
            r = record(u, page) if code == 200 else None
            if r is None:
                failed.append(f"{u} (HTTP {code})")
            elif keep.keep(None, r["posted"]):
                emit(r)
                emitted += 1
        whole = len(found) >= total
        part |= not whole and not a.pages
        said.append(f"{COUNTRIES[slug][1]}: {len(found)} of the {total} stated read on {n} page(s)" + ("" if whole else " — the board's first pages, not its newest"))
    S.note("; ".join(said) + f". **{emitted} emitted**; {len(failed)} did not read.")
    S.note(keep.said())
    if failed or part:
        S.die("A PART: " + (", ".join(failed[:8]) or "the stated total was not reached"), EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Edarabia, Kuwait and Oman: each advert opened for the day it was posted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the adverts of the first page of each country, 25 each")
    s.add_argument("--country", choices=sorted(COUNTRIES), help="one country (default: every one)")
    s.add_argument("--pages", type=int, default=1, help="pages of 25 per country (default 1; 0: all, about half an hour)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 0:
        p.error("--pages: 0 for all, or a number")
    a.fn(a)


if __name__ == "__main__":
    main()
