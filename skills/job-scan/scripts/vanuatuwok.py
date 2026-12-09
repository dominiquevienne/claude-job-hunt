#!/usr/bin/env python3
"""Vanuatu Wok (`vanuatuwok.vu`, Vanuatu) — «the latest job vacancies in Vanuatu», a JobRoller
board: its featured and latest jobs, page by page through the list's own link.

  vanuatuwok.py list [--limit N]

THE RULES: `vanuatuwok.vu/robots.txt` (2026-12-09): a `*` group withholds `/wp/wp-admin/`
(except `admin-ajax.php`), a second `*` group has an empty `Disallow:`; `Sitemap:
/sitemap_index.xml`. `/jobs` and `/jobs/page/N/` are open (certain), no `Crawl-delay`.

THE PAGES: `/jobs` (WordPress, theme JobRoller) shows «Featured Jobs» then «Latest Jobs»;
`/jobs/page/N/` («Latest Jobs (page N)») follow while the page links the next one. Each ad is a
`<li class="job …">` holding a `dl`: the type (`span.ftype`), the title link `/jobs/<slug>/`
followed by the company, the location, «Date Posted» (`<strong>4 Dec</strong> <span
class="year">2026</span>`), and a hidden `<input class='jr_fx_days_left_pid' value='11 days
left'>`. A featured ad may also sit in the latest list: it is read once, marked `featured`.

THE RECORD: slug, url, title and company (scrubbed of contacts), location, type, `posted`,
`closes` (today in Pacific/Efate plus «N days left»), `featured`, and `tender: true` when the
title is a call for quotations, proposals, tenders or expressions of interest — a procurement
notice, not a job (the board mixes them in). Logos never leave.

AGAINST WOK I KIK (#1864, which links this board's ads as «Open VW»): on 2026-12-09 it carried
16 of about 28 (#1867).

THE WITNESS: the pages walked until none links the next, and the distinct ads read; the board
states no total.

Measured for #1867, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "vanuatuwok.vu"
BASE = "https://vanuatuwok.vu"
LIST = BASE + "/jobs"
MAX_PAGES = 30
TZ = ZoneInfo("Pacific/Efate")
RETRY_WAIT = 10
sleep = time.sleep
today = lambda: datetime.datetime.now(TZ).date()  # noqa: E731
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
CARD = re.compile(r'<li class="(job(?: [^"]*)?)">')
TYPE = re.compile(r'<dd class="type">(.*?)</dd>', re.S)
TITLE = re.compile(r'<dd class="title">\s*<strong><a href="(https://vanuatuwok\.vu/jobs/([^"/]+)/)">(.*?)</a></strong>(.*?)</dd>', re.S)
PLACE = re.compile(r'<dd class="location">(.*?)</dd>', re.S)
POSTED = re.compile(r'<dd class="date"><strong>\s*(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s*</strong>\s*<span class="year">(\d{4})</span>')
LEFT = re.compile(r"jr_fx_days_left_pid' value='(\d+) days? left'")
TENDER = re.compile(r"\b(?:RFQ|RFP|EOI|request for (?:quotations?|proposals?)|tenders?|expressions? of interest)\b", re.I)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# VU: +678 and seven-digit numbers (ITU plan) — the common body, and a bare 7 (#1829)
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[vanuatuwok] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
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


def text(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def cards(body):
    marks = list(CARD.finditer(body or ""))
    return [(m.group(1), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def record(classes, block):
    t = TITLE.search(block)
    if not t:
        return None
    inner = re.sub(r"<div class='jr_fx_temp_thumb'.*?</div>|<input[^>]*>", " ", t.group(3), flags=re.S)
    title, t1 = scrub(text(inner) or None)
    employer, t2 = scrub(text(t.group(4)) or None)
    took = t1 + t2
    kind, place, posted, left = TYPE.search(block), PLACE.search(block), POSTED.search(block), LEFT.search(t.group(3))
    when = None
    if posted and posted.group(2).lower() in MONTHS:
        try:
            when = datetime.date(int(posted.group(3)), MONTHS[posted.group(2).lower()], int(posted.group(1))).isoformat()
        except ValueError:
            when = None
    r = {"source": "vanuatuwok", "country": "VU", "ledger_id": f"vanuatuwok:{t.group(2)}", "id": t.group(2),
         "url": t.group(1), "title": title, "employer": employer,
         "place": text(place.group(1)) or None if place else None,
         "type": text(kind.group(1)) or None if kind else None, "posted": when,
         "closes": (today() + datetime.timedelta(days=int(left.group(1)))).isoformat() if left else None,
         "featured": "job-featured" in classes.split()}
    if TENDER.search(title or ""):
        r["tender"] = True
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    rows, pages, failed, unread, url = {}, 0, [], 0, LIST
    while url and pages < MAX_PAGES:
        code, body = get(url)
        found = cards(body) if code == 200 else []
        if code == 200 and not found and pages == 0:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = cards(body) if code == 200 else []
        if code != 200 or not found:
            why = f"HTTP {code}" if code != 200 else "no job — the page changed shape"
            if pages == 0:
                die(f"{url}: {why} — the first page is the run's spine.")
            failed.append(f"page {pages + 1}: {why}")
            break
        pages += 1
        for classes, block in found:
            r = record(classes, block)
            if r is None:
                unread += 1
            elif r["id"] in rows:
                rows[r["id"]]["featured"] = rows[r["id"]]["featured"] or r["featured"]
            else:
                rows[r["id"]] = r
        nxt = f"{LIST}/page/{pages + 1}/"
        url = nxt if f'href="{nxt}"' in body else None
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    tenders = sum(1 for r in out if r.get("tender"))
    note(f"{pages} page(s), {len(out)} distinct ad(s) read"
         + (f", {tenders} of them a call for quotations or tenders, not a job" if tenders else "")
         + (f", **{unread} card(s) unreadable**" if unread else "")
         + ("; no page links a next one" if not failed else "") + " — the board states no total"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if failed or unread:
        if failed:
            note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Vanuatu Wok (Vanuatu) — the featured and latest jobs, every page; no logo.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list, through its own next link")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
