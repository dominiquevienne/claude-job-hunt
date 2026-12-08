#!/usr/bin/env python3
"""Jobs.lu (`en.jobs.lu`) — the Saongroup board of Luxembourg, server-rendered ASP.NET, read page by page.

  jobs_lu.py list [--limit N] [--max-pages N]
  jobs_lu.py ad --id <n>  |  --url https://en.jobs.lu/ApplyForJob.aspx?Id=<n>

THE ENUMERATION IS `Jobs.aspx?Page=N`, AND THE BOARD COUNTS ITSELF

`/Jobs.aspx` lists every live advertisement, newest first, 40 to a page,
and states its own total on every page: «Displaying <b>40</b> of
<b>1129</b> Jobs». Measured 2026-12-07 10:37 UTC: pages 1, 2 and 29 served
(40, 40 and 9 `article.job-list-item`, 28 × 40 + 9 = 1129), page 30 a 404.
**The page form is honoured** — page 2's 40 ids are not page 1's (the
GuyanaIndex trap of #708, a query ignored and page one served again, is
not this host's). The walk stops on the first of: a page with no
`NextPageUrl`, a 404 past page one, a page with no item, `--max-pages`.

**THE WITNESS IS THE BOARD'S OWN «of N»**, read on page one and printed
beside the distinct ids emitted: «n emitted, the board states N — equal»,
or the gap. The list is ordered by date and moves while it is walked, so a
gap of a few is the inventory moving, and a gap of a page is a page lost.

THE RECORD, FROM THE LIST: the id (`article#job-id-<n>`, also in
`ApplyForJob.aspx?Id=<n>`), the title — **cut at about 45 characters with
«...» by the list itself**, so `title_truncated` says so and `ad` gives the
whole one — the employer and its board page (or «Not Disclosed», 2 of 1 129, emitted
as `employer: null, employer_disclosed: false`), the place as written
(«Steinsel, Luxemburg»), and the date label («Today», «1 Day Ago»,
«02 Dec») with the date it resolves to.

THE ADVERTISEMENT (`ad`) carries no JSON-LD (0 `JobPosting` on 2026-12-07):
it is read from its `dl` — company, «Location», «Payment», «Last updated»
(an absolute date), «Contract Type», «Hours» — the `job-html-description`
block (its e-mail addresses and telephone numbers replaced by markers,
named in `withheld_fields`), and the «Related Sectors» links. **An expired id answers 404 with
the title «Job Expired»** (`Id=100`, 2026-12-07) and exits 3.

THE RULES: `/robots.txt` 404 — no rules file, certain — and no sitemap
(`/sitemap.xml` 404). Four language hosts (en, fr, de, lu) serve the same
ids; `en` is read. Contacts are never emitted; the description is the
employer's text as published.

Measured for #1425 (opened under #1379), 2026-12-07 10:37–10:38 UTC.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact, is_date
from _zero import empty_first_page
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "en.jobs.lu"
BASE = "https://en.jobs.lu"
LIST = BASE + "/Jobs.aspx"
PAGE = LIST + "?Page={page}"
AD = BASE + "/ApplyForJob.aspx?Id={id}"
AD_RE = re.compile(r"^https?://(?:en|fr|de|lu|www)\.jobs\.lu/ApplyForJob\.aspx\?Id=(\d+)$", re.I)

ITEM_RE = re.compile(r'<article class="job-list-item[^"]*"\s+id="job-id-(\d+)">(.*?)</article>', re.S)
TOTAL_RE = re.compile(r"Displaying\s*<strong>\s*(\d+)\s*</strong>\s*of\s*<strong>\s*(\d+)\s*</strong>", re.I)
NEXT_RE = re.compile(r'id="NextPageUrl"[^>]*value="([^"]+)"')
WITHHELD = "not disclosed"
# the directory's dominant contact patterns (acbar and 120 others); a date is never a number to call
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working. Full walk of 2026-12-07 10:39 UTC:
# `title`, `url`, `ledger_id` filled on 1 129 of 1 129 items, `employer` on 1 127 (the two
# others «Not Disclosed» by their advertiser — the contract asks that SOME record fill it).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobs_lu] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)   # no rules file, no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9",
        "Accept-Language": "en,fr;q=0.8,de;q=0.6"})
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
    markup = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", markup or "")
    markup = re.sub(r"(?i)<br\s*/?>", "\n", markup)
    markup = re.sub(r"(?s)<[^>]+>", " ", markup)
    markup = htmlmod.unescape(markup)
    markup = re.sub(r"[ \t\r\f\v]+", " ", markup)
    return re.sub(r" ?\n ?", "\n", markup).strip()


def th(n):
    return f"{n:,}".replace(",", " ")


def resolve_date(label, today):
    """«Today» → today, «N Day(s) Ago» → today − N, «02 Dec» → that day of the latest year
    that does not put it in the future; anything else → None (the label is kept as written)."""
    s = (label or "").strip().lower()
    if s == "today":
        return today.isoformat()
    if s == "yesterday":
        return (today - dt.timedelta(days=1)).isoformat()
    m = re.fullmatch(r"(\d+)\s+days?\s+ago", s)
    if m:
        return (today - dt.timedelta(days=int(m.group(1)))).isoformat()
    m = re.fullmatch(r"(\d{1,2})\s+([a-z]{3})", s)
    if m and m.group(2) in MONTHS:
        try:
            d = dt.date(today.year, MONTHS[m.group(2)], int(m.group(1)))
        except ValueError:
            return None
        if d > today:
            try:
                d = d.replace(year=today.year - 1)
            except ValueError:
                return None
        return d.isoformat()
    return None


def parse_items(body, today):
    out = []
    for ident, block in ITEM_RE.findall(body):
        t = re.search(r'<a href="([^"]+)" class="job-title">(.*?)</a>', block, re.S)
        c = re.search(r'<a href="([^"]+)" class="recruiter-name">(.*?)</a>', block, re.S)
        nm = re.search(r'<span class="name">(.*?)</span>', block, re.S)
        plain = text(nm.group(1)) if nm and not c else None
        withheld = (plain or "").lower() == WITHHELD
        d = re.search(r'<span class="date">(.*?)</span>', block, re.S)
        loc = re.search(r'<span class="location">(.*?)</span>', block, re.S)
        title = text(t.group(2)) if t else None
        label = text(d.group(1)) if d else None
        out.append({
            "source": "jobs_lu", "country": "LU", "ledger_id": f"jobs_lu:{ident}", "id": ident,
            "url": AD.format(id=ident),
            "title": title,
            # the list cuts long titles at ~45 characters and appends «...»; `ad` has the whole title
            "title_truncated": bool(title and title.endswith("...")),
            # «Not Disclosed» is the advertiser's choice (2 of 1 129 on 2026-12-07), not a reading
            # fault: `employer` is null and `employer_disclosed` says why
            "employer": text(c.group(2)) if c else (None if withheld else plain or None),
            "employer_disclosed": not withheld,
            "employer_url": urllib.parse.urljoin(BASE + "/", c.group(1)) if c else None,
            "place": text(loc.group(1)) if loc else None,
            "posted_label": label,
            "posted": resolve_date(label, today),
        })
    return out


def cmd_list(a):
    today = dt.date.today()
    rows, seen, page, raw, stated = [], set(), 1, 0, None
    while True:
        url = LIST if page == 1 else PAGE.format(page=page)
        code, body = get(url)
        if code == 404 and page > 1:
            note(f"page {page}: HTTP 404 — past the last page.")
            break
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        items = parse_items(body, today)
        if page == 1:
            m = TOTAL_RE.search(body)
            stated = int(m.group(2)) if m else None
            if not items:
                die(empty_first_page("jobs_lu", "", "listing", where=url), EXIT_PARTIAL)
            if stated is None:
                note("page 1 states no «Displaying n of N» — no witness this run.")
        if not items:
            note(f"page {page}: no item — the walk stops here.")
            break
        raw += len(items)
        for it in items:
            if it["id"] in seen:
                continue
            seen.add(it["id"])
            rows.append(it)
        if not NEXT_RE.search(body):
            break
        if a.max_pages and page >= a.max_pages:
            note(f"--max-pages {a.max_pages} reached.")
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} item(s) over {page} page(s); **{len(rows)} distinct id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is not None:
        n = len(rows)
        if n == stated:
            note(f"{th(n)} emitted, the board states {th(stated)} — equal.")
        else:
            note(f"{th(n)} emitted, the board states {th(stated)} — {th(abs(stated - n))} "
                 + ("short" if stated > n else "more than it states")
                 + ("; --max-pages bounded the walk." if a.max_pages else
                    "; the list is ordered by date and moves while it is walked."))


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


def dl_pairs(block):
    pairs = {}
    for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", block, re.S):
        pairs[text(k).rstrip(":").strip().lower()] = text(v)
    return pairs


def cmd_ad(a):
    if a.url:
        m = AD_RE.match(a.url.strip())
        if not m:
            die(f"{a.url}: not an advertisement address — expected {AD.format(id='<n>')}")
        ident = m.group(1)
    else:
        ident = str(a.id)
        if not ident.isdigit():
            die(f"--id {a.id}: not a number")
    url = AD.format(id=ident)
    code, body = get(url)
    if code == 404:
        die(f"{url}: HTTP 404 — the board answers «Job Expired» for an id it no longer serves.", EXIT_GONE)
    if code != 200:
        die(f"{url}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    head = re.search(r'<div class="job-details-header">(.*?)<article', body, re.S)
    if not head:
        die(f"{url}: HTTP 200 and no `job-details-header` — the page changed shape.", EXIT_PARTIAL)
    h = head.group(1)
    t = re.search(r'<h1 class="job-title">(.*?)</h1>', h, re.S)
    co = re.search(r'<dd class="company-name">(.*?)</dd>', h, re.S)
    pairs = dl_pairs(re.sub(r'<dd class="company-name">.*?</dd>', "", h, flags=re.S))
    desc = re.search(r'class="inner-padding job-html-description">(.*?)<div class="acc-panel">', body, re.S)
    sectors = re.search(r"<dt>Related Sectors:</dt>\s*<dd>(.*?)</dd>", body, re.S)
    updated = pairs.get("last updated")
    try:
        updated_iso = dt.datetime.strptime(updated, "%d %B %Y").date().isoformat() if updated else None
    except ValueError:
        updated_iso = None
    description, took = scrub(text(desc.group(1))[:20000] if desc else None)
    rec = {
        "source": "jobs_lu", "country": "LU", "ledger_id": f"jobs_lu:{ident}", "id": ident, "url": url,
        "title": text(t.group(1)) if t else None,
        "employer": text(co.group(1)) if co else None,
        "place": pairs.get("location"),
        "salary": None if (pairs.get("payment") or "").lower() in ("", "not communicated") else pairs.get("payment"),
        "updated": updated_iso,
        "updated_label": updated,
        "contract": pairs.get("contract type"),
        "hours": pairs.get("hours"),
        "sectors": [text(x) for x in re.findall(r"<a [^>]*>(.*?)</a>", sectors.group(1), re.S)] if sectors else [],
        # the employer's text as published, its e-mail addresses and telephone numbers out:
        # the card promises no recruiter contact, and a description is where they sit
        "description": description,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))
    missing = [k for k in ("title", "employer", "description") if not rec[k]]
    if missing:
        note(f"{', '.join(missing)} not read on this page — a reading fault until shown otherwise.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Jobs.lu — the Saongroup board of Luxembourg, Jobs.aspx page by page; the board's own «of N» is the witness.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every live advertisement — Jobs.aspx?Page=N, 40 a page, until no next page")
    s.add_argument("--limit", type=int)
    s.add_argument("--max-pages", type=int)
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one advertisement, from its page's dl and description")
    g = d.add_mutually_exclusive_group(required=True)
    g.add_argument("--id")
    g.add_argument("--url")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
