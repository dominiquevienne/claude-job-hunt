#!/usr/bin/env python3
"""Bolha (`www.bolha.com`) — Slovenia's national classifieds site, its employment category `/zaposlitve`, read page by page.

  bolha.py list [--limit N] [--max-pages N]
  bolha.py ad --url https://www.bolha.com/<category>/<slug>-oglas-<id>

THE CATEGORY COUNTS ITSELF, AND PAST THE LAST PAGE IT STARTS AGAIN

`/zaposlitve` serves 25 cards a page and, in its JSON-LD, an `ItemList`
«Oglasi na bolha.com» with `numberOfItems: 1675` and the same 25 URLs
(measured 2026-12-07 11:26 UTC: the card ids and the list's ids equal on
pages 1, 2 and 67). The pager is JavaScript buttons; `?page=N` serves page
N. **Past the last page the category wraps**: `?page=68` served page one's
ids again, so a walk that waited for an empty page would never end. The
adapter walks `?page=1 … ceil(numberOfItems / 25)` and also stops on the
first page whose ids were all already seen.

**THE WITNESS IS `numberOfItems`**, printed beside the distinct ids: «n
emitted, the board states N — equal», or the gap.

THE RECORD, FROM THE CARD: the id (`name="<n>"`, also `-oglas-<n>` in the
URL), the title as the advertiser capitalised it, the date (`<time
datetime>`, UTC), the place («Center - Maribor»), the category from the
path (`trgovina-redne-zaposlitve`), and the advertiser (`ownerName`). **The
advertiser is often the public employment service reposting** («ZRSZ -
Območna služba Maribor») — `advertiser` is that name, not the employer; the
employer is named inside the text («Naziv delodajalca»), which `ad` reads.

THE ADVERTISEMENT (`ad`) has no `JobPosting`: the title, the «Osnovne
informacije» list (location, internal number), the description, the
publication date. **The owner's contact block (`ClassifiedDetailOwnerDetails`)
is never read**, and the description passes the contact scrub (#1238/#1321).

THE RULES NAME `Claude-User` in a group (with ChatGPT-User, Perplexity-User
and others) that refuses image sizes, `ctl=` browse, contact and
seller-contact paths, `/compare-ads`, `/contact-us`, `/search`: `/zaposlitve`,
`?page=` and the advertisement paths are open to us, certain.

Measured for #1440 (opened under #1384), 2026-12-07 11:24–11:30 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import math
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

HOST = "www.bolha.com"
BASE = "https://www.bolha.com"
LIST = BASE + "/zaposlitve"
PER_PAGE = 25
AD_RE = re.compile(r"^https://www\.bolha\.com/([a-z0-9-]+)/[a-z0-9-]+-oglas-(\d+)/?$")
CARD_RE = re.compile(r'<article class="container"[^>]*>(.*?)</article>', re.S)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
COMMENT_RE = re.compile(r"<!--[^>]*-->")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d", seven=True)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — `title`, `url`, `ledger_id`
# filled on 1 675 of the 1 675 cards of the run of 2026-12-07 11:28 UTC, `advertiser` on 1 675.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "advertiser"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bolha] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written for our group: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9", "Accept-Language": "sl,en;q=0.5"})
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
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", markup or "")
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>", "\n", t)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    """Contacts out of a text, and the names of what left (#1238/#1321)."""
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


def stated(body):
    """`numberOfItems` of the JSON-LD `ItemList` whose items are advertisements."""
    for block in LD_RE.findall(body or ""):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for node in d.get("@graph", []) if isinstance(d, dict) else []:
            for ent in node.get("mainEntity") or [] if isinstance(node.get("mainEntity"), list) else []:
                items = ent.get("itemListElement") or []
                if any("-oglas-" in str((i.get("item") or {}).get("url", "")) for i in items):
                    n = ent.get("numberOfItems")
                    return n if isinstance(n, int) else None
    return None


def cards(body):
    out = []
    for c in CARD_RE.findall(COMMENT_RE.sub("", body or "")):
        a = re.search(r'<a href="([^"]+)" class="link" name="(\d+)"[^>]*>(.*?)</a>', c, re.S)
        if not a:
            continue
        url = urllib.parse.urljoin(BASE + "/", a.group(1))
        m = AD_RE.match(url)
        t = re.search(r'<time datetime="([^"]+)"', c)
        loc = re.search(r'class="locationText"[^>]*>(.*?)</span>', c, re.S)
        own = re.search(r'class="ownerName"[^>]*>(.*?)</span>', c, re.S)
        out.append({
            "source": "bolha", "country": "SI", "ledger_id": f"bolha:{a.group(2)}", "id": a.group(2),
            "url": url, "title": text(a.group(3)),
            "category": m.group(1) if m else None,
            "posted": t.group(1) if t else None,
            "place": text(loc.group(1)) if loc else None,
            # the name on the card: often the employment service reposting, not the employer
            "advertiser": text(own.group(1)) if own else None,
        })
    return out


def cmd_list(a):
    rows, seen, raw, total, page, last = [], set(), 0, None, 1, None
    while True:
        url = LIST if page == 1 else f"{LIST}?page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        items = cards(body)
        if page == 1:
            total = stated(body)
            if not items:
                die(empty_first_page("bolha", "", "advertisement", where=url), EXIT_PARTIAL)
            if total is None:
                note("page 1 states no `numberOfItems` — the walk stops on the first page that brings nothing new.")
            else:
                last = max(1, math.ceil(total / PER_PAGE))
        fresh = [it for it in items if it["id"] not in seen]
        if not fresh:
            # the category wraps past its last page (`?page=68` served page one on 2026-12-07)
            note(f"page {page}: nothing new — the walk stops here.")
            break
        raw += len(items)
        for it in fresh:
            seen.add(it["id"])
            rows.append(it)
        if last is not None and page >= last:
            break
        if a.max_pages and page >= a.max_pages:
            note(f"--max-pages {a.max_pages} reached.")
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} card(s) over {page} page(s); **{len(rows)} distinct id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if total is not None:
        n = len(rows)
        if n == total:
            note(f"{th(n)} emitted, the board states {th(total)} — equal.")
        else:
            note(f"{th(n)} emitted, the board states {th(total)} — {th(abs(total - n))} "
                 + ("short" if total > n else "more than it states")
                 + ("; --max-pages bounded the walk." if a.max_pages else
                    "; the list is ordered by date and moves while it is walked."))


def cmd_ad(a):
    url = a.url.strip()
    m = AD_RE.match(url)
    if not m:
        die(f"{a.url}: not a Bolha advertisement address ({BASE}/<category>/<slug>-oglas-<id>)")
    code, body = get(url)
    if code in (404, 410):
        die(f"{url}: HTTP {code}", EXIT_GONE)
    if code != 200:
        die(f"{url}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    s = COMMENT_RE.sub("", body)
    h1 = re.search(r'<h1 class="ClassifiedDetailSummary-title">(.*?)</h1>', s, re.S)
    desc = re.search(r'<div class="ClassifiedDetailDescription-text"[^>]*>(.*?)</div>', s, re.S)
    if not h1 or not desc:
        die(f"{url}: HTTP 200 and no title or no description — the page changed shape.", EXIT_PARTIAL)
    basic = dict((text(k), text(v)) for k, v in re.findall(
        r'<dt class="ClassifiedDetailBasicDetails-listTerm">(.*?)</dt>\s*<dd class="ClassifiedDetailBasicDetails-listDefinition">(.*?)</dd>', s, re.S))
    system = dict((text(k), text(v)) for k, v in re.findall(
        r'<dt class="ClassifiedDetailSystemDetails-listTerm">(.*?)</dt>\s*<dd[^>]*class="ClassifiedDetailSystemDetails-listData">(.*?)</dd>', s, re.S))
    # the owner's block (`ClassifiedDetailOwnerDetails`) carries the contact: it is never read
    description, took = scrub(text(desc.group(1)))
    emp = re.search(r"Naziv delodajalca:\s*([^\n]+)", description or "")
    rec = {
        "source": "bolha", "country": "SI", "ledger_id": f"bolha:{m.group(2)}", "id": m.group(2), "url": url,
        "title": text(h1.group(1)),
        "category": m.group(1),
        "place": basic.get("Lokacija"),
        "employer": emp.group(1).strip() if emp else None,
        "published": system.get("Oglas je objavljen"),
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Bolha — Slovenia's classifieds, /zaposlitve page by page to ceil(numberOfItems/25); the category wraps past its last page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every employment advertisement — ?page=1 … ceil(numberOfItems/25)")
    s.add_argument("--limit", type=int)
    s.add_argument("--max-pages", type=int)
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one advertisement, its details and its text; the owner's contact block is never read")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
