#!/usr/bin/env python3
"""Ajira — the Public Service Recruitment Secretariat of Tanzania (`www.ajira.go.tz`, #1880):
the vacancy notices of its archive, each a PDF, emitted while the deadline the notice states
is today or later in Tanzania.

  ajira.py jobs [--limit N]

THE LIST

The site is a Nuxt application. Its `/archive` page calls, through the client's `apiBase`
(`/api/v1`), `GET /archive?page=N&limit=10&category=vacancies` — read in its chunk, `limit` 10
as the page sets it. **The client sends `Authorization` only when someone is signed in**: an
anonymous visitor's call carries no header taken from the bundle, and neither does ours. The
answer states `total_items` (1 566 on 2026-12-09) and `total_pages`; each item has `id`,
`title`, `published_at` and a `download_token`, newest first.

THE NOTICE

Each item is a PDF, fetched at `/api/v1/vacancies/attachment/token/<download_token>/download`,
the address the page builds (`f(category, token, "download")`). Its text is read with
`employmentgovsc`'s ToUnicode reader. **The deadline is written in the notice**, in Swahili or
in English, and its forms were measured on the 50 newest notices (2026-12-09):

  «Mwisho wa kutuma maombi ya kazi ni tarehe 18 Desemba, 2026»
  «Mwisho wa kutuma maombi ya kazi ni tarehe 20/09/2026»
  «Deadline for application is 14th December, 2026»
  «Mwisho wakutuma maombi ya kazi nitarehe26 Novemb a,202 6»   (runs split mid-word)

so the date is read after the cue with every space removed. 47 of 50 read one date each; two
PDFs had no text layer; one said «two weeks from the date of advertisement». **A notice whose
deadline cannot be read is counted and NAMED, never emitted as open.**

OPEN, AND HOW FAR BACK

A notice is emitted when its deadline is today or later **in Tanzania** (EAT, UTC+3 all year:
a fixed offset, no tz database). Publication to deadline was 7 to 17 days on those 47 notices,
13 in most. **The walk stops at the first notice published more than WINDOW_DAYS (60) before
today**: past that, a notice is closed by every gap measured, and its PDF is not fetched.
The run says how many archive pages and notices it read against `total_items`.

THE UNIT

One notice is one record: «TANGAZO LA NAFASI ZA KAZI <EMPLOYER>». A notice can list several
positions; they are not split. The record carries the notice's title, its employer (the
title's rest), its publication date and its deadline — **no text of the notice body**, so no
address, e-mail or telephone of the notice is ever carried. Title and employer still pass the
shared scrub, and a marker is declared (#1321).

RULES

`/robots.txt` answers 200 with the application's HTML, not a rules file: `allowed()` reads an
absence of rules (`certain: False`, #283). No `Crawl-delay`: our 2 s.

Exit: 2 broken (the archive does not answer, or its shape changed), 6 partial (a notice PDF
failed or could not be parsed), 7 refused by the rules, 8 rules indeterminate.
"""
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import employmentgovsc as _pdf   # the ToUnicode PDF reader, reused rather than written twice

HOST = "www.ajira.go.tz"
BASE = f"https://{HOST}"
API = f"{BASE}/api/v1"
PER_PAGE = 10                # as the archive page asks
WINDOW_DAYS = 60             # publication → deadline: 7 to 17 days on 47 notices (2026-12-09)
EAT = datetime.timezone(datetime.timedelta(hours=3))
OPEN_BY = "deadline"

MONTHS = {"jan": 1, "feb": 2, "mac": 3, "mar": 3, "apr": 4, "mei": 5, "may": 5, "jun": 6, "jul": 7,
          "ago": 8, "aug": 8, "sep": 9, "okt": 10, "oct": 10, "nov": 11, "des": 12, "dec": 12}
CUE = re.compile(r"(?i)mwisho\s*wa\s*(?:ku\s*tuma|kupokea)?|deadline\s+for\s+(?:submitting\s+)?applications?")
# read with every space removed: «tarehe26Novemba,2026», «is14thDecember,2026», «tarehe20/09/2026».
# The cue's own words carry no digit, so the first date form in the next 60 characters is it.
NAMED = re.compile(r"(\d{1,2})(?:st|nd|rd|th)?([A-Za-z]{3,10})\.?,?(\d{4})")
NUMERIC = re.compile(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})")
NOTICE = re.compile(r"(?i)^TANGAZO\s+LA\s+NAFASI\s+(?:ZA|YA)\s+(?:KAZI|KUJITOLEA|KUHAMIA)(?:\s+ZA\s+(?:KAZI|MKATABA))?\s+")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every notice
# emitted. **SCOPE: the notices published in the last WINDOW_DAYS whose stated deadline is today
# or later in Tanzania; the archive's `total_items` stated beside what was read.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ajira] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url, binary=False):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/pdf" if binary else "application/json",
        "Accept-Language": "sw,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            body = r.read()
            return r.getcode(), (body if binary else decode_body(body, r.headers)[0])
    except urllib.error.HTTPError as e:
        return e.code, b"" if binary else ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s or ""))


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def deadlines(text):
    """Every date the notice states after a deadline cue, as `datetime.date`."""
    out = []
    for m in CUE.finditer(text):
        tail = re.sub(r"\s+", "", text[m.end():m.end() + 90])[:60]
        a, b = NAMED.search(tail), NUMERIC.search(tail)
        if a and b:
            a, b = (a, None) if a.start() <= b.start() else (None, b)
        try:
            if a and a.group(2)[:3].lower() in MONTHS:
                out.append(datetime.date(int(a.group(3)), MONTHS[a.group(2)[:3].lower()], int(a.group(1))))
            elif b:
                out.append(datetime.date(int(b.group(3)), int(b.group(2)), int(b.group(1))))
        except ValueError:
            pass
    return out


def notice_text(raw):
    """The PDF's text, its lines joined; '' when it has no text layer."""
    return " ".join(line for page in _pdf.pdf_lines(raw) for _x, _y, line in page)


def employer_of(title):
    rest = NOTICE.sub("", title)
    return rest if rest != title else None


def record(item, url, closes):
    title = re.sub(r"\s+", " ", item.get("title") or "").strip()
    return declare({
        "source": "ajira", "country": "TZ",
        "ledger_id": f"ajira:{item['id']}", "id": item["id"], "url": url,
        "title": scrub(title),
        "employer": scrub(employer_of(title)) or None,
        "location": None,
        "published": (item.get("published_at") or "")[:10] or None,
        "closes": closes,
        "open_by": OPEN_BY,
    })


def tanzania_today(now=None):
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(EAT).date().isoformat()


def cmd_jobs(a, get=fetch, today=None):
    today = today or tanzania_today()
    oldest = (datetime.date.fromisoformat(today) - datetime.timedelta(days=WINDOW_DAYS)).isoformat()
    emitted, read, pages, stated, total_pages = 0, 0, 0, None, None
    past, no_text, no_deadline, failed = 0, [], [], []
    page, done = 1, False
    while not done:
        url = f"{API}/archive?page={page}&limit={PER_PAGE}&category=vacancies"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        try:
            data = json.loads(body)["data"]
            items, total_pages = data["items"], int(data["total_pages"])
            stated = int(data["total_items"]) if stated is None else stated
        except (ValueError, KeyError, TypeError):
            die(f"{url}: not the archive's JSON — its shape changed; a misreading, not an empty list.")
        pages += 1
        for it in items:
            published = (it.get("published_at") or "")[:10]
            if published < oldest:
                done = True
                break
            read += 1
            label = re.sub(r"\s+", " ", it.get("title") or "").strip()
            tok = it.get("download_token")
            if not tok:
                no_text.append(label)
                continue
            pdf = f"{API}/{it.get('category') or 'vacancies'}/attachment/token/{tok}/download"
            code, raw = get(pdf, binary=True)
            if code != 200 or not raw:
                failed.append((label[:60], code))
                continue
            try:
                text = notice_text(raw)
            except Exception as e:    # a document the reader cannot parse is counted, not fatal
                failed.append((label[:60], type(e).__name__))
                continue
            if not text.strip():
                no_text.append(label)
                continue
            found = deadlines(text)
            if not found:
                no_deadline.append(label)
                continue
            closes = max(found).isoformat()
            if closes < today:
                past += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(record(it, pdf, closes), ensure_ascii=False))
            emitted += 1
        if page >= total_pages or not items:
            done = True
        page += 1
    note(f"{emitted} notice(s) emitted, open by the deadline each states (today in Tanzania: {today}). "
         f"{read} notice(s) published since {oldest} read, on {pages} archive page(s) of «{stated}» "
         f"(the walk stops at the first notice older than {WINDOW_DAYS} days); {past} past their deadline"
         + (f"; {len(no_deadline)} with no deadline we could read, NOT emitted: {no_deadline}" if no_deadline else "")
         + (f"; {len(no_text)} PDF(s) with no text layer, NOT emitted: {no_text}" if no_text else "")
         + (f"; failed: {failed}" if failed else "") + ".")
    if failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Ajira (Tanzania): the vacancy notices open by their own deadline.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the notices of the last 60 days whose stated deadline is today or later")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
