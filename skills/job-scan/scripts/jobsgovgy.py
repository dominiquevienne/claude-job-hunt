#!/usr/bin/env python3
"""National Job Bank (`jobs.gov.gy`, Guyana's Ministry of Labour): the list and the adverts as the site's own public page reads them — a plain GET that answers JSON, with the count the site states beside it. Issue #314.

  jobsgovgy.py list [--search WORDS] [--category NAME] [--limit N] [--max-age DAYS]
  jobsgovgy.py ad --url https://jobs.gov.gy/job?job=<JOB-YYYY-NNNNN>

**THE SITE WAS REPLACED (read 2026-12-10).** The PHP job board this file was written for —
`/job_search.php`, `/job_search_by_industry.php`, `/<id>/<slug>.html`, 187 jobs on 2026-09-21 — is
gone: its search answers 404. In its place stands a Frappe application with other adverts'
identifiers (`JOB-2026-02622`) and 92 active listings. **The ledger key is now that identifier**;
a number kept from the old site names nothing on this one.

THE ROUTE. `/job-bank` is drawn in the browser; what it shows comes from

  GET /api/method/job_bank_website.portal.search_jobs?start=<n>&page_length=<k>
  GET /api/method/job_bank_website.portal.get_public_job?job_posting=<id>

the address its own public script calls, by GET, for a visitor who is not signed in: no key, no
token, no cookie, no header of the site's — the script sends its CSRF token on the calls that
write, and on none of these two. **`page_length` is capped at 50 by the server in silence** (100
asked, 50 given, `page_length: 50` echoed), so the walk advances by what came back. `total` is the
site's own count and is printed beside what was read.

THE RULES (2026-12-10). `robots.txt` names and refuses `ClaudeBot`, among others; `*` is
`Allow: /`, with `Content-Signal: search=yes, ai-train=no, use=reference`. The request goes out as
`Claude-User`, which the file does not name; the guard is taken on the exact path by
`_robots.allowed`. No Crawl-delay: 2 s between requests are ours.

WHAT IS EMITTED. Every listing read carries `closes_on`: one past it, in Guyana's time, is set
aside; one without it is emitted only within `--max-age` days of its publication (60). Both are
counted. Salaries of 0 and 1 are what the site stores when the employer gave none: they are
emitted as null.

WITHHELD: e-mail addresses and telephone numbers in any text of a record; the employer's logo,
banner and postal address never emitted; the application (an account) never touched;
`contacts_withheld`, with its witness `withheld_fields`, only when a marker says a contact was
withheld (#1321). The country is GY on every row.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

BOARD, HOST, COUNTRY = "jobsgovgy", "jobs.gov.gy", "GY"
BASE = f"https://{HOST}"
API = BASE + "/api/method/job_bank_website.portal."
EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
PAGE = 50            # the server's own cap
MAX_AGE = 60
TZ_GY = datetime.timezone(datetime.timedelta(hours=-4))
ID_RE = re.compile(r"^JOB-\d{4}-\d+$")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\+?\d[\d\s().\-]{7,}\d", not_after="$€", seven=True)
_PACE = Pace(HOST, own=2.0)


# #1398 T5 lot 3: what a `list` run must produce to count as working — the three keys were
# filled on every one of the 12 records this command emitted in the suite on 2026-12-06.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def _declared(r):
    # #1321 : the declaration was a CONSTANT `True` on every record; it is now READ
    # off the markers `scrub` wrote in this record, through the one point.
    r["withheld_fields"] = taken(r) or None
    if withheld_a_contact(r["withheld_fields"] or ()):
        r["contacts_withheld"] = True
    return r


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobsgovgy] {msg}", file=sys.stderr)


def th(n):
    return f"{n:,}".replace(",", " ")


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    """(status, body) — this host only, the guard first, 2 s apart."""
    parts = urllib.parse.urlsplit(url)
    if parts.netloc.lower() != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def message(url):
    """The `message` of one answer of the site's public method; anything else stops the run and says what came."""
    st, body = request(url)
    status_of(st, url)
    try:
        m = json.loads(body).get("message")
    except (ValueError, AttributeError):
        m = None
    if not isinstance(m, dict):
        die(f"{url}: 200 without the JSON this reader knows ({len(body)} characters) — the method changed; not an empty board.", EXIT_PARTIAL)
    return m


def text(markup):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", markup or "", flags=re.S)
    t = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</h[1-6]>|</tr>", "\n", t)
    t = re.sub(r"</?(?:b|strong|em|i|u|a|span|font)\b[^>]*>", "", t)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    if not s:
        return None
    s = MAIL_RE.sub("[e-mail withheld]", s)
    return PHONE_RE.sub("[telephone withheld]", s).strip() or None


def status_of(st, url):
    if st == 404:
        die(f"{url}: HTTP 404", EXIT_GONE)
    if st in (403, 429):
        die(f"{url}: HTTP {st} — the operator answering directly; stopped, no retry, no other agent, no browser (robots-policy.md).", EXIT_REFUSED)
    if st != 200:
        die(f"{url}: HTTP {st}", EXIT_PARTIAL)


def instant(s):
    """«2027-01-31 14:26:00[.ffffff]», Guyana's time → a datetime, or None."""
    try:
        return datetime.datetime.strptime((s or "")[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=TZ_GY)
    except ValueError:
        return None


def now():
    return datetime.datetime.now(TZ_GY)


def amount(v):
    """The stored salary, or None: 0 and 1 are the placeholders of a posting that states none."""
    try:
        return float(v) if float(v) > 1 else None
    except (TypeError, ValueError):
        return None


def row(j):
    """The fields the list and the advert share."""
    closes, posted = instant(j.get("closes_on")), instant(j.get("advertised_on"))
    pay = amount(j.get("salary_amount")) or amount(j.get("salary"))
    place = [p for p in (text(j.get("location")), text(j.get("area")), text(j.get("state"))) if p]
    return {"source": BOARD, "country": COUNTRY, "ledger_id": f"{BOARD}:{j['name']}", "id": j["name"],
            "url": f"{BASE}/job?job={urllib.parse.quote(j['name'])}",
            "title": scrub(text(j.get("title"))), "company": scrub(text(j.get("employer_name") or j.get("employer"))),
            "place": scrub(", ".join(dict.fromkeys(place))), "kind": text(j.get("job_type")), "working_hours": scrub(text(j.get("working_hours"))),
            "salary": pay, "salary_currency": (j.get("currency") or None) if pay else None,   # the period is not stated on the list nor on the advert
            "industry": text(j.get("industry_category")), "category": "; ".join(c for c in (text(str(x)) for x in j.get("categories") or []) if c) or None,
            "posted": posted.date().isoformat() if posted else None, "closes": closes.isoformat() if closes else None}


def cmd_list(a):
    picked = {k: v for k, v in (("search", a.search), ("category", a.category)) if v}
    seen, out, closed, old, unnamed, total = set(), [], 0, 0, 0, None
    start, cutoff = 0, now()
    while True:
        url = API + "search_jobs?" + urllib.parse.urlencode({**picked, "start": start, "page_length": PAGE})
        m = message(url)
        jobs = m.get("jobs")
        if not isinstance(jobs, list) or not isinstance(m.get("total"), int):
            die(f"{url}: the answer carries no `jobs` list or no `total` — the method changed; not an empty board.", EXIT_PARTIAL)
        total = m["total"] if total is None else total
        new = 0
        for j in jobs:
            if not j.get("name"):
                unnamed += 1
                continue
            if j["name"] in seen:
                continue
            seen.add(j["name"])
            new += 1
            closes, posted = instant(j.get("closes_on")), instant(j.get("advertised_on"))
            if closes and closes < cutoff:
                closed += 1
            elif not closes and a.max_age and posted and posted < cutoff - datetime.timedelta(days=a.max_age):
                old += 1
            else:
                out.append(_declared({**row(j), "teaser": scrub(text(j.get("short_description")))}))
        start += len(jobs)   # what came back, never what was asked for
        if not new or start >= total or (a.limit and len(out) >= a.limit):
            break
    emitted = out[:a.limit] if a.limit else out
    for r in emitted:
        print(json.dumps(r, ensure_ascii=False))
    read = len(seen)
    gap = "equal" if read == total else f"{th(abs(total - read))} " + ("short" if total > read else "more read than stated")
    if a.limit and (a.limit < len(out) or read < total):
        gap = "walk bounded by request (--limit), not a shortfall"
    note(f"{th(read)} read — the site states {th(total)}{' for this filter' if picked else ''}: {gap}; "
         f"{th(closed)} set aside past their closing date, {th(old)} with no closing date and posted over {a.max_age} days ago"
         + (f", {th(unnamed)} without an identifier" if unnamed else "") + f"; {th(len(emitted))} emitted.")


def cmd_ad(a):
    parts = urllib.parse.urlsplit((a.url or "").strip())
    jid = (urllib.parse.parse_qs(parts.query).get("job") or [""])[0]
    if parts.netloc.lower() != HOST or parts.path != "/job" or not ID_RE.match(jid):
        die(f"{a.url!r}: not a National Job Bank advert address (https://{HOST}/job?job=JOB-<year>-<number>; the /<id>/<slug>.html addresses were the old site's)")
    url = API + "get_public_job?" + urllib.parse.urlencode({"job_posting": jid})
    j = message(url)
    if j.get("name") != jid:
        die(f"{url}: the answer is not the advert asked for ({j.get('name')!r}).", EXIT_PARTIAL)
    closes = instant(j.get("closes_on"))
    print(json.dumps(_declared({
        **row(j), "status": text(j.get("status")), "closed": bool(closes and closes < now()),
        "skills": scrub(text(j.get("skills"))), "experience_min": text(str(j.get("min_experience") or "")), "experience_max": text(str(j.get("max_experience") or "")),
        "description": (scrub(text(j.get("description"))) or "")[:20000] or None,
    }), ensure_ascii=False))


def main(argv=None):
    p = argparse.ArgumentParser(description="National Job Bank (Guyana) — the list and the adverts as the site's public page reads them, beside the count the site states; closed adverts set aside and counted; no contact. Issue #314.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the active listings, 50 a request, compared to the site's own total")
    s.add_argument("--search", metavar="WORDS", help="the site's own search box")
    s.add_argument("--category", metavar="NAME", help="one of the site's categories, as it writes it — «Drivers»")
    s.add_argument("--limit", type=int, help="stop after N rows")
    s.add_argument("--max-age", type=int, default=MAX_AGE, metavar="DAYS", help=f"a listing with no closing date is emitted only this many days after its publication (default {MAX_AGE}; 0 keeps all)")
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one advert by its address; description scrubbed")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
