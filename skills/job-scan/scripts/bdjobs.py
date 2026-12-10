#!/usr/bin/env python3
"""bdjobs.com (Bangladesh), the country's first national board. **Its rules refuse everything to everyone but ten
named crawlers. Without the user's own `boards.bdjobs.override_robots: true`, this adapter requests nothing.**

  bdjobs.py list [--keyword WORD] [--max-pages N | --full] [--max-age DAYS] [--limit N]

THE RULES (#1816): `bdjobs.com`, `www.` and `jobs.` write `User-agent: *` / `Disallow: /` (read 2026-12-08 and
2026-12-10). The owner decided on 2026-12-10 that the user may cross it, in their own name, after a disclaimer.

THE DATA is on another host, `api.bdjobs.com`, which has no robots.txt (404). **That is not read as a permission:**
it is the same publisher's data, and the publisher wrote «no» on its site. So `gate` asks the site's own rules
too, and the user's key is needed for the API too.

**NEVER RUN BY THIS PROJECT.** No page and no API address was requested to write this file. The shape comes from a
public program, `speedyapply/JobSpy` (`jobspy/bdjobs`), read on 2026-12-10: `GET
/Jobs/api/JobSearch/GetJobSearch`, 50 jobs a page, `data`, `premiumData`, `common.totalpages`, and the fields
named below. The first run is the first check: an answer without that shape stops the run. It guesses nothing.

NO CLOSING DATE is named by that source. So `closes` is null, and a job is emitted only when published at most
`--max-age` days ago (60). The run prints the names of the keys it does not know: a deadline may be among them.

The order of the list is not established, so no stop rule rests on it: the default is a declared SAMPLE of 4 pages,
`--full` reads every page.

ONE REFUSAL ENDS THE RUN: any answer but 200, and any anti-bot challenge. No retry, no browser. The detail route
(which carries an e-mail to apply to) is never asked. E-mails and telephones are withheld from the emitted fields.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, phone, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

BOARD = "bdjobs"
SITE, HOST = "bdjobs.com", "api.bdjobs.com"
SEARCH = f"https://{HOST}/Jobs/api/JobSearch/GetJobSearch"
PAGES, PER_PAGE = 4, 50
KNOWN = ("Jobid", "publishDate", "WorkPlace", "location", "jobTitle", "companyName", "JobType", "Salary", "logoUrl", "Vacancies", "experience")
NEEDED = ("Jobid", "jobTitle", "publishDate")
IN_BD = re.compile(r"(?i)\b(?:Bangladesh|Bagerhat|Bandarban|Barguna|Barishal|Barisal|Bhola|Bogura|Bogra|Brahmanbaria|Chandpur|Chapainawabganj|Chattogram|Chittagong|Chuadanga|Cox's Bazar|Cumilla|Comilla|Dhaka|Dinajpur|Faridpur|Feni|Gaibandha|Gazipur|Gopalganj|Habiganj|Jamalpur|Jashore|Jessore|Jhalakathi|Jhenaidah|Joypurhat|Khagrachhari|Khulna|Kishoreganj|Kurigram|Kushtia|Lakshmipur|Lalmonirhat|Madaripur|Magura|Manikganj|Meherpur|Moulvibazar|Munshiganj|Mymensingh|Naogaon|Narail|Narayanganj|Narsingdi|Natore|Netrokona|Nilphamari|Noakhali|Pabna|Panchagarh|Patuakhali|Pirojpur|Rajbari|Rajshahi|Rangamati|Rangpur|Satkhira|Shariatpur|Sherpur|Sirajganj|Sunamganj|Sylhet|Tangail|Thakurgaon)\b")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
CHALLENGE = re.compile(r"(?i)just a moment\.\.\.|cf-chl-|challenge-platform|captcha-delivery|g-recaptcha|px-captcha|_incapsula_")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "workplace", "contract_label", "salary_text",
        "openings", "experience", "posted", "closes", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


def gate(url):
    """The exact address, then the SITE's rules, both before any request: the API's missing file does not undo the site's «no»."""
    parts = urllib.parse.urlsplit(url)
    for host, path in ((parts.netloc, full_path(parts)), (SITE, "/")):
        a = robots_allowed(host, path, board=BOARD)
        if a["allowed"] is None:
            die(f"{host}{path}: {a['reason']}", EXIT_UNKNOWN)
        if not a["allowed"]:
            die(f"board skipped, nothing requested — {host} writes `Disallow: /` to everyone but ten named crawlers. The key is yours "
                f"to set, in your own name: {a.get('override_available') or a['reason']}. See shared/setup.md 5h.", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)   # no delay is written; 5 s is ours, on a site that has said no


def fetch(url):
    """The body of a 200, or the end of the run: on a site read against its rules, the first refusal is the last request."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            code, body = r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        code, body = e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")
    return code, body


def answered(url, code, body):
    """404 and 410 are an advert that left. Anything else but 200, or a challenge, stops the run: no retry, no other way in."""
    if code in (404, 410):
        return False
    if code != 200:
        die(f"{url}: HTTP {code} — the site answered the question itself. The run stops here and is not retried.", EXIT_REFUSED)
    if CHALLENGE.search(body[:20000]):
        die(f"{url}: an anti-bot challenge. The run stops here; it is never worked around.", EXIT_REFUSED)
    return True


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))).strip() or None


def scrub(s):
    return PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]",
                        MAIL_RE.sub("[e-mail withheld]", s)) if s else s


def day(s):
    try:
        return datetime.date.fromisoformat(str(s or "")[:10])
    except ValueError:
        return None


def emit(r):
    r["withheld_fields"] = taken(r)
    if withheld_a_contact(r["withheld_fields"]):
        r["contacts_withheld"] = True
    print(json.dumps({k: r[k] for k in KEEP if k in r}, ensure_ascii=False))


def read_page(body, url):
    """(jobs, number of pages), or the end of the run: an unknown shape is never read as an empty board."""
    try:
        d = json.loads(body)
        jobs, total = d["data"], d["common"]["totalpages"]
        first = d.get("premiumData") or []
        total = int(total)
        if not isinstance(jobs, list) or not isinstance(first, list) or not all(isinstance(j, dict) for j in first + jobs):
            raise TypeError("`data` is not a list of jobs")
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        die(f"{url}: not the JSON this file was told to expect ({type(e).__name__}: {e}). It was never run by its authors; tell the "
            f"project (#1816).", EXIT_PARTIAL)
    return first + jobs, total


def record(j):
    ident, place, posted = str(j["Jobid"]), text(j.get("location")), day(j.get("publishDate"))
    count = j.get("Vacancies")
    return {"source": BOARD, "country": "BD" if place and IN_BD.search(place) else None, "ledger_id": f"{BOARD}:{ident}", "id": ident,
            "url": f"https://{SITE}/h/details/{ident}", "title": scrub(text(j.get("jobTitle"))), "employer": scrub(text(j.get("companyName"))),
            "location": scrub(place), "workplace": text(j.get("WorkPlace")), "contract_label": text(j.get("JobType")),
            "salary_text": text(j.get("Salary")), "openings": count if isinstance(count, int) else None,
            "experience": text(j.get("experience")), "posted": posted.isoformat() if posted else None, "closes": None}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    seen, unknown, unread, total, page = set(), set(), 0, None, 1
    n = dict.fromkeys(("emitted", "abroad", "old", "undated", "held"), 0)
    while True:
        q = {"rpp": PER_PAGE, "isPro": 0, "ToggleJobs": "true", "isFresher": "false", "keyword": a.keyword or "", "pg": page}
        url = f"{SEARCH}?{urllib.parse.urlencode(q)}"
        code, body = get(url)
        if not answered(url, code, body):
            die(f"{url}: HTTP {code} — the address this file was given is not the site's any more. Nothing is guessed; tell the project (#1816).")
        jobs, total = read_page(body, url)
        if not jobs and page == 1 and not a.keyword:
            die(f"{url}: the list is empty with no keyword — a misreading, not an empty board.", EXIT_PARTIAL)
        new = 0
        for j in jobs:
            unknown |= set(j) - set(KNOWN)
            if any(not j.get(k) for k in NEEDED):
                unread += 1
                continue
            if str(j["Jobid"]) in seen:
                continue
            seen.add(str(j["Jobid"]))
            new += 1
            r = record(j)
            if not r["posted"]:
                n["undated"] += 1
            elif r["posted"] < cut:
                n["old"] += 1
            elif a.limit and n["emitted"] >= a.limit:
                n["held"] += 1
            else:
                n["emitted"] += 1
                n["abroad"] += not r["country"]
                emit(r)
        if page >= total:
            ended = "the last page"
            break
        if not new:
            ended = f"page {page}, which adds no new job — why is not established"
            break
        if not a.full and page >= a.max_pages:
            ended = "a SAMPLE (`--full` reads every page)"
            break
        page += 1
    note(f"{page} page(s) of {total} stated, ended at {ended}; {len(seen)} distinct job(s). **{n['emitted']} emitted**, none with a "
         f"closing date (no field is known to carry it), {n['abroad']} whose place names no district of Bangladesh (`country` null); "
         f"{n['old']} published more than {a.max_age} days ago, {n['undated']} with no date that reads, {unread} without an id, a title "
         f"or a date, {n['held']} over --limit.")
    if unknown:
        note(f"keys of the answer this file does not know, names only: {', '.join(sorted(unknown))}. If one is the deadline, tell the project (#1816).")
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="bdjobs.com (Bangladesh). The site refuses robots in writing: nothing is requested without "
                                            "the user's own boards.bdjobs.override_robots.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the search list, 50 jobs a page; a sample by default")
    s_.add_argument("--keyword", help="one search; without it, every job")
    s_.add_argument("--max-pages", type=int, default=PAGES, help=f"sample size in pages (default {PAGES})")
    s_.add_argument("--full", action="store_true", help="every page the list states")
    s_.add_argument("--max-age", type=int, default=60, help="a job is emitted only when published at most this many days ago")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
