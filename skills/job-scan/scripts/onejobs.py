#!/usr/bin/env python3
"""1KuwaitJobs (`1kuwaitjobs.com`) and 1QatarJobs (`1qatarjobs.com`): twin boards, one build, one script (#2234, #2235).

  onejobs.py list --site kuwait|qatar [--pages N | --full] [--no-open] [--max-age DAYS]

THE RULES, read 2026-12-10: `robots.txt` refuses `/cgi-bin/` only. The terms are at the foot of every page
(«Disclaimer and TOS»): they decline responsibility for the adverts and hold no clause on automation or copying.

THE ROUTE: `/`, `/2`, `/3`… the site's own pager, 23 adverts a page under date headings, newest first. The
default reads 3 pages and opens each advert for its place and its first posting date (about 2 minutes and a
half); `--no-open` keeps to the list; `--full` walks until a page is wholly older than `--max-age`.

**THE DATE ON THE LIST IS NOT THE POSTING DATE**: an advert listed under «10 December 2026» says «Posted: 22
days ago» on its own page. `listed` is the heading and `posted` is the page's own count of days. The heading
is used for the age limit: employers can confirm, edit and disable an advert, and the board sorts by it.

NEVER EMITTED: **a person looking for work**, recognised on the title and the first words, counted and NEVER
OPENED (the second board's card names one); a notice selling a visa transfer, which is not a job, counted.
The telephone is drawn as an image and repeated in an attribute of the page: neither is read. The contact name,
the mail form and the application form are never touched. Employers have no field: `employer` is always null.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

from _closing import a_date
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

SITES = {"kuwait": ("1kuwaitjobs", "1kuwaitjobs.com", "KW", "KWD"), "qatar": ("1qatarjobs", "1qatarjobs.com", "QA", "QAR")}
PAGES = 3
SEEKER = re.compile(r"(?i)^\W*(?:i'?m|i am|im)\s+(?!looking for (?:an? |some )?(?:\w+ ){0,3}(?:employees?|staff|candidates?|workers?|driver|cook|maid|nanny))"
                    r"|\b(?:looking|searching|seeking) (?:for )?(?:an? |any |my |new )?(?:suitable |part[- ]time |full[- ]time |good )?(?:job|work|employment|position)\b(?! ?(?:seekers|description))"
                    r"|\bi (?:need|want) (?:an? |any )?(?:part[- ]time |full[- ]time )?(?:job|work|duty)\b|\bjob (?:wanted|needed) (?:for me|urgent)")
VISA = re.compile(r"(?i)\bvisa transfer (?:available|wanted|service)|looking to transfer your \w+ visa")
EVENT = re.compile(r"""(?sx)<div\sclass=['"]postingdate['"]>(?P<date>.*?)</div>
    |<div\sclass="job">\s*<h2><a\shref="(?P<url>[^"]+)"\sid="job(?P<id>\d+)">(?P<title>.*?)</a></h2>\s*<p>(?P<text>.*?)</p>
     (?:\s*<div><b>Salary:</b>(?P<pay>.*?)</div>)?""")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "listed"), "sweep": ("list",)}


def rows_of(page):
    """[dict] of the adverts of one list page, each with the date heading it stands under."""
    out, listed = [], None
    for m in EVENT.finditer(page):
        if m["date"] is not None:
            listed = a_date(flat(m["date"]))
        else:
            out.append({"id": m["id"], "url": m["url"], "title": flat(m["title"]), "text": flat(m["text"]),
                        "pay": flat(m["pay"]) if m["pay"] else None, "listed": listed})
    return out


def class_of(row):
    # two exclusions, because a seeker's post is written in the first person and an employer's often is too
    if VISA.search(row["title"]) or VISA.search(row["text"]):
        return "visa trade"
    if SEEKER.search(row["title"]) or SEEKER.search(row["text"]):
        return "job seeker"
    return "advert"


def read_ad(page, today):
    """{place, posted, text} of an advert's own page, or None."""
    d = re.search(r'(?s)<div class="jobdetails">(.*?)</div>', page)
    body = re.search(r'(?s)<div class="job_description">(.*?)<br class="clear"', page)
    if not d or not body:
        return None
    facts = flat(d.group(1))
    ago = re.search(r"Posted:\s*(\d+)\s+(day|week|month|year)s? ago", facts)
    posted = today - datetime.timedelta(days=int(ago.group(1)) * {"day": 1, "week": 7, "month": 30, "year": 365}[ago.group(2)]) if ago else None
    if re.search(r"Posted:\s*(?:today|\d+ (?:hour|minute)s?)", facts, re.I):
        posted = today
    if re.search(r"Posted:\s*yesterday", facts, re.I):
        posted = today - datetime.timedelta(days=1)
    place = re.search(r"Place:\s*(.+)$", facts)
    return {"place": scrub(place.group(1)) if place else None, "posted": posted, "text": flat(body.group(1)),
            "approximate": bool(ago) and ago.group(2) != "day", "contacts": drawn(page)}


def drawn(page):
    """The contacts an advert's page carries outside its text. Their PRESENCE is noted; no value is read."""
    return ((["telephone"] if 'class="imgtel"' in page or 'href="tel:' in page else [])
            + (["contact_details"] if re.search(r"<strong>Name:\s*</strong>\s*\w", page) else []))


def record(site, row, ad):
    name, _host, iso, currency = SITES[site]
    ad = ad or {}
    pay = re.search(r"(\d[\d,.]*)", row["pay"] or "")
    amount = float(pay.group(1).replace(",", "").rstrip(".")) if pay else None
    text = ad.get("text") or row["text"]
    return declare({
        "source": name, "country": iso, "ledger_id": f"{name}:{row['id']}", "id": row["id"], "url": row["url"],
        "title": scrub(row["title"]), "employer": None, "location": ad.get("place"),
        # «QAR 1» is a required field filled with a token, not a salary
        "salary": amount if amount and amount > 1 else None, "salary_currency": currency if amount and amount > 1 else None,
        "listed": row["listed"].isoformat() if row["listed"] else None,
        "posted": ad["posted"].isoformat() if ad.get("posted") else None, "posted_approximate": ad.get("approximate", None),
        "closes": None, "opened": bool(ad), "description_chars": len(text) if ad else None,
    }, contacts_in(text) + ad.get("contacts", []))


def cmd_list(a, get=None, today=None):
    name, host, _iso, _cur = SITES[a.site]
    site = Site(name, host, "en")
    get, today = get or site.get, today or today_utc()
    cut = today - datetime.timedelta(days=a.max_age) if a.max_age else None
    keep, seen, aside, unread = Open(today, max_age=a.max_age), {}, {}, []
    n, last, stop, opened, emitted = 1, None, None, 0, 0
    while stop is None:
        url = f"https://{host}/" if n == 1 else f"https://{host}/{n}"
        code, page = get(url)
        rows = rows_of(page) if code == 200 else []
        if not rows:
            if n == 1:
                site.die(f"{url}: HTTP {code}, no advert — the list did not read; this is not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            site.note(f"{url}: HTTP {code}, no advert — not read, named here")
            break
        written = [int(x) for x in re.findall(rf'href=["\']https://{re.escape(host)}/(\d+)["\']', page)]
        last = max(written + [n, last or 1])
        for r in rows:
            if r["id"] in seen:
                continue
            seen[r["id"]] = r
            kind = class_of(r)
            if kind != "advert":
                aside[kind] = aside.get(kind, 0) + 1
                continue
            if r["listed"] and cut and r["listed"] < cut:
                keep.keep(None, r["listed"])      # counted as too old; its page is not opened
                continue
            ad = None
            if not a.no_open:
                code, markup = get(r["url"])
                opened += 1
                ad = read_ad(markup, today) if code == 200 else None
                if ad is None:
                    unread.append(r["url"])
                    site.note(f"{r['url']}: HTTP {code} — its page did not read; the list's facts are not emitted either")
                    continue
            if keep.keep(None, r["listed"]):
                emit(record(a.site, r, ad))
                emitted += 1
        if cut and all(r["listed"] and r["listed"] < cut for r in rows):
            stop = f"page {n} is wholly older than {a.max_age} days"
        elif n + 1 not in written:
            stop = "the last page"
        elif not a.full and n >= (a.pages or PAGES):
            stop = "a SAMPLE, the newest first (`--full` goes on to the age limit)"
        n += 1
    read = n - 1 if stop else n
    site.note(f"{read} page(s) of {last} read ({stop or 'a page did not read'}), {len(seen)} advert(s), {opened} opened: **{emitted} emitted**; set aside: "
              f"job seekers {aside.get('job seeker', 0)} (never opened), visa trade {aside.get('visa trade', 0)}; {len(unread)} not read. "
              "The site states no total.")
    site.note(keep.said())
    if unread:
        raise SystemExit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="1KuwaitJobs and 1QatarJobs: the site's own pager, then each advert for its place and posting date.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest adverts, people looking for work set aside")
    s.add_argument("--site", required=True, choices=sorted(SITES))
    g = s.add_mutually_exclusive_group()
    g.add_argument("--pages", type=int, help=f"how many list pages to read (default {PAGES})")
    g.add_argument("--full", action="store_true", help="read until a page is wholly older than --max-age")
    s.add_argument("--no-open", action="store_true", help="do not open the adverts: no place, no first posting date")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
