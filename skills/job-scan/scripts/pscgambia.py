#!/usr/bin/env python3
"""Public Service Commission of The Gambia (`pscgov.gm`) — the civil-service vacancies, one page.

  pscgambia.py jobs

ONE PAGE, ITS ANNOUNCEMENTS ARE THE UNIT

`/vacancies-1/` (WordPress, Elementor accordions) carries every open post on one
page; the government portal's `gambia.gov.gm/vacancies/` only links to it and to
a private board (2026-12-08). An accordion can hold several announcements (the
Ministry of Agriculture's held 21 on 2026-12-08), so the unit is the text
«VACANCY ANNOUNCEMENT», each with its «JOB TITLE», «Number of Vacancies», the
salary on the Government Integrated Pay Scale («Grade 8 … D101,892.00 …
per-annum») and «no later than 31st December, 2026». **No total is stated**:
the denominator is the announcements on the page, and one without a readable
title makes the run PARTIAL.

A notice past its «no later than» is never emitted (#2166): it is counted, the
last day itself is still open, and one without a readable date is emitted.

THE ADDRESS AND THE KEY

Announcements have no address of their own; `url` is the page. The ledger key
is the title and the department, hashed, so it survives a reordering.

NEVER CARRIED: the descriptions (the page's header carries the Commission's
own telephone and e-mail); only the department sentence is kept, scrubbed.
The rules (`*`: `/wp-admin/` and one plugin file) declare no `Crawl-delay`;
one request a run, 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import hashlib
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
from _withheld import is_date, taken, withheld_a_contact
from _open import Open, today_utc
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "pscgov.gm"
PAGE = f"https://{HOST}/vacancies-1/"
ANNOUNCEMENT = "VACANCY ANNOUNCEMENT"
ACCORDION = re.compile(r'ekit-accordion-title">(.*?)</span>', re.S)
TITLE = re.compile(r"JOB TITLE\s*:?\s*([^\n]+)")
POSITIONS = re.compile(r"Number of Vacancies\s*:?\s*[^\n]*?\(?\s*(\d+)\s*\)?\s*(?:positions?)?", re.I)
SALARY = re.compile(r"Grade\s*(\d+)[^\n]*?D\s?([\d,]+(?:\.\d+)?)[^\n]*?per[\s-]*annum", re.I | re.S)
CLOSES = re.compile(r"(?:no|not) later than\s+(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s+(\d{4})", re.I)
AT = re.compile(r"available (?:at|in) (?:the )?([^\n]+?)\.\s*(?:\n|$)", re.I)
MONTHS = {m: i for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"), 1)}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{5,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 7               # Gambian numbers: seven digits, +220 before

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1553: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every announcement emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[pscgambia] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    """Inline tags vanish without a space (the page splits «G</span>rade»); blocks become lines."""
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s or "", flags=re.S)
    s = re.sub(r"</?(?:b|strong|em|i|u|span|font|a)\b[^>]*>", "", s)
    s = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</h[1-6]>", "\n", s)
    s = html_mod.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in s.splitlines() if l.strip())


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s or "")) or None


def iso(m):
    if not m or m.group(2).lower() not in MONTHS:
        return None
    return f"{m.group(3)}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"


def announcements(page):
    """[(accordion title, block text)] — each «VACANCY ANNOUNCEMENT» under the accordion it sits in."""
    out, heads = [], [(m.start(), text(m.group(1))) for m in ACCORDION.finditer(page)]
    starts = [m.start() for m in re.finditer(ANNOUNCEMENT, page)]
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else len(page)
        head = next((h for pos, h in reversed(heads) if pos < s), None)
        out.append((head, text(page[s:e])))
    return out


def record(head, block):
    t = TITLE.search(block)
    title = t.group(1).strip(" :") if t else None
    if not title:
        return None
    pos, sal, at = POSITIONS.search(block), SALARY.search(block), AT.search(block)
    department = scrub(at.group(1)) if at else None
    key = hashlib.sha1(f"{title}|{department or head or ''}".encode()).hexdigest()[:12]
    amount = float(sal.group(2).replace(",", "")) if sal else None
    rec = {
        "source": "pscgambia", "country": "GM",
        "ledger_id": f"pscgambia:{key}", "id": key, "url": PAGE,
        "title": title, "employer": "Public Service Commission, The Gambia",
        "department": department, "announcement": head,
        "positions": int(pos.group(1)) if pos else None,
        "grade": int(sal.group(1)) if sal else None,
        "salary_min": amount, "salary_max": amount,
        "salary_currency": "GMD" if amount else None, "salary_period": "YEAR" if amount else None,
        "closes": iso(CLOSES.search(block)),
    }
    held = taken(rec)
    if held:
        rec["withheld_fields"] = held
        if withheld_a_contact(held):
            rec["contacts_withheld"] = True
    return rec


def cmd_jobs(a, today=None):
    o = Open(today or today_utc())
    code, page = fetch(PAGE)
    if code != 200:
        die(f"{PAGE}: HTTP {code}.")
    blocks = announcements(page)
    if not blocks:
        die(f"{PAGE}: no «{ANNOUNCEMENT}» on the page — the page changed, or nothing is open; not read as an empty board.",
            EXIT_PARTIAL)
    seen, emitted, bad = set(), 0, 0
    for head, block in blocks:
        rec = record(head, block)
        if rec is None:
            bad += 1
            continue
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        if not o.keep(rec["closes"]):
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(("" if emitted or not o.closed else "**0 open today** — the Commission's state, not a failure. ")
         + f"{len(blocks)} announcement(s) on the page; {emitted} emitted, {o.closed} set aside past their own closing date, "
         f"{o.undated} emitted without a readable one, {bad} without a readable «JOB TITLE». "
         f"**No total is stated**: the denominator is the announcements the page carries."
         + (f" 0 open today among the {o.closed} read." if o.closed and not emitted else ""))
    if not emitted and not o.closed:
        sys.exit(EXIT_BROKEN)
    if bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="The Gambia's civil-service vacancies from the Public Service Commission's page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every announcement on the vacancies page")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
