#!/usr/bin/env python3
"""Supreme Court of Judicature (`supremecourt.gy`, Guyana): one employer's vacancies, aged by their files. Issue #2138.

  supremecourt_gy.py list [--max-age DAYS]

THE ROUTE: `/vacancies`, one table: the post, its PDF files and a status. No rules file (404), no terms of use linked
(2026-12-10). 2 s between requests is ours.

**The status says «Open» on every row, and nothing else is dated.** The closing date is inside a PDF. On 2026-12-10 the nine
rows were all «Open» and their advertisements had been put on the server between 16 April and 20 May 2026. So the age of the
file decides: the `Last-Modified` of each «Advertisement» file is asked with a HEAD request, which downloads nothing, and the
latest one stands for the posting date. A vacancy older than `--max-age` days (60) is set aside: that it is still open is not
established.

A vacancy whose files give no date is emitted and counted. The forms ask for a person's details: never opened.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import email.utils
import re
import urllib.error
import urllib.parse
import urllib.request

import _adverts
import _gated  # #1607: redirects follow only where the rules allow the target
from _open import Open, add_max_age, today_utc
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "supremecourt.gy"
LIST = f"https://{HOST}/vacancies"
TABLE = re.compile(r'<table class="views-table[^"]*"[^>]*>(.*?)</table>', re.S)
ROW = re.compile(r'<tr class="(?:odd|even)[^"]*">(.*?)</tr>', re.S)
CELL = r'<td class="views-field views-field-{}"[^>]*>(.*?)</td>'
TITLE, FILES, STATUS = (re.compile(CELL.format(n), re.S) for n in ("title", "field-vacancy-document", "field-vacancy-status"))
PDF = re.compile(r'href="(https://supremecourt\.gy/sites/default/files/[^"]+)"[^>]*>(.*?)</a>', re.S)

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

READER = _adverts.Reader("supremecourt_gy", HOST, own=2.0, lang="en")


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if not a["allowed"]:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_UNKNOWN if a["allowed"] is None else _adverts.EXIT_REFUSED)


def file_date(url):
    """The day the server says the file was last changed, or None. HEAD: the file itself is not asked."""
    gate(url)
    READER.pace.wait()
    req = urllib.request.Request(wire_url(url), method="HEAD", headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return email.utils.parsedate_to_datetime(r.headers.get("Last-Modified") or "").date()
    except (urllib.error.URLError, OSError, TypeError, ValueError) as e:
        READER.note(f"{url}: no date ({type(e).__name__})")
        return None


def vacancies(page):
    """(rows, rows not read), or None when the page does not hold the table."""
    table = TABLE.search(page or "")
    if not table:
        return None
    out, broken = [], 0
    for r in ROW.findall(table.group(1)):
        title, files, status = TITLE.search(r), FILES.search(r), STATUS.search(r)
        title = _adverts.text(title.group(1)) if title else ""
        if not title:
            broken += 1
            continue
        files = [(u, _adverts.text(n)) for u, n in PDF.findall(files.group(1) if files else "")]
        out.append({"id": re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"), "title": title,
                    "files": [u for u, n in files if "advertisement" in n.lower()],
                    "status": _adverts.text(status.group(1)).lower() if status else ""})
    return out, broken


def cmd_list(a, get=None, today=None, dated=None):
    get, dated, o = get or READER.get, dated or file_date, Open(today or today_utc(), max_age=a.max_age)
    code, page = get(LIST)
    got = vacancies(page) if code == 200 else None
    if not got or (not got[0] and got[1]):
        READER.die(f"{LIST}: HTTP {code}, {len(page)} characters, the table of vacancies was not read -- a misreading, not an empty page.",
                   _adverts.EXIT_PARTIAL)
    rows, broken = got
    said_closed = undated = 0
    for r in rows:
        shut = bool(r["status"]) and r["status"] != "open"
        said_closed += shut
        days = [] if shut else [d for d in map(dated, r["files"]) if d]
        undated += not shut and not days
        posted = max(days) if days else None
        if o.keep(None, posted, closed=shut):
            _adverts.emit({"source": READER.source, "country": "GY", "ledger_id": f"{READER.source}:{r['id']}", "id": r["id"],
                           "url": r["files"][0] if r["files"] else LIST, "title": r["title"], "employer": "Supreme Court of Judicature of Guyana",
                           "posted": posted.isoformat() if posted else None})
    READER.note(f"**{o.kept} emitted** from {len(rows)} vacancy(ies) in the table; {said_closed} whose status is not «Open»; {undated} whose "
                f"advertisement gives no date; {broken} row(s) not read. The posting date is the day the advertisement's file was put on the "
                "server; the closing date is inside the PDF, which is not opened. " + o.said())
    if broken:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Supreme Court of Judicature of Guyana: the vacancies, aged by the date of their files.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the table of vacancies, then the date of each advertisement's file")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
