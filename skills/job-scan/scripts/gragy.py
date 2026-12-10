#!/usr/bin/env python3
"""Guyana Revenue Authority (`gra.gov.gy`, Guyana): one public employer's own vacancies (#2136).

  gragy.py list [--max-age DAYS]

`/careers/` links each opening; each opening carries a `JobPosting` with its posting date. **The closing date is only in the
advert's text** («no later than December 14, 2026»), so every advert is opened: one request each, 4 on 2026-12-10.

The page states no total: the run says how many it links and how many it read. A page without one link stops the run, because
nothing on it would tell an empty list from a changed one. The adverts give an e-mail and a street address to apply to: neither
is emitted, and the record says so.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re

from _closing import closing
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("gra-gy", "gra.gov.gy", "en")
LIST = f"https://{S.host}/careers/"
LINK = re.compile(r'href="(https://gra\.gov\.gy/careers/([\w-]+)/)"')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "closes"), "sweep": ("list",)}


def posting(page):
    """The page's `JobPosting`, or None."""
    for raw in re.findall(r"(?s)<script[^>]*ld\+json[^>]*>(.*?)</script>", page):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        for x in d if isinstance(d, list) else [d]:
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def record(url, slug, page):
    """One advert, or None when it does not read. An advert whose text writes no closing date has `closes` null."""
    d = posting(page)
    if not d or not d.get("title") or not re.match(r"\d{4}-\d{2}-\d{2}", str(d.get("datePosted") or "")):
        return None
    text = flat(d.get("description") or "")
    day, _ = closing(text)
    return declare({
        "source": "gra-gy", "country": "GY", "ledger_id": f"gra-gy:{slug}", "id": slug, "url": url, "title": scrub(d["title"]),
        "employer": "Guyana Revenue Authority", "location": "Guyana", "posted": d["datePosted"][:10],
        "closes": day.isoformat() if day else None,
    }, never_emitted=contacts_in(text))


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, page = get(LIST)
    links = {slug: url for url, slug in LINK.findall(page) if slug not in ("feed", "page")} if code == 200 else {}
    if not links:
        S.die(f"{LIST}: HTTP {code}, no opening linked — the page did not read as a list; this is not an empty board.", EXIT_PARTIAL)
    keep, emitted, missed = Open(today or today_utc(), max_age=a.max_age), 0, []
    for slug, url in links.items():
        code, page = get(url)
        r = record(url, slug, page) if code == 200 else None
        if r is None:
            missed.append(f"{slug} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{len(links)} opening(s) linked, {len(links) - len(missed)} read: **{emitted} emitted**; the page states no total.")
    S.note(keep.said())
    if missed:
        S.die(f"{len(missed)} advert(s) did not read: {', '.join(missed)}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Guyana Revenue Authority: its open vacancies.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy the authority's page links, one request each")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
