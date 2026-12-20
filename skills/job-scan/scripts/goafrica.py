#!/usr/bin/env python3
"""GoAfrica (`www.goafricaonline.com`) — the jobs section of the African business
directory, one country at a time: the adverts STILL OPEN, read newest first.

  goafrica.py jobs --country ne|ga|cg|dj|ml|bj|bi|tg|cm|gn|bf|sn [--limit N] [--days N] [--max-age N]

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

**WHERE THE WALK STOPS: A WINDOW ON THE CARDS' POSTING DATE (#1957, 2026-12-09).**
The list is ordered by POSTING date, not by deadline, and each card writes its own
«Posté le 10 nov. 2026». The walk reads the advert pages of the cards newest first
and **stops at the first card posted more than `WINDOW_DAYS` (180) days ago**;
`--days N` widens or narrows it. The run line names the window.

Why not «10 expired in a row» (the bound until 2026-12-09): measured by two FULL
walks the same day, it lost open adverts that sit behind runs of expired ones.
Guinea, 15:32–15:53Z: **76 open** in 586, where the old bound stopped at 14; all 76
were posted within 168 days, so the 180-day window keeps every one. Benin,
15:53–16:3xZ: **16 open** in 1 345, where the old bound stopped at 9; the window
keeps 6, and **the 10 it leaves were all posted more than 180 days ago** (up to
595), closing between 2027 and 9999. That gap is declared, not hidden: a user who
wants them passes `--days`. A card whose date does not read is not a stop: its
advert page is read.

**AN ADVERT WITHOUT A DEADLINE** (no `validThrough`) is emitted only when it was posted at most
`--max-age` days ago (60 by default), its `closes` null; the older ones are counted apart (pilot's
ruling, 2026-12-10, #2051: the 180 days bound the WALK, the 60 days bound what is EMITTED). Until
then no advert without a deadline was emitted, and the counts on the cards of before that date
are under that rule.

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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.goafricaonline.com"
COUNTRIES = {"ne": "NE", "ga": "GA", "cg": "CG", "dj": "DJ", "ml": "ML", "bj": "BJ", "bi": "BI", "tg": "TG", "cm": "CM", "gn": "GN", "bf": "BF", "sn": "SN", "ci": "CI"}   # the instances measured; others are not guessed
PAGE_SIZE = 30                           # what the site's own pager steps by
WINDOW_DAYS = 180                        # #1957: the walk stops at the first card posted before today − this
MAX_AGE = 60                             # #2051: an advert without a deadline is emitted up to this age
MONTHS = {"janv.": 1, "févr.": 2, "mars": 3, "avr.": 4, "mai": 5, "juin": 6, "juil.": 7, "août": 8,
          "sept.": 9, "oct.": 10, "nov.": 11, "déc.": 12}   # the abbreviations the cards write (fr)
POSTED = re.compile(r"Posté le (\d{1,2}) (\S+) (\d{4})")
STATED = re.compile(r"(\d[\d\s ]*)\s+résultats")
CARD = re.compile(r'href="(https://www\.goafricaonline\.com/([a-z]{2})/emploi/job-(\d+)-[^"#?]*)"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1572: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# advert emitted. **SCOPE: the adverts still open (`validThrough` today or later), read newest
# first, the walk stopping at the first card posted more than WINDOW_DAYS ago.** Zero open is a
# run that held: «0 open today», exit 0 (as `kariyerkktc.py`).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "goafricaonline", "host": "www.goafricaonline.com", "by": "terms",
           "clause": "the paragraph on extracting data from the site",
           "says": "l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en "
                   "particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web"
                   " scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement "
                   "interdite",
           "means": "using automated systems or software to extract data from the site, in particular its content "
                    "and its CV database, for any purpose, commercial or not, is strictly forbidden",
           "note": "one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, "
                   "Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who "
                   "hold a written licence",
           "boards": {"www.goafricaonline.com/ne": "goafricaonline-ne", "www.goafricaonline.com/ga": "goafricaonline",
                     "www.goafricaonline.com/cg": "goafricaonline-cg", "www.goafricaonline.com/dj": "goafricaonline-dj",
                     "www.goafricaonline.com/ml": "goafricaonline-ml", "www.goafricaonline.com/bj": "goafricaonline-bj",
                     "www.goafricaonline.com/bi": "goafricaonline-bi", "www.goafricaonline.com/tg": "goafricaonline-tg",
                     "www.goafricaonline.com/cm": "goafricaonline-cm", "www.goafricaonline.com/gn": "goafricaonline-gn",
                     "www.goafricaonline.com/bf": "goafricaonline-bf", "www.goafricaonline.com/sn": "goafricaonline-sn",
                     "www.goafricaonline.com/ci": "goafricaonline-ci"},
           "at": "https://www.goafricaonline.com/page/cgu", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[goafrica] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, f"{parts.netloc}/{(parts.path + '/').split('/')[1]}")     # one card a country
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


def card_dates(page, cc):
    """{id: the card's «Posté le» date, or None} — the date written between a card's first link
    and the next card's."""
    starts = []
    for m in CARD.finditer(page):
        if m.group(2) == cc and m.group(3) not in {j for j, _ in starts}:
            starts.append((m.group(3), m.start()))
    out = {}
    for k, (jid, at) in enumerate(starts):
        end = starts[k + 1][1] if k + 1 < len(starts) else len(page)
        d = POSTED.search(page, at, end)
        try:
            out[jid] = datetime.date(int(d.group(3)), MONTHS[d.group(2)], int(d.group(1))) if d else None
        except (KeyError, ValueError):
            out[jid] = None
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


def walk(cc, get, today, limit=None, days=WINDOW_DAYS, max_age=MAX_AGE):
    """Read the list newest first and each advert's page, up to the first card posted before
    today − `days`; return (open records, report)."""
    cut = today - datetime.timedelta(days=days)
    rep = {"stated": None, "pages": 0, "read": 0, "expired": 0, "undated": 0, "undated_open": 0, "undated_cards": 0,
           "unreadable": 0, "newest": None, "newest_card": None, "stopped": None, "cut": cut, "days": days}
    out, page = [], 1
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
        dates = card_dates(body, cc)
        for jid, aurl in got:
            posted = dates.get(jid)
            if rep["newest_card"] is None:
                rep["newest_card"] = (jid, posted)
            if posted is None:
                rep["undated_cards"] += 1
            elif posted < cut:
                rep["stopped"] = (f"the first card posted before {cut.isoformat()} (job-{jid}, "
                                  f"{posted.isoformat()}), a window of {days} days")
                return out, rep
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
                since = day(rec["posted"]) or posted
                if since is None or since < today - datetime.timedelta(days=max_age):
                    rep["undated"] += 1
                    continue
                rep["undated_open"] += 1
            elif closes < today:
                rep["expired"] += 1
                continue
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
    max_age = getattr(a, "max_age", MAX_AGE)
    recs, rep = walk(cc, fetch, today, a.limit, a.days, max_age)
    for r in recs:
        print(json.dumps(r, ensure_ascii=False))
    n = rep["newest"]
    newest = (f"the first advert of the list (newest first), job-{n['id']}, posted {n['posted']}, "
              f"closing {n['closes']}" if n else
              (f"no advert page read: the newest card, job-{rep['newest_card'][0]}, was posted "
               f"{rep['newest_card'][1]}, before the window" if rep["newest_card"] else "no advert page read"))
    # `checked_run.py` takes a zero for the board's state only with the number of adverts read beside it
    read = rep["read"] - rep["unreadable"]
    head = (f"0 open today among the {read} read — {newest}. A zero is the section's state, not a failure."
            if not recs else f"{len(recs)} open advert(s) emitted, {rep['undated_open']} of them without a deadline; {newest}.")
    note(f"{head} The list states {rep['stated']} résultats (every date); {rep['pages']} list "
         f"page(s), {rep['read']} advert page(s) read: {rep['expired']} expired, {rep['undated']} "
         f"without a deadline and posted more than {max_age} days ago (not emitted), {rep['unreadable']} unreadable"
         + (f"; {rep['undated_cards']} card(s) without a readable date (read)" if rep["undated_cards"] else "")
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
    j.add_argument("--days", type=int, default=WINDOW_DAYS,
                   help=f"stop at the first card posted more than N days ago (default {WINDOW_DAYS})")
    j.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"an advert without a deadline is emitted only up to this age in days (default {MAX_AGE})")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
