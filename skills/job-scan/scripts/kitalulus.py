#!/usr/bin/env python3
"""KitaLulus (`www.kitalulus.com`, Indonesia): a national private board (#2170).

  kitalulus.py provinces
  kitalulus.py list [--in aceh --in bali | --all] [--max-age DAYS]

A LIST PAGE GIVES 30 ADVERTS AND NO PAGE 2: the first page, and one page for each of the 35 provinces. `list` reads the first
page; `--in` reads the provinces named; `--all` reads the first page and the 35. **The board is never read whole**: it states
«100+» on its first page, and its sitemap holds about 194 000 addresses, open and closed mixed.

THE DATES ARE ON THE ADVERT, so each advert listed is opened: 30 requests a page, about one minute. An advert the list marks
closed is not opened. One whose page has no `JobPosting` is counted as closed only when the page says «tidak lagi menerima
lamaran baru» (no longer takes applications).

«Misi Seru» tasks (paid per task, through the app) are not jobs: counted, never emitted. Promoted adverts come first and are
marked `promoted`. The terms forbid copying: the record holds the facts and the link, never the advert's text.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re

from _open import Open, add_max_age, today_utc
from _site import EXIT_BROKEN, EXIT_PARTIAL, Site, contacts_in, declare, emit, entries, flat, scrub

S = Site("kitalulus", "www.kitalulus.com", "id")
LIST = f"https://{S.host}/lowongan"
PROVINCES = f"https://{S.host}/sitemap/sitemap-pages/provinsi.xml"
CLOSED = "tidak lagi menerima lamaran baru"
_PUSH = re.compile(r'(?s)self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "closes"), "sweep": ("list",)}


def listed(page):
    """The adverts of a list page, or None when its data does not read. They are in the page's own flight data."""
    try:
        data = "".join(json.loads(x) for x in _PUSH.findall(page))
    except ValueError:
        return None
    m = re.search(r'"list":(?=\[)', data)
    if not m:
        return None
    try:
        rows, _ = json.JSONDecoder().raw_decode(data[m.end():])
    except ValueError:
        return None
    return rows if all(isinstance(r, dict) and r.get("slug") and r.get("positionName") for r in rows) else None


def posting(page):
    for raw in re.findall(r"(?s)<script[^>]*ld\+json[^>]*>(.*?)</script>", page):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


def name(v):
    return (v or {}).get("name") if isinstance(v, dict) else None


def is_task(row):
    return bool(re.match(r"(?i)\s*misi seru\b", name(row.get("company")) or ""))


def record(row, d):
    """One advert, from its row and its `JobPosting`; None without a posting date."""
    posted, until = str(d.get("datePosted") or ""), str(d.get("validThrough") or "")
    if not re.match(r"\d{4}-\d{2}-\d{2}", posted):
        return None
    # validThrough is 17:00 UTC, midnight in Jakarta: the UTC day is the last full day.
    pay = [row.get(k) or None for k in ("salaryLowerBound", "salaryUpperBound")]
    place = [x for x in (name(row.get("city")), name(row.get("province"))) if x]
    return declare({
        "source": "kitalulus", "country": "ID", "ledger_id": f"kitalulus:{row['slug']}", "id": row["slug"],
        "url": f"https://{S.host}/lowongan/detail/{row['slug']}", "title": scrub(row["positionName"]),
        "employer": scrub(name(row.get("company"))), "location": ", ".join(place) or None, "contract": row.get("typeStr") or None,
        "education": row.get("educationLevelStr") or None, "salary_min": pay[0], "salary_max": pay[1],
        "salary_currency": "IDR" if any(pay) else None, "promoted": bool(row.get("isHighlighted")),
        "posted": posted[:10], "closes": until[:10] if re.match(r"\d{4}-\d{2}-\d{2}", until) else None,
    }, never_emitted=contacts_in(flat(d.get("description") or "")))


def provinces(get):
    code, xml = get(PROVINCES)
    got = {u.rsplit("/in-provinsi-", 1)[1]: u for u, _ in entries(xml) if u.startswith(f"{LIST}/in-provinsi-")} if code == 200 else {}
    if not got:
        S.die(f"{PROVINCES}: HTTP {code}, no province page listed.", EXIT_PARTIAL)
    return got


def cmd_provinces(a, get=None):
    for k in provinces(get or S.get):
        print(k)


def cmd_list(a, get=None, today=None):
    get = get or S.get
    if a.all or a.places:
        known = provinces(get)
        wrong = [x for x in a.places if x not in known]
        if wrong:
            S.die(f"not a province of this board: {', '.join(wrong)} — see `kitalulus.py provinces`", EXIT_BROKEN)
        urls = [LIST, *known.values()] if a.all else [known[x] for x in a.places]
    else:
        urls = [LIST]
    rows, again, failed = {}, 0, []
    for u in urls:
        code, page = get(u)
        got = listed(page) if code == 200 else None
        if not got:
            failed.append(f"{u} (HTTP {code})")
            continue
        for r in got:
            again += r["slug"] in rows
            rows.setdefault(r["slug"], r)
    if not rows:
        S.die(f"no advert on {len(urls)} list page(s): {', '.join(failed)} — this is not an empty board.", EXIT_PARTIAL)
    keep, emitted, tasks, missed = Open(today or today_utc(), max_age=a.max_age), 0, 0, []
    for slug, row in rows.items():
        if is_task(row):
            tasks += 1
            continue
        if row.get("isClosed"):
            keep.keep(None, None, closed=True)
            continue
        code, page = get(f"https://{S.host}/lowongan/detail/{slug}")
        d = posting(page) if code == 200 else None
        if d is None and code == 200 and CLOSED in flat(page):
            keep.keep(None, None, closed=True)
            continue
        r = record(row, d) if d else None
        if r is None:
            missed.append(f"{slug} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{len(urls) - len(failed)} of {len(urls)} list page(s) read, {len(rows)} advert(s), {again} seen twice: **{emitted} emitted**; "
           f"{tasks} «Misi Seru» task(s) set aside; {len(missed)} advert(s) did not read. "
           f"The site states «100+» on its first page: this is a part of the board, never the whole.")
    S.note(keep.said())
    if failed or missed:
        S.die(f"did not read: {', '.join((failed + missed)[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="KitaLulus, Indonesia: the adverts of its list pages.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("provinces", help="the names `--in` takes")
    s.set_defaults(fn=cmd_provinces)
    s = sub.add_parser("list", help="30 adverts a list page, each opened for its dates")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--in", dest="places", action="append", default=[], metavar="PROVINCE", help="read this province's page; repeat for more")
    g.add_argument("--all", action="store_true", help="the first page and the 35 provinces: about 1 000 requests, over half an hour")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
