#!/usr/bin/env python3
"""Optius (`www.optius.com`, Slovenia) — the career portal that succeeded mojazaposlitev.si.

  optius.py jobs [--limit N]
  optius.py ad   --url <advert URL>

THE LIST STATES ITS TOTAL

`/iskalci/prosta-delovna-mesta/` is rendered server-side and says
«Aktualna prosta delovna mesta: 1050» (2026-12-07); its own pager writes
`?s=20`, `?s=40` … — an OFFSET, twenty adverts a page. `jobs` walks the offsets
until the stated total is reached and reports what it read against it. The job
sitemap the rules declare (`/sitemap.xml/sitemap/Job/1` and `/2`) held the same
1 050 `<loc>` that evening; the list is read instead because it carries the
title, the teaser, the deadline, the place and the employer on every row, in
53 requests rather than 1 050.

**Promoted adverts (`class="item is-exposed"`) can recur on later pages**, so
the sweep keys on the advert id (`id="job969222"`) and counts a repeat as a
repeat, never as a new advert.

EACH ROW

`<h3>` the title; `.short-desc` a teaser written by the employer; «Prijave do»
the closing date (`6. 1. 2027`); «Kraj dela» the place of work; `.company-name`
the employer, named on the row. The teaser is free text and goes through the
e-mail and telephone scrub; any marker is declared.

`ad --url` reads the advert's JSON-LD JobPosting (employer, dates, contract
type, place, currency) and counts its description instead of copying it.

The rules (`Disallow: /admin`, `Allow: /`) declare no `Crawl-delay`, but the list answers
429 past about thirty requests a minute: 5 s are ours, and a 429 is waited out once.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _withheld import is_date, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.optius.com"
LIST = f"https://{HOST}/iskalci/prosta-delovna-mesta/"
PAGE_SIZE = 20                       # what the site's own pager steps by
AD_PATH = re.compile(r"^/iskalci/prosta-delovna-mesta/[^/]+-(\d+)-\d+/$")
TOTAL = re.compile(r"Aktualna prosta delovna mesta:\s*(?:<[^>]+>\s*)*(\d+)")
ITEM_SPLIT = re.compile(r'<li class="(item[^"]*)" id="job(\d+)">')
HREF = re.compile(r'href="(/iskalci/prosta-delovna-mesta/[^"?#]+/)"')
TITLE = re.compile(r'(?s)<h3[^>]*>(.*?)</h3>')
TEASER = re.compile(r'(?s)<div class="short-desc[^"]*">(.*?)</div>')
INFO = re.compile(r'(?s)<li>\s*<div class="left">(.*?)</div>\s*<div class="right">(.*?)</div>\s*</li>')
COMPANY = re.compile(r'(?s)<div class="company-name">(.*?)</div>')
DAY = re.compile(r"^(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})$")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 8               # Slovenian numbers: 0 + 8 digits, or +386 and 8

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1433: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every advert the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[optius] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# **The rules declare no `Crawl-delay`, and a rate is enforced anyway.** At 2 s a request
# the list answered HTTP 429 on its 32nd page (2026-12-07 23:28Z, ~62 s into the sweep): an
# unstated threshold near 30 requests a minute. 5 s are ours, and declared as ours.
_PACE = Pace(HOST, own=5.0)
RETRY_AFTER_DEFAULT, RETRY_AFTER_CAP = 60.0, 300.0


def _retry_after(headers):
    v = (headers or {}).get("Retry-After") if headers is not None else None
    try:
        return min(max(float(v), 0.0), RETRY_AFTER_CAP)
    except (TypeError, ValueError):
        return RETRY_AFTER_DEFAULT


def fetch(url, _sleep=None):
    """(code, body). A 429 is waited out ONCE, for the host's `Retry-After` (capped), then
    the request is made again; a second 429 is returned as it is — the sweep stops there."""
    import time
    sleep = _sleep or time.sleep
    gate(url)
    for attempt in (1, 2):
        _PACE.wait()
        req = urllib.request.Request(wire_url(url), headers={
            "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "sl-SI,sl;q=0.9,en;q=0.8"})
        try:
            with _gated.urlopen(req, timeout=60) as r:
                return r.getcode(), decode_body(r.read(), r.headers)[0]
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt == 1:
                wait = _retry_after(e.headers)
                note(f"{url}: HTTP 429 — waiting {wait:.0f} s as the host asks, then once more.")
                sleep(wait)
                _gated.go_on(urllib.parse.urlsplit(url).netloc)     # once, after the wait the host itself asked for
                continue
            return e.code, ""
        except (urllib.error.URLError, OSError) as e:
            die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def iso(s):
    m = DAY.match((s or "").strip())
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s or ""))


def page_url(offset):
    return LIST if offset == 0 else f"{LIST}?s={offset}"


def rows_of(page):
    """[(id, record or None)] for each advert row of a list page."""
    out = []
    bits = ITEM_SPLIT.split(page)
    for i in range(1, len(bits) - 2, 3):
        cls, jid, body = bits[i], bits[i + 1], bits[i + 2]
        href = HREF.search(body)
        title = TITLE.search(body)
        if not href or not title or not text(title.group(1)):
            out.append((jid, None))
            continue
        info = {text(k): text(v) for k, v in INFO.findall(body)}
        company = COMPANY.search(body)
        closes_text = re.sub(r"\s*Še \d+ dn\w*$", "", info.get("Prijave do", "")).strip()
        rec = {
            "source": "optius", "country": "SI",
            "ledger_id": f"optius:{jid}", "id": jid,
            "url": urllib.parse.urljoin(LIST, href.group(1)),
            "title": text(title.group(1)),
            "employer": text(company.group(1)) if company else None,
            "location": info.get("Kraj dela") or None,
            "closes": iso(closes_text),
            "teaser": scrub(text(TEASER.search(body).group(1))) if TEASER.search(body) else None,
            "promoted": "is-exposed" in cls.split(),
        }
        held = taken(rec)
        if held:
            rec["withheld_fields"] = held
            if withheld_a_contact(held):
                rec["contacts_withheld"] = True
        out.append((jid, rec))
    return out


def cmd_jobs(a):
    seen, emitted, bad, repeated, pages, total, failed = set(), 0, 0, 0, 0, None, None
    offset = 0
    while True:
        url = page_url(offset)
        code, page = fetch(url)
        if code != 200:
            failed = f"offset {offset}: HTTP {code}"
            break
        if total is None:
            t = TOTAL.search(page)
            if not t:
                die(f"{url}: no «Aktualna prosta delovna mesta: N» — the page changed; "
                    f"a misreading, not an empty board.", EXIT_PARTIAL)
            total = int(t.group(1))
        pages += 1
        got = rows_of(page)
        if not got:
            failed = f"offset {offset}: no row"
            break
        for jid, rec in got:
            if rec is None:
                bad += 1
                continue
            if jid in seen:
                repeated += 1
                continue
            seen.add(jid)
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        offset += PAGE_SIZE
        if offset >= total or (a.limit and emitted >= a.limit):
            break
    short = (total or 0) - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read; the board states {total}; {len(seen)} distinct, "
         f"{emitted} emitted, {repeated} repeated across pages, {bad} row(s) unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the board states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    parts = urllib.parse.urlsplit(a.url)
    m = AD_PATH.match(parts.path)
    if parts.netloc != HOST or not m:
        die(f"{a.url}: not an Optius advert address (https://{HOST}/iskalci/prosta-delovna-mesta/<slug>-<id>-<id>/)")
    code, page = fetch(a.url)
    if code in (404, 410):
        die(f"{a.url}: HTTP {code}", 3)
    if code != 200:
        die(f"{a.url}: HTTP {code}")
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"), None)
    if jp is None:
        die(f"{a.url}: no JobPosting in the page's JSON-LD — a misreading, not an advert without data.", EXIT_PARTIAL)
    addr = one(jp.get("jobLocation")).get("address") or {}
    desc = text(jp.get("description"))
    print(json.dumps({
        "source": "optius", "country": "SI",
        "ledger_id": f"optius:{m.group(1)}", "id": m.group(1), "url": a.url,
        "title": text(jp.get("title")) or None,
        "employer": text(one(jp.get("hiringOrganization")).get("name")) or None,
        "location": addr.get("addressLocality") or None,
        "posted": jp.get("datePosted"), "closes": jp.get("validThrough"),
        "contract": jp.get("employmentType"), "industry": jp.get("industry"),
        "salary_currency": jp.get("salaryCurrency"),
        "description_chars": len(desc),
    }, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Slovenian job adverts from Optius, through its own paged list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list states, page by page, against its total")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one advert's JobPosting")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
