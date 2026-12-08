#!/usr/bin/env python3
"""Falkland Islands Government Careers — the islands' largest employer, read through the RSS feed of its JGP applicant-tracking site.

  fig_careers.py list [--limit N]

THE FEED IS THE LIST; NOTHING ELSE COUNTS IT

`https://ats-fig.jgp.co.uk/vacancies.rss` (JGP, the ATS behind
`jobs.gov.fk`) carries one `<item>` per open vacancy: title, the vacancy URL
(`/vacancies/<n>?type=feed`), `pubDate`, and the whole advertisement as
HTML in `<description>` — department, salary, role, package, closing date.
Measured 2026-12-07 13:42 UTC: one item, «Systems Accountant» (Treasury,
£59,867, closing 11 December 2026). **The HTML list `/vacancies` redirects to
a single-sign-on page on another host (`fig.sso.applyforthis.com`)** — not a
route, and the adapter's redirect guard would refuse to follow it blindly
(#1605). The government's HR page links the site and lists no vacancy.

**NO COUNT IS STATED ANYWHERE, SO THE WITNESS IS INTERNAL AND NAMED**: the
items in the feed against the records emitted, distinct vacancy ids. A feed
with zero items is said, not taken as «no vacancies» (`_zero`).

THE RECORD: the vacancy id, title, department (the first bold line of the
advertisement), the starting salary as written, the posting date, the
closing date («Closing Date for Applications 11 December 2026» → ISO), and
the advertisement's text — **the named contact's e-mail and any number are
withheld** (#1238/#1321; a candidate kept only when it IS a valid date,
#1609). The person's name, written in the text, stays.

THE RULES: `ats-fig.jgp.co.uk/robots.txt` answers 207 bytes that are not a
rules file (`certain: False`): no rules read, which opens (#283).

Only the Falkland Islands tenant of JGP is measured; the ATS may serve other
employers on other `ats-<tenant>.jgp.co.uk` hosts — not exercised here.

Measured for #1547 (opened under #1370), 2026-12-07 13:41–13:46 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import email.utils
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
from _withheld import withheld_a_contact
from _zero import empty_first_page
import _gated  # #1607

HOST = "ats-fig.jgp.co.uk"
FEED = "https://ats-fig.jgp.co.uk/vacancies.rss"
ITEM_RE = re.compile(r"<item>(.*?)</item>", re.S)
VAC_RE = re.compile(r"/vacancies/(\d+)")
CLOSING_RE = re.compile(r"Closing\s+Date(?:\s+for\s+Applications)?\s*:?\s*(\d{1,2}\s+[A-Za-z]+\s+\d{4})", re.I)
SALARY_RE = re.compile(r"(?:Starting\s+)?Salary\s*:?\s*([^\n]+)", re.I)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the one
# item of 2026-12-07 13:45 UTC (`employer` is the government; `department` the unit).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[fig_careers] {msg}", file=sys.stderr)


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
_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/rss+xml,application/xml;q=0.9", "Accept-Language": "en"})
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
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>", "\n", markup or "")
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def field(item, tag):
    m = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", item, re.S)
    if not m:
        return None
    v = m.group(1).strip()
    v = re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", v, flags=re.S)
    return htmlmod.unescape(v)


def iso_day(s):
    try:
        return dt.datetime.strptime(s.strip(), "%d %B %Y").date().isoformat()
    except (ValueError, AttributeError):
        return None


def record(item):
    link = (field(item, "link") or "").strip()
    m = VAC_RE.search(link)
    ident = m.group(1) if m else None
    body = field(item, "description") or ""
    plain = text(body) or ""
    dept = re.search(r"<p>\s*<strong>(.*?)</strong>\s*</p>", body, re.S)
    sal = SALARY_RE.search(plain)
    closing = CLOSING_RE.search(plain)
    pub = field(item, "pubDate")
    try:
        posted = email.utils.parsedate_to_datetime(pub).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if pub else None
    except (TypeError, ValueError):
        posted = None
    description, took = scrub(plain)
    r = {
        "source": "fig_careers", "country": "FK", "ledger_id": f"fig_careers:{ident}" if ident else None, "id": ident,
        "url": re.sub(r"\?type=feed$", "", link) or None,
        "title": text(field(item, "title")),
        "employer": "Falkland Islands Government",
        "department": text(dept.group(1)) if dept else None,
        "salary": sal.group(1).strip() if sal else None,
        "posted": posted,
        "closes": iso_day(closing.group(1)) if closing else None,
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, xml = get(FEED)
    if code != 200:
        die(f"{FEED}: HTTP {code}")
    items = ITEM_RE.findall(xml)
    if "<channel>" not in xml:
        die(f"{FEED}: HTTP 200 and no RSS <channel> — the feed changed shape.", EXIT_PARTIAL)
    rows, seen = [], set()
    for it in items:
        r = record(it)
        if not r["id"] or r["id"] in seen:
            continue
        seen.add(r["id"])
        rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"no count is stated: {len(items)} item(s) in the feed, **{len(rows)} distinct vacancy id(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if not items:
        note(empty_first_page("fig_careers", "", "vacancy", where=FEED))
    elif len(rows) < len(items):
        note(f"{len(items) - len(rows)} item(s) without a vacancy id or repeated — not emitted.")


def main():
    p = argparse.ArgumentParser(description="FIG Careers — the RSS feed of the Falkland Islands Government's JGP site; no count stated, the witness is internal.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy in the feed")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
