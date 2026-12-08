#!/usr/bin/env python3
"""Jobber (`jobber.md`) — Moldova's job board, read through the API its own pages call.

  jobber_md.py list [--limit N] [--lang en|ro|ru]
  jobber_md.py ad --id <n> [--lang en|ro|ru]

THE SERVER RENDERS PAGE ONE ONLY; THE LIST IS THE API THE PAGE CALLS

`/en/jobs/` carries one dehydrated react-query result — 36 jobs, `total:
1342`, `totalPages: 38` (2026-12-07 11:52 UTC) — and **`?page=N` and
`/en/jobs/N/` both serve that same page one**: the rest is fetched by the
client from `https://api.jobber.md` (the `API_URL` of the site's own
bundle), `GET /jobs/filters?page=N&limit=L&details=…`. The adapter asks that
route with `limit=200`: 7 requests for 1 342 jobs.

**THE RULES.** `jobber.md` names `Claude-User` in a group of its own with
`Allow: /` — the `*` group's `Disallow: /api/*` is not addressed to us, and
`allowed()` answers open, certain. `api.jobber.md/robots.txt` is a 404 (no
rules, certain). The adapter sends the declared identity on every request.

**THE WITNESS IS THE API'S `total`** (1342), printed beside the distinct ids.
The title of the root says «3996 current vacancies»: that figure is NOT the
list's count and is not used — `total` is 1342, the job sitemap
(`/job/sitemap.xml`) lists 1412 ids the same day, and neither is 3996.
*What 3996 counts is not measured.*

THE RECORD: id, title (in the `x-lan` language asked, `en` by default),
employer (`organizationName`), place, city, category key, creation date,
salary (min/max and currency — **`salaryMin: 1` on 86 of 200 is a placeholder,
emitted as no salary**), and the canonical URL's redirecting form
`/en/job/x/<id>/` (the API carries no slug; the site redirects it, measured).

**CONTACTS ARE STRUCTURED HERE AND NEVER EMITTED.** `contactEmail` (138 of
the first 200) and `contactPhoneNumber` (126 of 200) are fields of the list
itself — 256 of the 1 342 records of the full run carried one or the other:
the adapter drops them, names them in `withheld_fields` when the source
filled them, and sets `contacts_withheld` (#1238/#1321) — the declaration
follows the document, record by record.

Measured for #1504 (opened under #1380), 2026-12-07 11:50–12:00 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact, is_date
from _zero import empty_first_page
import _gated  # #1607: redirects follow only where the rules allow the target

API = "https://api.jobber.md"
LIST = API + "/jobs/filters?page={page}&limit={limit}&details=false"
DETAIL = API + "/jobs/{id}"
PUBLIC = "https://jobber.md/{lang}job/x/{id}/"
PAGE_SIZE = 200
LANGS = ("en", "ro", "ru")
CONTACT_FIELDS = (("contactEmail", "email"), ("contactPhoneNumber", "telephone"))

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on 1 342 of
# the 1 342 jobs of the run of 2026-12-07 11:59 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobber_md] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace("api.jobber.md", own=1.0)   # no rules file on the API host: the cadence is ours


def get_json(url, lang):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/json", "x-lan": lang})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            raw = r.read()
            code = r.getcode()
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")
    try:
        return code, json.loads(raw.decode("utf-8"))
    except ValueError:
        die(f"{url}: HTTP {code} and not JSON — {raw[:120]!r}", EXIT_PARTIAL)


def text(markup):
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", markup or "")
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def th(n):
    return f"{n:,}".replace(",", " ")


def salary(v):
    """`1` is the board's placeholder (86 of 200 on 2026-12-07), not one leu."""
    return v if isinstance(v, (int, float)) and v > 1 else None


def public_url(ident, lang):
    return PUBLIC.format(lang="" if lang == "ro" else lang + "/", id=ident)


def record(j, lang):
    ident = j.get("id")
    took = [name for field, name in CONTACT_FIELDS if (j.get(field) or "").strip()]
    anonymous = bool(j.get("companyAnonymous"))
    r = {
        "source": "jobber_md", "country": "MD", "ledger_id": f"jobber_md:{ident}", "id": str(ident),
        "url": public_url(ident, lang),
        "title": (j.get("title") or "").strip() or None,
        "employer": None if anonymous else ((j.get("organizationName") or "").strip() or None),
        "employer_anonymous": anonymous,
        "place": j.get("location"),
        "city": j.get("cityName"),
        "category": j.get("categoryNameKey"),
        "posted": j.get("createdAt"),
        "salary_min": salary(j.get("salaryMin")),
        "salary_max": salary(j.get("salaryMax")),
        "currency": j.get("exchangeRange"),
        "hot": bool(j.get("isHot")),
        # the source's own contact fields — never emitted, named when the source filled them
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    rows, seen, raw, total, pages, page = [], set(), 0, None, None, 1
    while True:
        url = LIST.format(page=page, limit=PAGE_SIZE)
        code, d = get_json(url, a.lang)
        if code != 200 or not isinstance(d, dict):
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        jobs = d.get("jobs") or []
        if page == 1:
            total, pages = d.get("total"), d.get("totalPages")
            if not jobs:
                die(empty_first_page("jobber_md", "", "job", where=url), EXIT_PARTIAL)
            if not isinstance(total, int) or not isinstance(pages, int):
                die(f"{url}: no `total`/`totalPages` — the API changed shape.", EXIT_PARTIAL)
        if not jobs:
            note(f"page {page}: no job — the walk stops here.")
            break
        raw += len(jobs)
        for j in jobs:
            if j.get("id") is None or j["id"] in seen:
                continue
            seen.add(j["id"])
            rows.append(record(j, a.lang))
        if page >= pages:
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} job(s) over {page} API page(s) of {PAGE_SIZE}; **{len(rows)} distinct id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    n = len(rows)
    if n == total:
        note(f"{th(n)} emitted, the board states {th(total)} — equal.")
    else:
        note(f"{th(n)} emitted, the board states {th(total)} — {th(abs(total - n))} "
             + ("short" if total > n else "more than it states")
             + "; the list is ordered by date and moves while it is walked.")


def cmd_ad(a):
    ident = str(a.id).strip()
    if not ident.isdigit():
        die(f"--id {a.id}: not a number")
    url = DETAIL.format(id=ident)
    code, d = get_json(url, a.lang)
    if code == 404:
        die(f"{url}: HTTP 404", EXIT_GONE)
    if code != 200 or not isinstance(d, dict):
        die(f"{url}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    j = d.get("job") if isinstance(d.get("job"), dict) else d
    if not j.get("id"):
        die(f"{url}: HTTP 200 and no job id — the API changed shape.", EXIT_PARTIAL)
    rec = record(j, a.lang)
    took = list(rec["withheld_fields"])
    parts = []
    for key, label in (("responsibilities", "Responsibilities"), ("obligations", "Requirements"), ("benefits", "Benefits"), ("description", None)):
        t = text(j.get(key))
        if t:
            t, more = scrub(t)
            took += more
            parts.append(f"{label}\n{t}" if label else t)
    rec.update({
        "work_mode": j.get("workModeName"),
        "expired": bool(j.get("isExpired")),
        "description": "\n\n".join(parts)[:20000] if parts else None,
        "withheld_fields": sorted(set(took)),
    })
    rec.pop("contacts_withheld", None)
    if withheld_a_contact(rec["withheld_fields"]):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Jobber.md — the API its own pages call (api.jobber.md /jobs/filters); the API's `total` is the witness; contacts never emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every active job — /jobs/filters, 200 a page, to totalPages")
    s.add_argument("--limit", type=int)
    s.add_argument("--lang", choices=LANGS, default="en")
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one job, from /jobs/<id>; its contact fields never emitted")
    d.add_argument("--id", required=True)
    d.add_argument("--lang", choices=LANGS, default="en")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
