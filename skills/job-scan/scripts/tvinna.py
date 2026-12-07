#!/usr/bin/env python3
"""Tvinna (`www.tvinna.is`) — «Skapandi störf á Íslandi», an Icelandic board of creative and qualified jobs, read on its own list.

  tvinna.py list [--window-days N] [--limit N]

A PLAIN LIST, NEWEST FIRST, THAT IS ALSO AN ARCHIVE

`/jobs/` serves 30 cards and links `/jobs/page/2/`, which links page 3, and
so on (2026-12-07 17:40 UTC). The rules are 22 bytes, `User-agent: *` /
`Allow: /`. No count is stated anywhere, and the WordPress REST API does not
expose the job type (`/wp-json/wp/v2/types`: post, page, attachment).

The list never drops an ad: walked whole on 2026-12-07 it held 1 695 ads
over 57 pages, dated 2010-12-30 to 2026-11-09 — and ONE posted in the last
thirty days. It is sorted newest first (pages 1–3 read 21:20 UTC). So the
walk is bounded by a publication window, `--window-days 90` by default: it
follows «next» while a page links the one after it AND the page's oldest
card is still inside the window; cards older than the window are not
emitted. Tvinna carries no expiry, so «inside the window» is the only
reading of «live» the board allows — an ad of 80 days may be filled.

THE WITNESS: none stated — the pages walked, the distinct ads read in the
window, and the cutoff said; the archive beyond it is named, not read.

THE RECORD, FROM THE CARD (`section.job-listing li`): title, address
(`/jobs/<slug>/`), employer, job type («Fullt starf»), the date as written
(«9.11.26» → ISO). Views are not kept. The card carries no contact; the ad
page is not fetched. Requests go through `_gated` (#1607), one a second.

Measured for #1458 (opened under #1373), 2026-12-07 17:35–17:45 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.tvinna.is"
BASE = "https://www.tvinna.is"
LIST = BASE + "/jobs/"
PAGE = BASE + "/jobs/page/{page}/"
CARD_RE = re.compile(r'<li>\s*<a href="(https://www\.tvinna\.is/jobs/([^"/]+)/)">(.*?)</a>\s*</li>', re.S)
MAX_PAGES = 200

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the cards of the
# run of 2026-12-07 17:45 UTC. `posted` is in the contract because the window is read on it: a run
# whose cards lost their date could no longer be bounded. The window is `--window-days` (90 by
# default), newest first; zero ads in it is the board's state on that day, said as such.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[tvinna] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "is,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def iso(d):
    m = re.fullmatch(r"\s*(\d{1,2})\.(\d{1,2})\.(\d{2})\s*", d or "")
    return f"20{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def cards(body):
    out = []
    for url, slug, c in CARD_RE.findall(body or ""):
        title = re.search(r"<h2>(.*?)</h2>", c, re.S)
        p = re.search(r"<p>(.*?)<span class=\"job-separator\"", c, re.S)
        jtype = re.search(r'<span class="jtype[^"]*">(.*?)</span>', c, re.S)
        date = re.search(r'<time class="date"><strong>(.*?)</strong>', c, re.S)
        if not title:
            continue
        out.append({
            "source": "tvinna", "country": "IS", "ledger_id": f"tvinna:{slug}", "id": slug,
            "url": url,
            "title": text(title.group(1)),
            "employer": text(p.group(1)) if p else None,
            "job_type": text(jtype.group(1)) if jtype else None,
            "posted": iso(text(date.group(1))) if date else None,
        })
    return out


def cmd_list(a):
    cutoff = (dt.date.today() - dt.timedelta(days=a.window_days)).isoformat()
    rows, seen, raw, older, undated, page, beyond = [], set(), 0, 0, 0, 1, False
    while page <= MAX_PAGES:
        url = LIST if page == 1 else PAGE.format(page=page)
        code, body = get(url)
        if code == 404 and page > 1:
            break
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        found = cards(body)
        if not found:
            if page == 1:
                die(f"{url}: HTTP 200 and no job card — the page changed shape.", EXIT_PARTIAL)
            break
        raw += len(found)
        for c in found:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            if c["posted"] is None:
                undated += 1
            elif c["posted"] < cutoff:
                older += 1
                continue
            rows.append(c)
        if PAGE.format(page=page + 1) not in body:
            break
        dated = [c["posted"] for c in found if c["posted"]]
        if dated and min(dated) < cutoff:
            beyond = True
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"no count is stated: {raw} card(s) over {page} page(s); **{len(rows)} distinct ad(s) emitted** "
         f"posted on or after {cutoff} (the {a.window_days}-day window)"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    note(f"{older} read and older than the window, not emitted"
         + (f"; {undated} without a readable date, emitted" if undated else "")
         + ("; the older pages are the archive, not walked." if beyond
            else "; the last page links no next — the whole list was walked."))
    if not rows:
        note(f"no ad posted in the last {a.window_days} days — the board's state today, not a failure.")


def main():
    p = argparse.ArgumentParser(description="Tvinna — /jobs/ and /jobs/page/N/, newest first, until a page reaches past the publication window; no count stated.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the ads posted inside the window, newest first")
    s.add_argument("--window-days", type=int, default=90, help="publication window in days (default 90)")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
