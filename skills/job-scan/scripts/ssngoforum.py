#!/usr/bin/env python3
"""South Sudan NGO Forum — «Job Vacancies» (`comms.southsudanngoforum.org`): the vacancies
NGOs operating in South Sudan post on the Forum's Discourse portal, emitted only when the
post's own text states a deadline that has not passed.

  ssngoforum.py jobs [--days N] [--limit N]

THE LIST

The category `jobs` (id 5, «Job vacancies with NGOs operating in South Sudan», 15 121 topics
on 2026-12-08, `read_restricted: false`) is read through the forum's own JSON — the pages a
browser reads: `/c/jobs/5.json?page=N`, 30 topics a page, newest activity first. The pinned
«Terms and Policies» topic is not an advert and is skipped. A run reads the topics CREATED
within `--days` (default 45, a declared window, printed in the run line); the walk stops at
the first page that brings none.

WHAT IS OPEN

The list carries no deadline. Each topic's first post (`/t/N.json`) is read, and its text is
searched for a deadline phrase («Deadline», «Closing date», «on or before», «not later
than», «applications close…») followed by a date. **Only a topic whose stated deadline is
today or later is emitted.** On 2026-12-08, 2 of 6 recent topics stated it in their text;
the others carry it in their attachments (PDF, DOCX), which are not read: those are
COUNTED, not emitted — their openness is unknown, and the run says how many.

The rules (2026-12-08): `*` refuses `/admin/`, `/auth/`, `/search`, `/session`, `/my`, `/g`,
`/badges`, the RSS feeds and `api_key` URLs; none is asked. No `Crawl-delay`: 2 s are ours.

EACH ADVERT

The topic id and address, its title (written by the posting NGO), the date it was posted,
the stated deadline, the number of attachments. **The post's text is the employer's and
carries e-mail addresses: it is COUNTED, never copied**, and only the deadline is read
from it. A topic may announce several posts; it is one record, as the forum shows it.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "comms.southsudanngoforum.org"
LIST = f"https://{HOST}/c/jobs/5.json"
TOPIC = f"https://{HOST}/t/{{}}.json"
ADDRESS = f"https://{HOST}/t/{{}}/{{}}"
DEFAULT_DAYS = 45

MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug",
                                      "sep", "oct", "nov", "dec"), 1)}
PHRASE = re.compile(r"(?i)\b(deadline|closing date|closes? on|closing on|on or before|not later than|"
                    r"applications? (?:will )?close|submission date|last date)\b")
_MON = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
_ORD = r"(?:\s*(?:st|nd|rd|th))?"
DATES = (
    ("dmy", re.compile(r"(?i)\b(\d{1,2})" + _ORD + r"\s*(?:of\s+)?" + _MON + r",?\s*(\d{4})\b")),
    ("mdy", re.compile(r"(?i)\b" + _MON + r"\s+(\d{1,2})" + _ORD + r"\s*,?\s*(\d{4})\b")),
    ("num", re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")),
    ("iso", re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")),
)
WINDOW = 160                                   # characters read after a deadline phrase

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1811: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# advert emitted. **SCOPE: topics created within --days whose own text states a deadline of
# today or later.** Zero emitted is a run that held when the count of topics read is printed.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ssngoforum] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def _date(kind, m):
    try:
        if kind == "dmy":
            return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()[:3]], int(m.group(1)))
        if kind == "mdy":
            return datetime.date(int(m.group(3)), MONTHS[m.group(1).lower()[:3]], int(m.group(2)))
        if kind == "num":        # day first, as the region writes it; an impossible day refuses
            return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except (ValueError, KeyError):
        return None


def deadline(body):
    """The first date written after the first deadline phrase that has one, or None."""
    for p in PHRASE.finditer(body):
        span = body[p.end():p.end() + WINDOW]
        found = []
        for kind, rx in DATES:
            m = rx.search(span)
            if m:
                d = _date(kind, m)
                if d:
                    found.append((m.start(), d))
        if found:
            return min(found)[1].isoformat()
    return None


def page_url(n):
    return LIST if n == 0 else f"{LIST}?page={n}"


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    since = (datetime.date.fromisoformat(today) - datetime.timedelta(days=a.days)).isoformat()
    rep = {"pages": 0, "read": 0, "expired": 0, "unstated": 0, "unreadable": 0, "failed": None}
    seen, emitted, n = set(), 0, 0
    while True:
        code, body = get(page_url(n))
        try:
            topics = json.loads(body)["topic_list"]["topics"] if code == 200 else None
        except (ValueError, KeyError, TypeError):
            topics = None
        if topics is None:
            rep["failed"] = f"list page {n}: " + (f"HTTP {code}" if code != 200 else "not the forum's shape")
            if n == 0:
                die(f"{page_url(n)}: {rep['failed']}", EXIT_PARTIAL if code == 200 else EXIT_BROKEN)
            break
        rep["pages"] += 1
        fresh = [t for t in topics if isinstance(t, dict) and not t.get("pinned")
                 and str(t.get("created_at", ""))[:10] >= since]
        if not fresh:
            break
        for t in fresh:
            tid = t.get("id")
            if tid in seen:
                continue
            seen.add(tid)
            rep["read"] += 1
            tc, tb = get(TOPIC.format(tid))
            if tc is None:
                tc, tb = get(TOPIC.format(tid))
            try:
                post = json.loads(tb)["post_stream"]["posts"][0] if tc == 200 else None
            except (ValueError, KeyError, TypeError, IndexError):
                post = None
            if post is None:
                rep["unreadable"] += 1
                continue
            cooked = post.get("cooked") or ""
            closes = deadline(text(cooked))
            if closes is None:
                rep["unstated"] += 1
                continue
            if closes < today:
                rep["expired"] += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps({
                "source": "ssngoforum", "country": "SS",
                "ledger_id": f"ssngoforum:{tid}", "id": str(tid),
                "url": ADDRESS.format(t.get("slug") or "topic", tid),
                "title": text(t.get("title")),
                "posted": str(t.get("created_at", ""))[:10] or None,
                "closes": closes,
                "attachments": len(re.findall(r'href="[^"]+\.(?:pdf|docx?)"', cooked, re.I)),
                # the posting NGO's text (e-mail addresses included): counted, never copied
                "description_chars": len(text(cooked)),
            }, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            break
        n += 1
    note(f"{emitted} advert(s) emitted. Window: topics created since {since} (--days {a.days}); "
         f"{rep['pages']} list page(s), {rep['read']} topic(s) read: {rep['expired']} past the deadline "
         f"their text states, **{rep['unstated']} stating none in their text (in an attachment or not at "
         f"all: openness unknown, not emitted)**, {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['failed']}" if rep["failed"] else "") + ".")
    if rep["unreadable"] or rep["failed"]:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="South Sudan NGO Forum's job vacancies whose text states an open deadline.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="topics created within --days whose text states a deadline of today or later")
    j.add_argument("--days", type=int, default=DEFAULT_DAYS)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
