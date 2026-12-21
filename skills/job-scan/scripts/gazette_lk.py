#!/usr/bin/env python3
"""Sri Lanka Gazette, «Posts - Vacant» (`documents.gov.lk`): the public service's vacancy notices, published each
Friday in Part I, Section II (A) of the Gazette of the Democratic Socialist Republic of Sri Lanka. Issue #2654.

  gazette_lk.py list [--query "officer"] [--issues 4] [--limit N]

THE ROUTE, three steps, all on the Department of Government Printing's own site:
1. `/web/gazettes` carries the newest issue dates in its page (`"initialData":{"dates":[…]}`, ten of them).
2. `/web/Gazette?date=YYYY-MM-DD` carries that issue's files (`partContentArray`): the entry of Part 1, section 2
   («SECTION (IIA) – ADVERTISING»), in ENGLISH, as a PDF, names an `uploadedFile`. An issue whose English section
   is not online yet (often the case for a week or two) is said and passed over.
3. `/api/content-file-proxy?file=/<uploadedFile>` serves the PDF, read in memory with the shared reader
   (`employmentgovsc`), the page cut into its two columns.

A NOTICE is what stands between «Posts – Vacant» and «Examinations, Results of Examinations»: a heading in
capitals (the ministry or department), then the post's title, up to the notice's first paragraph. Its closing
date is the first «on or before DD.MM.YYYY» or «closing date … DD.MM.YYYY» of its text. A notice whose closing
date has passed (Colombo time) is set aside; one without is kept, dated by its issue.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import urllib.error
import urllib.parse
import urllib.request

import _adverts
import _gated  # #1607: redirects follow only where the rules allow the target
import employmentgovsc as _pdf   # the shared PDF reader
from _adverts import text
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "documents.gov.lk"
SOURCE = "gazette-lk"
DATES = f"https://{HOST}/web/gazettes"
ISSUE = f"https://{HOST}/web/Gazette?date="
FILES = f"https://{HOST}/api/content-file-proxy?file="
ISSUES = 4
MID = 297.5                      # the A4 page's middle, between the two columns
COLOMBO = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
DATE_LIST = re.compile(r'"initialData":\{"dates":\[((?:"\d{4}-\d{2}-\d{2}T[\d:.]+Z",?){1,50})\]')
ENTRY = re.compile(r'\{"partNo":1,"sectionId":2,"section":"[^"]{0,80}","language":"ENGLISH",'
                   r'"uploadedFile":"(gazette-content/[^"]{1,200}\.pdf)","uploadedFileFormat":"PDF"\}')
VACANT = re.compile(r"^Posts\s*[–-]\s*Vacant$")
END = re.compile(r"^Examinations, Results of Examinations")
HEADING = re.compile(r"^[A-Z][A-Z ,.&'()/\-–]{7,}$")
FIRST_PARAGRAPH = re.compile(r"^(?:APPLICATIONS\b|Applications are|0?1\s*\.|I\.\s)")
CLOSING = re.compile(r"(?:on or before|closing date[^.]{0,60}?)\s*(\d{1,2})\.(\d{1,2})\.(\d{4})")
NOISE = re.compile(r"^\d{3,5}$|^I\s*fldgi\s*I|^PART I : SEC\. \(IIA\)")   # page numbers and running heads

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-LK")


def gate(url):
    """The guard before every request, the pages and the PDF alike: the rules, then this host only."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_UNKNOWN)
    if not a["allowed"]:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        READER.die(f"{url}: not {HOST} -- never sent", _adverts.EXIT_REFUSED)
    return a


READER.gate = gate              # the reader's GET passes here too


def fetch_pdf(url):
    """(HTTP code, bytes), through the reader's guard and pace; a transport failure is code 0."""
    gate(url)
    READER.pace.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": READER.lang})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except (urllib.error.URLError, OSError, EOFError) as e:
        READER.note(f"{url}: {type(e).__name__}: {e}")
        return 0, b""


def unescape(page):
    return (page or "").replace('\\"', '"')


def dates(page):
    m = DATE_LIST.search(unescape(page))
    return re.findall(r"(\d{4}-\d{2}-\d{2})T", m.group(1)) if m else []


def english_section(page):
    m = ENTRY.search(unescape(page))
    return m.group(1) if m else None


def file_url(uploaded):
    return FILES + urllib.parse.quote("/" + uploaded, safe="/()")


def lines_of(raw):
    """The PDF → its lines in reading order: each page's left column, then its right one."""
    objs = _pdf._objects(raw)
    cmaps = {}
    for num, body in objs.items():
        tu = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", body)
        d = _pdf._stream(objs.get(int(tu.group(1)), b"")) if tu else None
        if d:
            cmaps[num] = _pdf._cmap(d)
    metrics, out = _pdf._metrics(objs), []
    for _num, contents, fonts in _pdf._page_objects(objs):
        data = b"\n".join(d for d in (_pdf._stream(objs.get(c, b"")) for c in contents) if d)
        rows = {}
        for y, x, t, size, w in _pdf._runs(data, cmaps, fonts, metrics) if data else []:
            rows.setdefault((0 if x < MID else 1, -y), []).append((x, t, w, size))
        for key in sorted(rows):
            line, pen = "", None
            for x, t, w, size in sorted(rows[key]):
                if pen is not None and x - pen > size / 6.0 and not line.endswith(" ") and not t.startswith(" "):
                    line += " "
                line, pen = line + t, x + w
            line = " ".join(line.split())
            if line and not NOISE.search(line):
                out.append(line)
    return out


def closing(words):
    m = CLOSING.search(words)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def notices(lines):
    """`[(heading, title, closes)]` of the «Posts – Vacant» section; `None` when the section is not found.

    The cover's index names the section too, so the section is the LAST «Posts – Vacant» before its end."""
    starts = [i for i, l in enumerate(lines) if VACANT.match(l)]
    if not starts:
        return None
    start = starts[-1]
    end = next((i for i in range(start + 1, len(lines)) if END.match(lines[i])), len(lines))
    body, out, cur = lines[start + 1:end], [], None
    for line in body:
        if HEADING.match(line) and (cur is None or cur["open"] is False):
            cur = {"heading": line, "title": [], "text": [], "open": True}
            out.append(cur)
            continue
        if cur is None:
            continue
        if cur["open"] and (FIRST_PARAGRAPH.match(line) or len(cur["title"]) >= 4):
            cur["open"] = False
        if cur["open"]:
            cur["title"].append(line)
        cur["text"].append(line)
    return [(n["heading"], " ".join(n["title"]), closing(" ".join(n["text"]))) for n in out]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:80]


def cmd_list(a, get=None, fetch=None, today=None):
    get, fetch = get or READER.get, fetch or fetch_pdf
    today = today or datetime.datetime.now(COLOMBO).date()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, page = get(DATES)
    issues = dates(page) if code == 200 else []
    if not issues:
        READER.die(f"{DATES}: HTTP {code}, no issue date read -- a misreading, not an empty board.")
    n = dict.fromkeys(("issues", "absent", "broken", "notices", "closed", "repeated", "asked", "emitted"), 0)
    seen = set()
    for issue in issues[:a.issues]:
        code, page = get(ISSUE + issue)
        uploaded = english_section(page) if code == 200 else None
        if code != 200:
            n["broken"] += 1
            READER.note(f"issue {issue}: HTTP {code}.")
            continue
        if uploaded is None:
            n["absent"] += 1
            READER.note(f"issue {issue}: no English Section II (A) online.")
            continue
        url = file_url(uploaded)
        code, raw = fetch(url)
        found = notices(lines_of(raw)) if code == 200 and raw.startswith(b"%PDF") else None
        if found is None:
            n["broken"] += 1
            READER.note(f"issue {issue}: HTTP {code}, no «Posts – Vacant» section read in the PDF.")
            continue
        n["issues"] += 1
        for k, (heading, title, closes) in enumerate(found, 1):
            n["notices"] += 1
            title = text(title) or text(heading.title())
            ident = f"{issue}-{slug(heading)}-{slug(title)[:40]}"
            if ident in seen:
                n["repeated"] += 1
                continue
            seen.add(ident)
            if closes is not None and closes < today:
                n["closed"] += 1
                continue
            employer = text(heading)
            if not _adverts.wanted(f"{title} {employer}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit({"source": SOURCE, "country": "LK", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
                           "url": url, "title": title, "employer": employer, "posted": issue,
                           "closes": closes.isoformat() if closes else None})
    READER.note(f"{n['issues']} issue(s) read of the {min(a.issues, len(issues))} newest, {n['absent']} without "
                f"their English section yet; {n['notices']} notice(s), {n['closed']} past their closing date, "
                f"{n['repeated']} met twice" + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} issue(s) that do not read; **{n['emitted']} notice(s) emitted**.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Sri Lanka Gazette (documents.gov.lk), Part I Section II (A), «Posts - "
                                            "Vacant»: the public service's vacancy notices.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the notices still open")
    s.add_argument("--query", action="append", default=[],
                   help="emit only notices whose title or ministry carries these words; may be repeated")
    s.add_argument("--issues", type=int, default=ISSUES, help=f"read at most the N newest issues ({ISSUES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
