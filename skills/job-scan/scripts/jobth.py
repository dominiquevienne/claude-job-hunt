#!/usr/bin/env python3
"""JobTH (`www.jobth.com`, Thailand): a general board (#2194).

  jobth.py list [--pages N] [--category NNNNNN] [--max-age DAYS]

`/searchjob2.php` gives 10 adverts a page and states its total, for the whole board or for one category; each advert is opened for its
`JobPosting`, which holds both dates. 3 pages by default: the whole board is about 37 000 requests and is not what this is for.
The numbers of the categories are on `/newjobtoday.php`.

**The day on the list is not the posting day**: the site gives most of its adverts the current day again. `posted` is the advert's own
`datePosted`, which may have moved as well; `closes` is what tells an open advert here.
A contact name, telephones and a street stand on each advert: never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _ldjson import label, one, postings
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("jobth", "www.jobth.com", "th")
CARD = re.compile(r'/(\d{10}[A-Z]{5})\.html" target=_blank title="[^"]*" class="w3-large')
TOTAL = re.compile(r"ตรวจสอบระบบทั้งหมดพบ\s*([\d,]+)\s*งาน")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "closes"), "sweep": ("list",)}


def address(n, category=""):
    return f"https://{S.host}/searchjob2.php?typejob={category or ''}&city=&province=&keyword=&page={n}"


def advert(ident):
    return f"https://{S.host}/detailjob.php?gid={ident}"


def stated(page):
    """(the total the list states, its number of pages) or (None, 1)."""
    m = TOTAL.search(flat(page))
    return (m.group(1), max(1, -(-int(m.group(1).replace(",", "")) // 10))) if m else (None, 1)


def cards(page):
    return [(i,) for i in CARD.findall(page)]


def record(ident, rest, page):
    """One advert, or None without its `JobPosting` or its closing day."""
    p = next(iter(postings(page)), None)
    posted, closes, title = day((p or {}).get("datePosted")), day((p or {}).get("validThrough")), scrub(label((p or {}).get("title")))
    if not closes or not title:
        return None
    place, pay = one(one(p.get("jobLocation")).get("address")), one(p.get("baseSalary"))
    text = flat(page)
    how = text[text.find("วิธีการรับสมัครงาน"):text.find("ที่มาจาก JobTH.com")] if "วิธีการรับสมัครงาน" in text else ""
    took = (contacts_in(how + " " + flat(label(p.get("description")) or "")) + (["contact:name"] if re.search(r"ติดต่อ\s+\S", how) else [])
            + (["premises:street"] if label(place.get("streetAddress")) else []))
    return declare({
        "source": "jobth", "country": "TH", "ledger_id": f"jobth:{ident}", "id": ident, "url": advert(ident), "title": title,
        "employer": scrub(label(p.get("hiringOrganization"))), "location": scrub(", ".join(x for x in (label(place.get("addressLocality")), label(place.get("addressRegion"))) if x)),
        "occupation": scrub(label(p.get("occupationalCategory"))), "salary_min": pay.get("minValue") or None, "salary_max": pay.get("maxValue") or None,
        "salary_currency": pay.get("currency") if pay.get("minValue") or pay.get("maxValue") else None,
        "posted": posted.isoformat() if posted else None, "closes": closes.isoformat(),
    }, never_emitted=took)

def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_utc()
    found, again, failed, total, last, n = {}, 0, [], None, 1, 0
    while n < min(a.pages, last):
        n += 1
        code, page = get(address(n, a.category))
        got = cards(page) if code == 200 else []
        if n == 1:
            total, last = stated(page) if code == 200 else (None, 1)
            if total is None or (not got and total != "0"):
                S.die(f"{address(1, a.category)}: HTTP {code}, no advert with a stated total — the page did not read; this is not an empty board.", EXIT_PARTIAL)
        elif not got:
            failed.append(f"page {n} (HTTP {code}); the pages after it were not asked")
            break
        for ident, *rest in got:
            again += ident in found
            found.setdefault(ident, rest)
    keep, emitted, gone = Open(today, max_age=a.max_age), 0, 0
    for ident, rest in found.items():
        code, page = get(advert(ident))
        if code in (404, 410):
            gone += 1
            continue
        r = record(ident, rest, page) if code == 200 else None
        if r is None:
            failed.append(f"{ident} (HTTP {code})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{n} of {last} page(s) read, {len(found)} advert(s) of the {total} the site states: **{emitted} emitted**; {again} seen twice, "
           f"{gone} gone, {len(failed)} did not read." + (f" {last - n} page(s) not read (`--pages`)." if n < last else ""))
    S.note(keep.said())
    if failed:
        S.die(f"did not read: {', '.join(failed[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="JobTH, Thailand: its first adverts, or those of one category, each opened for its dates.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest adverts, each opened")
    s.add_argument("--pages", type=int, default=3, help="list pages to read (default 3; the board had 3 424 on 2026-12-10)")
    s.add_argument("--category", help="the number of one category, as `000008` for accounts and finance")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    if a.pages < 1:
        p.error("--pages: at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
