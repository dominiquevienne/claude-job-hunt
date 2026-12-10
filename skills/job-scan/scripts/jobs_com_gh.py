#!/usr/bin/env python3
"""Jobs.com.gh (`jobs.com.gh`, Ghana, formerly GhanaCareers): every open advert of the site's own public job route.

  jobs_com_gh.py list [--max-age 60] [--limit N]

THE RULES (#2013): `robots.txt` names ClaudeBot and refuses it. Claude-User is not named and falls under `*`, which
allows this route. Every URL is guarded, query included, with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: every page links `/wp-json/`, whose index names `/ghanacareers/v1/jobs` (GET) and declares no argument for it.
The answer itself writes `page`, `per_page`, `total_found` and `total_pages`: page 1 is read, then `?page=2` to the
`total_pages` it states. No key, no token. A 401, a 403 or an answer that asks for a value instead of giving jobs stops
the run. An advert withdrawn during the walk shifts the rows and can hide one: when the distinct adverts differ from the
total, or the total moves, the route is read once more; if it still differs, the run exits 6. The web lists' own pager (an
`admin-ajax` POST with a nonce, and the refused `?job_page=`) is never called.

THE DATE: `deadline` decides. **The route drops most adverts ON their closing day** (2026-12-10: of 21 adverts closing that
day on the site's lists, it served 1), so a user sees few of them here. A deadline already past is counted, never
emitted; with none, `--max-age` (60 days, strict) applies to `posted_date`.

THE EMPLOYER: about half the adverts are posted by the site's own accounts («Ghana Recruiter», «Ghana Employer»,
«Confidential» ...). `employer` is then null and `posted_by` carries the account: the real one is often in the title.

NEVER EMITTED: `short_description` and `full_description` (they hold names and e-mails). `application_url` is the advert's page on
this host and becomes `url`; a row that writes anything else there is not read. An e-mail or a Ghanaian number typed into
a title, a company or a place is removed and declared in `withheld_fields`.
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
from _withheld import phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobs.com.gh"
ROUTE = f"https://{HOST}/wp-json/ghanacareers/v1/jobs"
ADVERT = re.compile(r"https://jobs\.com\.gh/job/[^/?#]+/")
HOUSE = ("ghana recruiter", "ghana employer", "ghana careers", "jobs.com gh recruiter", "confidential")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = phone(r"(?:(?:\+|00)?233[\s.-]?(?:\(0\)\s?)?\d{2}|\(?0\d{2}\)?)[\s.-]?\d{3}[\s.-]?\d{4}")      # Ghana: 0XX XXX XXXX
MAX_AGE = 60
MAX_PAGES = 300                       # a stated total must not send us walking for ever
ACCRA = datetime.timezone.utc

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "posted_by", "place", "category", "job_type",
        "posted", "closes", "withheld_fields", "contacts_withheld")      # the last one only when a contact was removed

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs_com_gh] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, decode_body(e.read(), e.headers)[0]
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def page_of(get, url):
    """The answer of one page, or None when it is not read. A refusal, or a demand for a value, stops the run."""
    code, body = get(url)
    try:
        d = json.loads(body)
    except ValueError:
        d = None
    if code in (401, 403):
        die(f"{url}: HTTP {code} — the route refuses us; stopped.", EXIT_REFUSED)
    if isinstance(d, dict) and "jobs" not in d and d.get("code"):
        die(f"{url}: HTTP {code}, «{d['code']}» — the route answers with a demand or an error, not with jobs; stopped.", EXIT_REFUSED)
    if code != 200 or not isinstance(d, dict) or not isinstance(d.get("jobs"), list):
        note(f"{url}: HTTP {code}, no job list — not read, named here")
        return None
    return d


def clean(value, where, withheld):
    """Plain text without a contact, or None; what is removed is named in `withheld`."""
    s = re.sub(r"<[^>]+>", " ", htmlmod.unescape(value)) if isinstance(value, str) else ""
    for pattern, what in ((EMAIL, "e-mail"), (PHONE, "telephone")):
        s, n = pattern.subn(" ", s)
        if n:
            withheld.append(f"{where}:{what}")
    return re.sub(r"\s+", " ", s).strip() or None


def record(row):
    """The record of one row, or None when it does not read: no id, no title, no advert page here, or an unreadable date."""
    if not isinstance(row, dict):
        return None
    withheld = []
    title, shown, place = (clean(row.get(k), w, withheld) for k, w in (("job_title", "title"), ("company", "company"), ("location", "place")))
    url, i = row.get("application_url"), row.get("job_id")
    if not (i and title and isinstance(url, str) and ADVERT.fullmatch(url)):
        return None
    try:
        closes, posted = (datetime.date.fromisoformat(row[k]) if row.get(k) else None for k in ("deadline", "posted_date"))
    except (TypeError, ValueError):
        return None
    rec = {"source": "jobs-com-gh", "country": "GH", "ledger_id": f"jobs-com-gh:{i}", "id": str(i), "url": url, "title": title,
           "employer": None if shown and shown.lower() in HOUSE else shown, "posted_by": shown, "place": place,
           "category": clean(row.get("category"), "category", withheld), "job_type": clean(row.get("job_type"), "job_type", withheld),
           "posted": posted, "closes": closes, "withheld_fields": withheld or None}
    if withheld_a_contact(withheld):
        rec["contacts_withheld"] = True
    return rec


def walk(get):
    """One walk of the route: what it states, the pages read and missing, whether its total moved, {id: record}, rows unread."""
    first = page_of(get, ROUTE)
    if not first:
        die(f"{ROUTE}: no job list — a misreading, not an empty board.", EXIT_PARTIAL)
    total, pages = first.get("total_found"), first.get("total_pages")
    if not isinstance(total, int) or not isinstance(pages, int):
        die(f"{ROUTE}: the answer no longer states `total_found` and `total_pages`; what it holds cannot be checked.", EXIT_PARTIAL)
    answers, missing = [first], 0
    for n in range(2, min(pages, MAX_PAGES) + 1):
        d = page_of(get, f"{ROUTE}?page={n}")
        missing += d is None
        answers += [d] if d else []
    if pages > MAX_PAGES:
        missing += pages - MAX_PAGES
        note(f"{pages} pages stated, the walk stops at {MAX_PAGES}")
    rows, unread = {}, 0
    for row in (r for d in answers for r in d["jobs"]):
        rec = record(row)
        if rec is None:
            unread += 1
            note(f"row {row.get('job_id') if isinstance(row, dict) else row!r}: does not read — not emitted, named here")
            continue
        rows.setdefault(rec["id"], rec)
    return total, pages, len(answers), missing, any(d.get("total_found") != total for d in answers), rows, unread


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(ACCRA).date()
    cutoff = today - datetime.timedelta(days=a.max_age)
    for attempt in (1, 2):
        total, pages, read, missing, moved, rows, unread = walk(get)
        whole = len(rows) + unread == total and not missing and not moved
        if whole or missing or attempt == 2:
            break
        note(f"walk 1: {total} stated on page 1, {len(rows)} distinct read" + (", and the total changed on the way" if moved else "")
             + " — the list moved under the walk; read once more")
    emitted = closed = old = undated = house = left = last = 0
    for rec in rows.values():
        if rec["closes"] and rec["closes"] < today:
            closed += 1
            continue
        if not rec["closes"] and rec["posted"] and rec["posted"] < cutoff:
            old += 1
            continue
        if a.limit and emitted >= a.limit:
            left += 1
            continue
        undated += not rec["closes"]
        last += rec["closes"] == today
        house += rec["employer"] is None and rec["posted_by"] is not None
        out = {k: rec[k].isoformat() if isinstance(rec[k], datetime.date) else rec[k] for k in KEEP if k in rec}
        print(json.dumps(out, ensure_ascii=False))
        emitted += 1
    note(f"the route states {total} advert(s) on {pages} page(s): {read} page(s) read, {len(rows)} distinct advert(s)"
         + ("" if whole else " — **NOT the whole route**") +
         f". **{emitted} emitted** · {closed} past their deadline · {old} with no deadline and older than {a.max_age} day(s) · "
         f"{unread} row(s) that do not read" + (f" · {left} left by --limit" if left else "") +
         f". Of the emitted, {house} are posted by the site's own accounts (employer null), {undated} have no deadline. "
         f"{last} close today: the route drops most adverts on their closing day.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or not whole:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs.com.gh: every open advert of the site's own public job route.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the route's pages, 2 s apart (16 requests on 2026-12-10)")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"days an advert with no deadline is kept (default {MAX_AGE})")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
