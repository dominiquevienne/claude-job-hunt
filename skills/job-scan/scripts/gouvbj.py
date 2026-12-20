#!/usr/bin/env python3
"""Gouvernement du Bénin (`www.gouv.bj`) — the job items of its «Opportunités» page, read from one GET.

  gouvbj.py jobs [--limit N]

THE PAGE (#2575): `/` links `/opportunites/` («Toutes les opportunités»). That page is server-rendered:
60 `<article>` items on one page, newest first, no pager (2026-12-20). Each item writes its category and
type («Offres d'emploi · CDD», «Offres d'emploi · Avis général», «Marchés publics · …»), a title linking
`/opportunite/<n>/<slug>/`, a summary, and «Clôture : 18 Nov 2026 à 12:00» (Benin time, UTC+1).
**Only «Offres d'emploi» items are kept; «Marchés publics» are never emitted.** An item is open while its
closing time is now or later; closed ones are counted, and the newest closing date is printed, so that a
zero is said as the board's own state (#1398): on 2026-12-20 the newest job item had closed on 18.11.2026.

THE RULES: `/robots.txt` answers 404 (2026-12-20), so there are certainly none. THE TERMS: `/` links none
(`none-found`). No item page is opened; the summary is not carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmllib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.gouv.bj"
BASE = f"https://{HOST}"
LIST = BASE + "/opportunites/"
JOBS = "Offres d'emploi"
BENIN = datetime.timezone(datetime.timedelta(hours=1))

ARTICLE_RE = re.compile(r'<article class="flex row bg-gray news(.*?)</article>', re.S)
LABEL_RE = re.compile(r'<span class="upper success[^"]*">(.*?)</span>', re.S)
TITLE_RE = re.compile(r'<h3[^>]*>\s*<a href="(https://www\.gouv\.bj/opportunite/(\d+)/[^"]*)">(.*?)</a>', re.S)
CLOSE_RE = re.compile(r'Clôture : </span><span[^>]*>\s*([^<]+?)\s*<')
WHEN_RE = re.compile(r"(\d{1,2}) ([A-Za-zéû]+)\.? (\d{4}) à (\d{1,2}):(\d{2})")
MONTHS = {"jan": 1, "feb": 2, "fév": 2, "mar": 3, "apr": 4, "avr": 4, "may": 5, "mai": 5, "jun": 6, "jui": 6,
          "jul": 7, "aug": 8, "aoû": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12, "déc": 12}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `jobs` run must produce to count as working — the keys filled on every emitted row.
# **SCOPE: the job items of `/opportunites/`, one page; a zero open is the board's state, said with the newest closing date.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gouvbj] {msg}", file=sys.stderr)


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
    if url != LIST:
        die(f"{url}: not the opportunities page — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def closing(s):
    """«18 Nov 2026 à 12:00», Benin time → an aware datetime, or None."""
    m = WHEN_RE.fullmatch(text(s))
    if not m:
        return None
    month = MONTHS.get(m.group(2).lower()[:3])
    if not month:
        return None
    try:
        return datetime.datetime(int(m.group(3)), month, int(m.group(1)), int(m.group(4)), int(m.group(5)), tzinfo=BENIN)
    except ValueError:
        return None


def items(page):
    """Each article as (labels, record-or-None); the record is None when its id, title or closing time is unreadable."""
    out = []
    for art in ARTICLE_RE.findall(page or ""):
        labels = [text(x) for x in LABEL_RE.findall(art)]
        t, c = TITLE_RE.search(art), CLOSE_RE.search(art)
        when = closing(c.group(1)) if c else None
        if not t or not text(t.group(3)) or when is None:
            out.append((labels, None))
            continue
        out.append((labels, {"source": "gouvbj", "country": "BJ", "ledger_id": f"gouvbj:{t.group(2)}", "id": t.group(2),
                             "url": t.group(1), "title": text(t.group(3)), "employer": None,
                             "type": labels[1] if len(labels) > 1 else None,
                             "closes": when.astimezone(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
                             "closes_as_shown": text(c.group(1))}))
    return out


def cmd_jobs(a, get=fetch, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    code, page = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    got = items(page)
    if not got:
        die(f"{LIST}: no item read — the page changed shape; a misreading, not an empty board.")
    jobs = [(lab, r) for lab, r in got if lab[:1] == [JOBS]]
    others = len(got) - len(jobs)
    unread = sum(1 for _, r in jobs if r is None)
    readable = [r for _, r in jobs if r is not None]
    open_ = [r for r in readable if datetime.datetime.fromisoformat(r["closes"].replace("Z", "+00:00")) >= now]
    for r in open_[:a.limit] if a.limit else open_:
        print(json.dumps(r, ensure_ascii=False))
    newest = max((r["closes_as_shown"] for r in readable), key=lambda s: closing(s), default=None)
    note(f"{len(got)} item(s) on the page: {len(jobs)} «{JOBS}», {others} other (never emitted). "
         f"**{len(open_)} open**, {len(readable) - len(open_)} closed, {unread} unread"
         + (f"; the newest job item closes {newest}" if newest else "")
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if not open_ and readable:
        note("zero open: every job item on the page has closed — the board's own state, not a failure of ours.")
    if unread:
        note(f"PARTIAL: {unread} job item(s) with no readable id, title or closing time.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Gouvernement du Bénin: the job items of /opportunites/, one GET; public procurement is never emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("jobs", help="every open job item the opportunities page carries")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
