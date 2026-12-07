#!/usr/bin/env python3
"""ictjob.lu (`www.ictjob.lu`) — the IT and digital board of Luxembourg: its job sitemap enumerates, its company pages describe.

  ictjob_lu.py list [--limit N] [--no-companies]

THE JOB SITEMAP IS THE ENUMERATION, AND THREE COUNTS AGREE

The rules (259 B) declare `Sitemap: https://www.ictjob.lu/sitemap.xml`, an
index of 12 members; `/en/jobs-sitemap.xml` lists every live advertisement
as `/en/job/<employer-and-title-slug>/<n>-<id>` — **146 on 2026-12-07 10:45
UTC, 146 distinct ids**. The search page `/en/search-it-jobs` states
`numResult=146` in its inline script, and the 19 company pages of
`/en/companies-sitemap.xml` state counts that sum to 146. The adapter prints
the sitemap's count beside the search page's: «n in the sitemap, the board
states N — equal», or the gap.

**THE KEY IS THE NUMBER AFTER THE DASH.** The leading `<n>` is 1 on 106 of
146, 2 on 32, 3 on 5, 4 on 3 — a counter, not a key; the trailing number is
unique on 146 of 146.

THE DETAILS COME FROM THE COMPANY PAGES, BECAUSE THE PAGER IS REFUSED

Each list page (search, role, company) carries up to 20 `li.search-item`
in schema.org microdata — title, employer, `datePosted` as «05/12»,
`addressLocality`, the skills as `description` — plus one promotional `li`
(«Create a Job Alert», no job link), skipped. **Page two and beyond are
drawn by `/<lang>/ajax/SearchResultsContent`, and the rules refuse
`/*/ajax/` to everyone**: the adapter never asks for it. Every company has
twenty advertisements or fewer except one (Europ IT Services, 24 on
2026-12-07), so the 19 company pages and the search page described 142 of
the 146. **The four others are emitted from the sitemap alone**: the
employer recognised in the slug when its name is known from the pages,
the title rebuilt from the rest of the slug, and `from_slug: true` says so.

THE ADVERTISEMENT PAGE IS NOT READ. `/en/job/<slug>/<n>-<id>` did not answer
the declared client on 2026-12-07 — three reads, two advertisements, a
read timeout each time (05:42 UTC at 25 s, 10:46 at 40 s, 10:48 at 120 s)
— while the root, the search page, the company pages and the sitemaps
answered in a second. **Consigned, not worked around**: the record carries
the advertisement's URL for the person to open.

Measured for #1427 (opened under #1379), 2026-12-07 10:45–10:50 UTC. The
sibling `www.ictjob.be` (Belgium) is another host and is not read here.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import locs as sitemap_locs
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.ictjob.lu"
BASE = "https://www.ictjob.lu"
JOBS_SITEMAP = BASE + "/en/jobs-sitemap.xml"
COMPANIES_SITEMAP = BASE + "/en/companies-sitemap.xml"
SEARCH = BASE + "/en/search-it-jobs"
JOB_RE = re.compile(r"^https://www\.ictjob\.lu/en/job/([a-z0-9-]+)/(\d+)-(\d+)$")
COMPANY_RE = re.compile(r"^https://www\.ictjob\.lu/en/search-it-jobs/entity/[a-z0-9-]+/\d+$")
LI_RE = re.compile(r'<li class="search-item[^"]*"[^>]*>(.*?)</li>', re.S)
STATED_RE = re.compile(r"numResult=(\d+)")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working. Run of 2026-12-07: the four keys
# filled on 146 of 146 records (`title` rebuilt from the slug on 4, `from_slug: true`).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ictjob_lu] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if "/ajax/" in parts.path:
        # the rules refuse `/*/ajax/`; the adapter never builds such a URL, and says so if asked
        die(f"{url}: `/*/ajax/` is refused by the rules — never read.", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml;q=0.9",
        "Accept-Language": "en,fr;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            raw = r.read()
            enc = (r.headers.get("Content-Encoding") or "").strip().lower()
            if enc in ("gzip", "x-gzip") or raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            return r.getcode(), decode_body(raw, r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    markup = re.sub(r"(?s)<[^>]+>", " ", markup or "")
    return re.sub(r"\s+", " ", htmlmod.unescape(markup)).strip()


def th(n):
    return f"{n:,}".replace(",", " ")


def slugify(name):
    s = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def resolve_date(label, today):
    """«05/12» (day/month, no year) → that day of the latest year that is not in the future."""
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})\s*", label or "")
    if not m:
        return None
    try:
        d = dt.date(today.year, int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None
    if d > today:
        try:
            d = d.replace(year=today.year - 1)
        except ValueError:
            return None
    return d.isoformat()


def items(body, today):
    """The advertisements of one list page, by id; the promotional `li` has no job link and is skipped."""
    out = {}
    for li in LI_RE.findall(body):
        h = re.search(r'class="job-title search-item-link" href="\s*([^"]+?)\s*"', li)
        if not h:
            continue
        m = JOB_RE.match(h.group(1))
        if not m:
            continue
        t = re.search(r'<h2 class="job-title">(.*?)</h2>', li, re.S)
        c = re.search(r'<span class="job-company">(.*?)</span>', li, re.S)
        d = re.search(r'itemprop="datePosted">(.*?)</span>', li, re.S)
        loc = re.search(r'itemprop="addressLocality">(.*?)</span>', li, re.S)
        kw = re.search(r'itemprop="description" class="job-keywords">(.*?)</span>', li, re.S)
        label = text(d.group(1)) if d else None
        out[m.group(3)] = {
            "title": text(t.group(1)) if t else None,
            "employer": text(c.group(1)) if c else None,
            "place": text(loc.group(1)) if loc else None,
            "posted_label": label,
            "posted": resolve_date(label, today),
            "skills": [s.strip() for s in text(kw.group(1)).split(",") if s.strip()] if kw else [],
        }
    return out


def from_slug(slug, employers):
    """(employer, title) rebuilt from `<employer-slug>-<title-slug>`: the longest known employer
    whose slug prefixes this one; the title is the remainder, words capitalised as a slug can."""
    best = None
    for name in employers:
        s = slugify(name)
        if s and slug.startswith(s + "-") and (best is None or len(s) > len(slugify(best))):
            best = name
    rest = slug[len(slugify(best)) + 1:] if best else slug
    title = " ".join(rest.split("-")).strip()
    return best, (title[:1].upper() + title[1:]) if title else None


def cmd_list(a):
    today = dt.date.today()
    code, xml = get(JOBS_SITEMAP)
    if code != 200:
        die(f"{JOBS_SITEMAP}: HTTP {code}", EXIT_BROKEN)
    entries, odd = {}, 0
    for u in sitemap_locs(xml):
        m = JOB_RE.match(u.strip())
        if not m:
            odd += 1
            continue
        entries.setdefault(m.group(3), (u.strip(), m.group(1)))
    if not entries:
        die(f"{JOBS_SITEMAP}: HTTP 200 and no `/en/job/<slug>/<n>-<id>` — the sitemap changed shape.", EXIT_PARTIAL)
    if odd:
        note(f"{odd} sitemap URL(s) not of the advertisement form — not emitted.")

    details, stated = {}, None
    code, body = get(SEARCH)
    if code == 200:
        m = STATED_RE.search(body)
        stated = int(m.group(1)) if m else None
        details.update(items(body, today))
    else:
        note(f"{SEARCH}: HTTP {code} — no stated count this run.")
    pages = 1
    if not a.no_companies:
        code, cxml = get(COMPANIES_SITEMAP)
        if code != 200:
            note(f"{COMPANIES_SITEMAP}: HTTP {code} — details from the search page only.")
            cxml = ""
        for cu in sitemap_locs(cxml):
            cu = cu.strip()
            if not COMPANY_RE.match(cu):
                continue
            code, body = get(cu)
            pages += 1
            if code != 200:
                note(f"{cu}: HTTP {code} — its advertisements from the sitemap alone.")
                continue
            details.update(items(body, today))

    employers = sorted({d["employer"] for d in details.values() if d.get("employer")})
    rows, slugged = [], 0
    for ident, (url, slug) in entries.items():
        d = details.get(ident)
        rec = {"source": "ictjob_lu", "country": "LU", "ledger_id": f"ictjob_lu:{ident}", "id": ident, "url": url}
        if d:
            rec.update(d)
            rec["from_slug"] = False
        else:
            slugged += 1
            emp, title = from_slug(slug, employers)
            rec.update({"title": title, "employer": emp, "place": None, "posted_label": None,
                        "posted": None, "skills": [], "from_slug": True})
        rows.append(rec)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"**{len(rows)} distinct id(s) in the job sitemap**; {len(rows) - slugged} described by "
         f"{pages} list page(s), {slugged} from the sitemap slug alone (`from_slug`)"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if stated is not None:
        n = len(rows)
        if n == stated:
            note(f"{th(n)} in the sitemap, the board states {th(stated)} — equal.")
        else:
            note(f"{th(n)} in the sitemap, the board states {th(stated)} — {th(abs(stated - n))} "
                 + ("short" if stated > n else "more in the sitemap than the board states") + ".")
    extra = sorted(set(details) - set(entries))
    if extra:
        note(f"{len(extra)} id(s) on the list pages and not in the sitemap — not emitted: {', '.join(extra[:5])}.")


def main():
    p = argparse.ArgumentParser(description="ictjob.lu — the job sitemap enumerates, the company pages describe; `/*/ajax/` is refused by the rules and never read.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every advertisement in the job sitemap, described from the search and company pages")
    s.add_argument("--limit", type=int)
    s.add_argument("--no-companies", action="store_true", help="read the search page only (20 described); the rest from the slug")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
