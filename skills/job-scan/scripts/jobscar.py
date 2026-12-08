#!/usr/bin/env python3
"""Jobscar (`jobscar.info`) — «Job Vacancies in CAR», mostly humanitarian vacancies on a WordPress site that also carries a blog.

  jobscar.py list [--limit N] [--window-days N]

THE SITEMAP IS AN ARCHIVE; EACH JOB PAGE SAYS WHEN IT CLOSES

The Yoast index the rules declare carries two `jobs` members
(`jobs-sitemap.xml`, `jobs-sitemap2.xml`): 1 336 `/jobs/<slug>/` addresses
with lastmods from 2025-03 to today — an archive, not the live list
(2026-12-07 13:30 UTC). The front page paginates to `/page/134/` and mixes
jobs with blog posts; `/jobs/` itself is a 404; the REST API does not expose
the type. **Each job page carries a `JobPosting` with `validThrough`.**

So the adapter takes the job addresses whose `lastmod` falls inside a
declared window (`--window-days`, 60 by default: 133 addresses on
2026-12-07), reads each page's `JobPosting`, and emits those still open
(`validThrough` today or later, or no `validThrough` at all — said). The
path is the filter: only `/jobs/` addresses are read, never blog posts.

**NO COUNT IS STATED, SO THE WITNESS IS INTERNAL AND NAMED**: the addresses
in the window, the pages read, the pages without a `JobPosting`, the ones
whose `JobPosting` is empty (`{"@type": "JobPosting"}` alone — 1 on
2026-12-07, not emitted: nothing to judge open), the ones closed, the ones
emitted. *What the window cannot see is named too*: an
offer last modified before the window and still open is missed by
construction; the run says how many addresses lie outside it.

THE RECORD: title, employer (`hiringOrganization`), place, posting date,
closing date, employment type, the description (e-mails and numbers
scrubbed — a candidate is kept only when it IS a valid date, the guard of
#1609). Redirects are re-gated (#1605). The rules (439 B) refuse only
WooCommerce paths, `add-to-cart`, `/wp-admin/`.

Measured for #1537 (opened under #1367), 2026-12-07 13:28–13:36 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact
import _gated  # #1607

HOST = "jobscar.info"
BASE = "https://jobscar.info"
SITEMAPS = (BASE + "/jobs-sitemap.xml", BASE + "/jobs-sitemap2.xml")
URL_RE = re.compile(r"<url>\s*<loc>\s*([^<]+?)\s*</loc>\s*<lastmod>\s*([^<]+?)\s*</lastmod>", re.S)
JOB_PATH_RE = re.compile(r"^https?://(?:www\.)?jobscar\.info/jobs/[^/?#]+/?$")
WINDOW_DAYS = 60

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on every
# record emitted on 2026-12-07 13:35 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobscar] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    url = re.sub(r"^http://", "https://", url)   # the sitemaps write http://; the host serves https
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml;q=0.9", "Accept-Language": "fr,en;q=0.5"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def is_date(s):
    m = DATE_RE.fullmatch(s.strip())
    if not m:
        return False
    d, mo = (int(m.group(3)), int(m.group(2))) if m.group(1) else (int(m.group(4)), int(m.group(5)))
    return 1 <= d <= 31 and 1 <= mo <= 12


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


def text(markup):
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", htmlmod.unescape(markup or ""))
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def in_window(entries, today, days):
    """(addresses inside the window, count outside) — `entries` are (url, lastmod) from the sitemaps."""
    cut = dt.datetime.combine(today - dt.timedelta(days=days), dt.time(), dt.timezone.utc)
    inside, outside = [], 0
    for url, lastmod in entries:
        if not JOB_PATH_RE.match(url):
            continue
        try:
            when = dt.datetime.fromisoformat(lastmod.replace("Z", "+00:00"))
        except ValueError:
            when = None
        if when is not None and when.tzinfo is None:
            when = when.replace(tzinfo=dt.timezone.utc)
        if when is None or when >= cut:
            inside.append(url)
        else:
            outside += 1
    return inside, outside


def record(url, p):
    org = p.get("hiringOrganization") or {}
    loc = p.get("jobLocation") or {}
    if isinstance(loc, list):
        loc = loc[0] if loc else {}
    addr = (loc.get("address") if isinstance(loc, dict) else None) or {}
    place = addr.get("addressLocality") if isinstance(addr, dict) else (addr if isinstance(addr, str) else None)
    description, took = scrub(text(p.get("description")))
    slug = url.rstrip("/").rsplit("/", 1)[1]
    r = {
        "source": "jobscar", "country": "CF", "ledger_id": f"jobscar:{slug}", "id": slug,
        "url": re.sub(r"^http://", "https://", url),
        "title": text(p.get("title")),
        "employer": text(org.get("name")) if isinstance(org, dict) else None,
        "place": text(place),
        "employment_type": p.get("employmentType"),
        "posted": p.get("datePosted"),
        "closes": (p.get("validThrough") or "")[:10] or None,
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    today = dt.date.today()
    entries = []
    for sm in SITEMAPS:
        code, xml = get(sm)
        if code != 200:
            die(f"{sm}: HTTP {code}", EXIT_PARTIAL if entries else EXIT_BROKEN)
        entries += URL_RE.findall(xml)
    if not entries:
        die(f"{SITEMAPS[0]}: HTTP 200 and no <url> with a lastmod — the sitemap changed shape.", EXIT_PARTIAL)
    urls, outside = in_window(entries, today, a.window_days)
    rows, missing, empty, closed, undated = [], [], [], 0, 0
    for url in urls:
        code, body = get(url)
        if code in (404, 410):
            missing.append(url)
            continue
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        found = [p for p in postings(body) if isinstance(p, dict)]
        if not found:
            missing.append(url)
            continue
        r = record(url, found[0])
        if not r["title"]:
            # `{"@type": "JobPosting"}` and nothing else (un-minusca-sapeur-pompier, 2026-12-07):
            # no title, no closing date — nothing to judge open; counted and named, not emitted
            empty.append(url)
            continue
        if r["closes"] and r["closes"] < today.isoformat():
            closed += 1
            continue
        if not r["closes"]:
            undated += 1
        rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(entries)} job address(es) in the sitemaps; {len(urls)} inside the {a.window_days}-day window, "
         f"{outside} before it (an offer there still open is not seen).")
    note(f"no count is stated: {len(urls)} page(s) read — {len(missing)} without a JobPosting or gone, "
         f"{len(empty)} with an empty JobPosting, {closed} closed (validThrough past), **{len(rows)} open emitted**"
         + (f" ({undated} with no validThrough)" if undated else "")
         + (f", {a.limit} printed under --limit" if a.limit else "") + ".")
    if empty:
        note("empty JobPosting (no title, no closing date — not emitted): " + ", ".join(empty[:5]) + ".")
    if urls and len(missing) + len(empty) == len(urls):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Jobscar — the jobs sitemaps (an archive) windowed by lastmod, each page's JobPosting read; only open offers emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the open offers among the job pages modified in the window")
    s.add_argument("--limit", type=int)
    s.add_argument("--window-days", type=int, default=WINDOW_DAYS)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
