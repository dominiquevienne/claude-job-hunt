#!/usr/bin/env python3
"""JobWebKenya (`jobwebkenya.com`, Kenya): the list pages alone, `/jobs/page/N/`, newest first. **The host asks for
60 s between requests, so a run reads as few pages as it can: 2 by default, about one minute.**

  jobwebkenya.py list [--max-pages N | --full] [--max-age DAYS]

THE RULES (#2210): `robots.txt` refuses everything to `trovitBot` and asks `*` for `Crawl-delay: 60`. Nothing is
refused to us and the delay is honoured (`_pace` reads it). Never requested: `recruit.jobwebkenya.com`, `/submit/`,
the CV and job-seeker sections, `wp-login.php`, and the advert pages themselves.

THE ROUTE: a list page holds 21 cards and an advertising slot: title («Role at Employer»), URL, the place and the date
it was posted. Page 1 writes its next page as «Next page», the others in a WordPress pager, «Next». `--full` walks until a page is wholly older than
`--max-age` (60 days by default), at one page a minute.

THE CLOSING DATE IS NOT READ. It is only on the advert's page, one request of 60 s each, 21 minutes a list page. So
an advert is emitted when it was posted at most `--max-age` days ago, and `closes` is never written: **an advert
closed before that age is not seen as closed.** Each run says so.

«Today: 6216 Jobs» IS NOT TODAY'S JOBS. On 2026-12-11 the pager went to «Page 2 of 266» and the older pages hold
adverts of 2024: it counts the published archive. It is printed beside the rows read, never as the open adverts.

NOT EMITTED, EACH COUNTED: an advert posted more than `--max-age` days ago; «Submit CVs – New Recruitment at …», an
invitation to send a CV that names no post; tenders, scholarships, job-seeker posts. Internships ARE emitted, with
`internship: true`, and counted apart. `employment_type` is not emitted: all 21 cards of 2026-12-11 said «Full-Time»,
interns included, so it reads as the site's default.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import kept_zero
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobwebkenya.com"
BASE = f"https://{HOST}"
LIST = BASE + "/"
SAMPLE_PAGES, MAX_AGE = 2, 60
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "internship", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobwebkenya] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST or not (parts.path == "/" or re.fullmatch(r"/jobs/page/\d+/", parts.path)) or parts.query:
        die(f"{url}: not a list page of {HOST} — this tool asks for nothing else, never sent")
    return a


_PACE = Pace(HOST, own=2.0)   # the host's written 60 s is longer, and the longer wins


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def set_aside(title):
    """The class a title puts outside «a vacancy», or None. A post that WORKS on tenders is a vacancy."""
    t = title.lower()
    work = re.search(r"\b(?:officer|manager|coordinator|assistant|specialist|administrator|executive|head|lead|clerk)\b", t)
    if re.match(r"submit (?:your )?cvs?\b", t):
        return "CV call"
    if re.search(r"\b(?:invitation to (?:bid|tender)|request for (?:proposals?|quotations?|bids?)|rfp|rfq|call for (?:bids|tenders)"
                 r"|expressions? of interest)\b", t) or (re.search(r"\btenders?\b", t) and not work):
        return "tender"
    if re.search(r"\b(?:scholarships?|bursar(?:y|ies))\b", t) and not work:
        return "scholarship"
    if re.search(r"\b(?:i am looking|job ?seeker|(?:looking|searching) for (?:a )?(?:job|work|employment)|seeking (?:a )?(?:job|employment))\b", t):
        return "job seeker"
    return None


INTERN = re.compile(r"(?i)\b(?:intern(?:s|ship|ships)?|attachment|attach[eé]s?|graduate trainees?|apprentice(?:s|ship)?)\b")


def cards(page):
    """One dict per job card; None for a card that does not read, so it can be counted. The advertising slot is no card."""
    out = []
    for block in re.findall(r'(?s)<li class="job(?: [^"]*)?">(.*?)</li>', page):
        if "<strong><a " not in block and "div-gpt-ad" in block:
            continue
        t = re.search(r'(?s)<strong><a href="(https://jobwebkenya\.com/jobs/([^"/]+)/)">(.*?)</a></strong>', block)
        d = re.search(r'<span class="year">\s*(\d{1,2})/([A-Za-z]{3})/(\d{4})', block)
        posted = None
        if d and d.group(2).lower() in MONTHS:
            try:
                posted = datetime.date(int(d.group(3)), MONTHS[d.group(2).lower()], int(d.group(1)))
            except ValueError:
                posted = None
        if not (t and posted):
            out.append(None)
            continue
        where = re.search(r'(?s)<div\s+id="location">\s*<strong>[^<]*</strong>(.*?)</div>', block)
        title = text(t.group(3))
        role, sep, employer = title.rpartition(" at ")
        out.append({"url": t.group(1), "slug": t.group(2), "title": title, "role": role if sep else title,
                    "employer": employer.strip() if sep else None, "location": text(where.group(1)) or None if where else None,
                    "posted": posted})
    return out


def record(c):
    return {"source": "jobwebkenya", "country": "KE", "ledger_id": f"jobwebkenya:{c['slug']}", "id": c["slug"], "url": c["url"],
            "title": c["role"], "employer": c["employer"], "location": c["location"], "internship": bool(INTERN.search(c["title"])),
            "posted": c["posted"].isoformat(), "closes": None}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    emitted = interns = read = old = missed = 0
    aside, seen = {}, set()
    stated, n, pages, stop, url = None, 1, 0, None, LIST
    while stop is None:
        code, page = get(url)
        found = cards(page) if code == 200 else []
        if not found:
            if n == 1:
                die(f"{url}: HTTP {code}, no card — the list did not read; this is not an empty board.", EXIT_PARTIAL)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            missed += 1
            stop = f"page {n} did not read"
            break
        pages += 1
        if n == 1:
            m = re.search(r"Today:\s*<span>\s*([\d,]+)\s*</span>\s*Jobs", page)
            stated = int(m.group(1).replace(",", "")) if m else None
        missed += found.count(None)
        rows = [c for c in found if c and c["url"] not in seen]
        for c in rows:
            seen.add(c["url"])
            read += 1
            kind = set_aside(c["title"])
            if kind:
                aside[kind] = aside.get(kind, 0) + 1
            elif c["posted"] < cut:
                old += 1
            else:
                rec = record(c)
                interns += rec["internship"]
                print(json.dumps({k: rec[k] for k in KEEP}, ensure_ascii=False), flush=True)
                emitted += 1
        # Page 1 writes «Next page &raquo;» alone; the pages after it a WordPress pager, «Next &raquo;» (2026-12-12).
        nxt = re.search(r'<a (?:class="next page-numbers" )?href="(https://jobwebkenya\.com/jobs/page/(\d+)/)">\s*Next\b', page)
        if rows and all(c["posted"] < cut for c in rows):
            stop = f"page {n} is wholly older than {a.max_age} days"
        elif not nxt or int(nxt.group(2)) != n + 1:
            stop = f"page {n} writes no next page"
        elif not a.full and n >= (a.max_pages or SAMPLE_PAGES):
            stop = "SAMPLE"
        else:
            n, url = n + 1, nxt.group(1)
    asides = " · ".join(f"{k} {v}" for k, v in sorted(aside.items())) or "none"
    scope = f"{pages} list page(s)"
    scope += (" — a SAMPLE (`--full` walks until a page is wholly older than the cut, at the 60 s a page the host asks)"
              if stop == "SAMPLE" else f", stopped because {stop}")
    note(f"{scope}; {read} row(s) read: **emitted {emitted}** (of which internships {interns}) · posted more than {a.max_age} "
         f"days ago: {old} · set aside: {asides} · cards that do not read: {missed}.")
    note(f"no closing date read: it is only on each advert's page, which this tool does not open (60 s each). An advert "
         f"closed before it is {a.max_age} days old is emitted as if open; check it on its page before applying.")
    if stated is None:
        note("the list states no «Today: N Jobs» — no witness this run.")
    else:
        note(f"the site states «Today: {stated} Jobs»: the published archive, every age, not the open adverts. {read} of these "
             f"{stated} rows were read.")
    if not emitted and read and not missed:
        note(kept_zero(read))
    if missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="JobWebKenya: the list pages alone, newest first, 60 s a page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list and its written next pages; no advert is opened")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--max-pages", type=int, help=f"sample size in list pages of 21 (default {SAMPLE_PAGES}, about a minute)")
    g.add_argument("--full", action="store_true", help="walk until a list page is wholly older than --max-age (a minute a page)")
    s.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"an advert posted longer ago than this is not emitted (default {MAX_AGE} days)")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
