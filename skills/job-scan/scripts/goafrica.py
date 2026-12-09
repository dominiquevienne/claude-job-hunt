#!/usr/bin/env python3
"""GoAfrica (`www.goafricaonline.com`) — the jobs section of the African business
directory, one country at a time: the adverts STILL OPEN, read newest first.

  goafrica.py jobs --country ne|ga|cg|dj|ml [--limit N]

THE LIST AND ITS ORDER

`/<cc>/emploi` is rendered server-side (SvelteKit), 30 adverts a page, with the
site's own pager `?page=N` and the count it states («776 résultats» for Niger,
«24 résultats» for Gabon, 2026-12-08). Each card links
`/<cc>/emploi/job-<id>-<slug>`. **The list is newest first**: measured on
2026-12-08, Niger's page 1 carries ids 19036–20149 posted 23 Apr.–12 May 2026,
page 2 ids 18709–19479 posted in April, page 26 ids 3401–4504 posted in Feb.–
Mar. 2025.

THE COUNT IS NOT A COUNT OF OPEN ADVERTS

«776 résultats» counts every advert ever posted. The list shows no deadline;
each advert's own page carries a JSON-LD `JobPosting` with `validThrough`. On
2026-12-08 the newest Niger advert, `job-20149`, was posted 2026-05-12 and closed
2026-05-18. **An expired advert is never emitted** (pilot's ruling, 2026-12-08,
#1572).

**WHERE THE WALK STOPS, AND WHY IT IS NOT «AT THE FIRST EXPIRED ADVERT».** The
list is ordered by POSTING date, not by deadline: `job-20149` (newer) closed on
18 May while `job-20146` (older) closed on 23 May. Stopping at the first
expired advert could miss an older one still open. So the walk reads each
advert's page newest first and stops after `STOP_AFTER_EXPIRED` (10) expired
adverts IN A ROW — a declared bound, printed in the run line. An advert whose
page declares no `validThrough` is not emitted either (its openness is not
known) and is counted apart.

**A RUN THAT FINDS NOTHING OPEN SAYS «0 open today»** with the newest advert,
its posting date and its deadline, and exits 0: a dormant section is the
board's state, not a failure (#1398), as `kariyerkktc.py` already says it.

THE RECORD

From the advert's `JobPosting`: title, employer, place, posted, closes,
contract type, industry. The description is COUNTED (`description_chars`),
never copied, so no contact can be carried; the employer's directory page is
not carried either.

THE RULES (2026-12-08): `User-agent: *` gets `Allow: /` with
`Content-Signal: search=yes,ai-train=no,use=reference` (no `ai-input=no`);
`ClaudeBot`, `anthropic-ai` and `Claude-Web` are refused by name, which does
not bind `Claude-User` (decision of 2026-09-07). `/api/*`, `/graphql*`,
`/ajax/*` are refused and never asked. No `Crawl-delay`: 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.goafricaonline.com"
COUNTRIES = {"ne": "NE", "ga": "GA", "cg": "CG", "dj": "DJ", "ml": "ML"}   # the instances measured; others are not guessed
PAGE_SIZE = 30                           # what the site's own pager steps by
STOP_AFTER_EXPIRED = 10                  # expired adverts in a row before the walk stops
STATED = re.compile(r"(\d[\d\s ]*)\s+résultats")
CARD = re.compile(r'href="(https://www\.goafricaonline\.com/([a-z]{2})/emploi/job-(\d+)-[^"#?]*)"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1572: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# advert emitted. **SCOPE: the adverts still open (`validThrough` today or later), read newest
# first, the walk stopping after STOP_AFTER_EXPIRED expired adverts in a row.** Zero open is a
# run that held: «0 open today», exit 0 (as `kariyerkktc.py`).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[goafrica] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def list_url(cc, page):
    base = f"https://{HOST}/{cc}/emploi"
    return base if page == 1 else f"{base}?page={page}"


def stated(page):
    m = STATED.search(re.sub(r"<[^>]+>", " ", page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cards(page, cc):
    """[(id, url)] in the list's own order, each advert once, this country only."""
    out, seen = [], set()
    for url, c, jid in CARD.findall(page):
        if c == cc and jid not in seen:
            seen.add(jid)
            out.append((jid, url))
    return out


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def day(s):
    try:
        return datetime.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def record(jid, url, page, cc):
    """The advert's record from its JobPosting, or None when the page carries none."""
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        return None
    addr = one(jp.get("jobLocation")).get("address") or {}
    industry = jp.get("industry")
    return {
        "source": "goafrica", "country": COUNTRIES[cc],
        "ledger_id": f"goafrica:{jid}", "id": jid, "url": url,
        "title": text(jp.get("title")) or None,
        "employer": text(one(jp.get("hiringOrganization")).get("name")) or None,
        "location": addr.get("addressLocality") or None,
        "posted": str(jp.get("datePosted"))[:10] if jp.get("datePosted") else None,
        "closes": str(jp.get("validThrough"))[:10] if jp.get("validThrough") else None,
        "contract": jp.get("employmentType"),
        "industry": industry if isinstance(industry, list) else ([industry] if industry else None),
        "description_chars": len(text(jp.get("description"))),
    }


def walk(cc, get, today, limit=None):
    """Read the list newest first and each advert's page; return (open records, report)."""
    rep = {"stated": None, "pages": 0, "read": 0, "expired": 0, "undated": 0,
           "unreadable": 0, "newest": None, "stopped": None}
    out, run, page = [], 0, 1
    while True:
        url = list_url(cc, page)
        code, body = get(url)
        if code != 200:
            rep["stopped"] = f"list page {page}: HTTP {code}"
            break
        if rep["stated"] is None:
            rep["stated"] = stated(body)
            if rep["stated"] is None:
                die(f"{url}: no «N résultats» — the page changed; a misreading, not an empty board.",
                    EXIT_PARTIAL)
        rep["pages"] += 1
        got = cards(body, cc)
        if not got:
            if page == 1 and rep["stated"]:
                die(f"{url}: «{rep['stated']} résultats» and no advert link — the page changed.",
                    EXIT_PARTIAL)
            break
        for jid, aurl in got:
            acode, apage = get(aurl)
            rep["read"] += 1
            rec = record(jid, aurl, apage, cc) if acode == 200 else None
            if rec is None:
                rep["unreadable"] += 1
                continue
            if rep["newest"] is None:
                rep["newest"] = rec
            closes = day(rec["closes"])
            if closes is None:
                rep["undated"] += 1
                run = 0
                continue
            if closes < today:
                rep["expired"] += 1
                run += 1
                if run >= STOP_AFTER_EXPIRED:
                    rep["stopped"] = f"{STOP_AFTER_EXPIRED} expired adverts in a row"
                    return out, rep
                continue
            run = 0
            out.append(rec)
            if limit and len(out) >= limit:
                rep["stopped"] = f"--limit {limit}"
                return out, rep
        if page * PAGE_SIZE >= (rep["stated"] or 0):
            break
        page += 1
    return out, rep


def cmd_jobs(a):
    cc = a.country
    today = datetime.datetime.now(datetime.timezone.utc).date()
    recs, rep = walk(cc, fetch, today, a.limit)
    for r in recs:
        print(json.dumps(r, ensure_ascii=False))
    n = rep["newest"]
    newest = (f"the first advert of the list (newest first), job-{n['id']}, posted {n['posted']}, "
              f"closing {n['closes']}" if n else "no advert page read")
    head = (f"0 open today — {newest}. A zero is the section's state, not a failure."
            if not recs else f"{len(recs)} open advert(s) emitted; {newest}.")
    note(f"{head} The list states {rep['stated']} résultats (every date); {rep['pages']} list "
         f"page(s), {rep['read']} advert page(s) read: {rep['expired']} expired, {rep['undated']} "
         f"without a deadline (not emitted), {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['stopped']}" if rep["stopped"] else "") + ".")
    if rep["unreadable"] and rep["unreadable"] == rep["read"]:
        die("no advert page carried a JobPosting — the advert page changed; a misreading.",
            EXIT_PARTIAL)
    if rep["stopped"] and rep["stopped"].startswith("list page"):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="GoAfrica's jobs section for one country — the adverts still open, newest first.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the open adverts of one country's section")
    j.add_argument("--country", required=True, choices=sorted(COUNTRIES))
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
