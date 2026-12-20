#!/usr/bin/env python3
"""EmploiTogo.info (`www.emploitogo.info`, Togo) — the posts of the RSS feed its home page links, read from one GET.

  emploitogo.py jobs [--limit N]

THE FEED (#2590): `/` links `/feed/`, a WordPress RSS feed. On 2026-12-20 it held 10 items, the newest of
19 Dec 2026 17:35, 7 of them that day: title, link, `pubDate`, categories (`emploi-lome`, `emploi togo`,
the employer). Many titles write their deadline: «YASEMAKE recrute-26/12/2026».
- An item whose title writes a deadline already past is set aside and counted.
- A title naming a scholarship («bourse») or a call for tenders («appel d'offres») is set aside and counted,
  never emitted as a job.
- The description is not carried.

THE SITEMAPS ARE NEVER READ: `sitemap_index.xml` lists `post-`, `job-` and `resume-` sitemaps, last
modified in July 2026; the `resume-` ones hold CVs.

THE RULES (2026-12-20): `*` refuses `/wp-admin/` only. THE TERMS: `/` links none (`none-found`).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import email.utils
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

HOST = "www.emploitogo.info"
BASE = f"https://{HOST}"
FEED = BASE + "/feed/"

ITEM_RE = re.compile(r"<item>(.*?)</item>", re.S)
DEADLINE_RE = re.compile(r"-\s*(\d{1,2})/(\d{1,2})/(\d{4})\b")
NOT_A_JOB_RE = re.compile(r"(?i)\bbourses?\b|\bappels?\s+d['’]\s*offres?\b")
POST_RE = re.compile(r"https://www\.emploitogo\.info/[^/?#\s]+/?")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `jobs` run must produce to count as working — the keys filled on every emitted row.
# **SCOPE: the 10 newest posts of `/feed/`, not the board's whole store.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[emploitogo] {msg}", file=sys.stderr)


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
    if url != FEED:
        die(f"{url}: not the home page's feed — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    s = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", s or "", flags=re.S)
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def field(item, tag):
    m = re.search(rf"<{tag}>(.*?)</{tag}>", item, re.S)
    return text(m.group(1)) if m else ""


def deadline(title):
    """The last «-dd/mm/yyyy» the title writes, as a date, or None (absent or not a real day)."""
    found = DEADLINE_RE.findall(title or "")
    if not found:
        return None
    d, m, y = (int(x) for x in found[-1])
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def record(item):
    """(record, kind) — kind is 'job', 'not-a-job' or 'unread'."""
    title, link, when = field(item, "title"), field(item, "link"), field(item, "pubDate")
    try:
        posted = email.utils.parsedate_to_datetime(when) if when else None
    except (TypeError, ValueError):
        posted = None
    if not title or not POST_RE.fullmatch(link or "") or posted is None or posted.tzinfo is None:
        return None, "unread"
    slug = urllib.parse.urlsplit(link).path.strip("/")
    due = deadline(title)
    r = {"source": "emploitogo", "country": "TG", "ledger_id": f"emploitogo:{slug}", "id": slug, "url": link, "title": title,
         "employer": None, "posted": posted.astimezone(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
         "deadline": due.isoformat() if due else None,
         "categories": [text(c) for c in re.findall(r"<category>(.*?)</category>", item, re.S)]}
    return r, ("not-a-job" if NOT_A_JOB_RE.search(title) else "job")


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()   # Togo keeps UTC all year
    code, body = get(FEED)
    if code != 200:
        die(f"{FEED}: HTTP {code}")
    items = ITEM_RE.findall(body or "")
    if not items:
        die(f"{FEED}: no item read — the feed changed shape; a misreading, not an empty board.")
    got = [record(i) for i in items]
    unread = sum(1 for _, k in got if k == "unread")
    other = sum(1 for _, k in got if k == "not-a-job")
    jobs = [r for r, k in got if k == "job"]
    past = [r for r in jobs if r["deadline"] and r["deadline"] < today.isoformat()]
    keep = [r for r in jobs if r not in past]
    for r in keep[:a.limit] if a.limit else keep:
        print(json.dumps(r, ensure_ascii=False))
    newest = max((r["posted"] for r, k in got if r), default=None)
    note(f"{len(items)} item(s) in the feed: **{len(keep)} emitted**, {len(past)} past their written deadline, "
         f"{other} not a job (scholarship or tender), {unread} unread"
         + (f"; the newest posted {newest}" if newest else "") + (f"; {a.limit} printed under --limit" if a.limit else "")
         + ". The feed holds the newest posts only, not the board's whole store.")
    if unread:
        note(f"PARTIAL: {unread} item(s) with no readable title, post link or date.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="EmploiTogo.info: the newest posts of the feed its home page links, one GET.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("jobs", help="the job posts of the feed, open or with no written deadline")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
