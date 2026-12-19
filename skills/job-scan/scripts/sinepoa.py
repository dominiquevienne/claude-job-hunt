#!/usr/bin/env python3
"""Sine Municipal de Porto Alegre — the municipal SINE posts of Porto Alegre (Prefeitura de Porto
Alegre, Brazil): the vacancies of THE WEEK'S sheet, the PDF the city attaches to its weekly notice.

  sinepoa.py jobs [--limit N]

THE LIST (#2483, found for #1833)

Found through the site's own pages, never guessed. The tag page «Sine Municipal»
(`/taxonomy/term/11489`) lists the city's notices, newest first. The weekly one («Sine Municipal
inicia a semana com cerca de 1,1 mil vagas de emprego») links two PDFs under
`/sites/default/files/usu_doc/noticias/YYYY/MM/DD/`: the week's list, `VAGAS 11_20 DEZ 2026.pdf`,
and the same week's list for people with disabilities, `…_PESSOAS COM DEFICIÊNCIA.pdf` (12 rows,
66 posts on 2026-12-19), read too when its name gives the SAME window. Its rows say
`reserved_for: "people with disabilities"`, and nothing more about the post than the general list
does. **The links are taken from the pages, never built.** The notices are tried in the tag page's
order, at most `NOTICES_TRIED`, until one links a week's sheet. A run makes four requests or a few
more: the tag page, a notice, the two PDFs. A notice that links no disabilities list for the window
is said in the run's note, not failed.

THE SHEET

One column of occupations and one column of post counts, and a closing line that is only a
number, the sheet's total: 84 rows and 1 064 posts on 2026-12-19, equal to that line. **The sum
of each sheet's rows is checked against its own line**, and a difference makes the run partial. An occupation too
long for its cell continues on the next line, about 10 points lower, with no count. It joins the
row just above it on the same page («Auxiliar de mecânico diesel (exceto de veículos» /
«automotores)»). A line with no count and no row within `JOIN_WITHIN` above it is stray, counted
and partial.

The PDF is decoded by the reader of `employmentgovsc.py`, through `sinebh.runs_by_page`.

WHAT A ROW DOES NOT CARRY

**No place, no salary, no employer, no experience, no education and no link of its own.** The
sheet is a list of occupations and counts, nothing else. So `location`, `employer` and `salary`
are null, and `url` is the sheet itself. The posts are handled by the Sine Municipal of Porto
Alegre, which is all `service` says: it is NOT the place of work.

WHAT IS OPEN

The file name gives the week: `VAGAS 11_20 DEZ 2026` is 11 to 20 December 2026. A row is
emitted while **today in Porto Alegre (UTC−3)** is not past the window's last day, never the
machine's day. The record says `"open_by": "weekly-sheet"`, `"window"`, and no `closes`. A PDF
whose name gives no window (a fair's list, a one-day drive) is passed over, and when no notice
tried links a week's sheet the run is partial. Past 7 days after the
window, the run is partial too: the city may have stopped publishing.

EACH VACANCY

`id` is a digest of the occupation alone, so the same occupation keeps its id from one week's
sheet to the next. A row repeated identically within one sheet gets a suffix «-2», «-3». On
2026-12-19 the rows carried 0 e-mails and 0 telephone numbers. A number would be withheld all
the same, and declared.

The rules (`prefeitura.poa.br/robots.txt`, 2026-12-19) are Drupal's default for `*`: they refuse
`/core/`, `/profiles/`, `/admin/`, `/search/`, `/user/…` and their `/index.php/` twins, and none of
the paths read here. No `Crawl-delay`: 2 s are ours. No terms are linked from the pages read
(`none-found`).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import hashlib
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import sinebh as _sheet   # the positioned-runs reader of the PDF, reused rather than written twice

HOST = "prefeitura.poa.br"
BASE = f"https://{HOST}"
TAG = f"{BASE}/taxonomy/term/11489"
NOTICE_LINK = re.compile(r'href="((?:https://(?:www\.)?prefeitura\.poa\.br)?/smidh/noticias/[^"#?]*vagas[^"#?]*)"', re.I)
SHEET_LINK = re.compile(r'href="((?:https://(?:www\.)?prefeitura\.poa\.br)?/sites/default/files/usu_doc/noticias/'
                        r'[^"]*?/(VAGAS[^"/]*?)\.pdf)"', re.I)
DISABILITY = re.compile(r"DEFICI", re.I)
MONTHS = {"JAN": 1, "FEV": 2, "MAR": 3, "ABR": 4, "MAI": 5, "JUN": 6,
          "JUL": 7, "AGO": 8, "SET": 9, "OUT": 10, "NOV": 11, "DEZ": 12}
# «VAGAS 11_20 DEZ 2026», and the month on both ends when the week straddles two
# («VAGAS 28 NOV_05 DEZ 2026»)
WINDOW = re.compile(r"VAGAS\s+(\d{1,2})(?:\s+([A-Z]{3}))?\s*[_-]\s*(\d{1,2})\s+([A-Z]{3})\s+(\d{4})", re.I)
COUNT = re.compile(r"\d{1,5}")
JOIN_WITHIN = 12.0           # points: a wrapped occupation sits about 10 below its row
NOTICES_TRIED = 4
STALE_DAYS = 7
# Porto Alegre is UTC−3 all year: Brazil abolished daylight saving in 2019 (Decree 9.772).
BRT = datetime.timezone(datetime.timedelta(hours=-3))
OPEN_BY = "weekly-sheet"
RESERVED = "people with disabilities"   # the second list of the same notice, «PESSOAS COM DEFICIÊNCIA»
SERVICE = "Sine Municipal de Porto Alegre"

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every vacancy
# emitted. **SCOPE: the rows of the ONE weekly sheet the newest notice links, while its window is
# open, and the same notice's disabilities list for the same window; each sum checked against its
# own sheet's closing total.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sinepoa] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "application/pdf" if binary else "text/html,application/xhtml+xml",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            body = r.read()
            return r.getcode(), (body if binary else decode_body(body, r.headers)[0])
    except urllib.error.HTTPError as e:
        return e.code, b"" if binary else ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def absolute(href):
    href = html_mod.unescape(href)
    return href if href.startswith("http") else BASE + href


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s or ""))


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def window(name):
    """«VAGAS 11_20 DEZ 2026» → ('2026-12-11', '2026-12-20'), or None when it cannot be read."""
    m = WINDOW.search(urllib.parse.unquote(name))
    if not m:
        return None
    d1, m1, d2, m2, year = m.groups()
    end_month = MONTHS.get(m2.upper())
    start_month = MONTHS.get(m1.upper()) if m1 else end_month
    if not end_month or not start_month:
        return None
    y1 = int(year) - 1 if start_month > end_month else int(year)   # «28 DEZ_05 JAN 2027»
    try:
        start = datetime.date(y1, start_month, int(d1))
        end = datetime.date(int(year), end_month, int(d2))
    except ValueError:
        return None
    if start > end:
        return None
    return start.isoformat(), end.isoformat()


def parse(pages):
    """[[(y, x, text, width)] per page] → (rows [(occupation, posts)], stated total or None, stray).

    A line is a row when its last run is a count and something stands before it; a line that is
    only a count is the closing total (the last one wins); a line with no count continues the row
    just above it on the same page, within JOIN_WITHIN, or is stray."""
    rows, total, stray = [], None, 0
    for runs in pages:
        lines = {}
        for y, x, t, _w in runs:
            lines.setdefault(round(y, 1), []).append((x, t))
        last = None                       # (y, row) of the latest row on this page
        for y in sorted(lines, reverse=True):
            cells = sorted(lines[y])
            texts = [t for _x, t in cells]
            if COUNT.fullmatch(texts[-1]):
                if len(texts) == 1:
                    total = int(texts[0])
                    last = None
                    continue
                row = [" ".join(texts[:-1]), int(texts[-1])]
                rows.append(row)
                last = (y, row)
            elif last is not None and 0 < last[0] - y <= JOIN_WITHIN:
                last[1][0] = f"{last[1][0]} {' '.join(texts)}"
                last = (y, last[1])
            else:
                stray += 1
    return [tuple(r) for r in rows], total, stray


def records(rows, sheet_url, win, reserved=None):
    """One record per row. A row of the disabilities list says so in `reserved_for`, and its id is
    drawn apart, so «Vigia» on both lists keeps two ids."""
    out, seen = [], {}
    for occ, posts in rows:
        key = occ if reserved is None else f"{RESERVED}\x1f{occ}"
        h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
        seen[h] = seen.get(h, 0) + 1
        rid = h if seen[h] == 1 else f"{h}-{seen[h]}"
        out.append(declare({
            "source": "sinepoa", "country": "BR",
            "ledger_id": f"sinepoa:{rid}", "id": rid, "url": sheet_url,
            "title": scrub(occ),
            "employer": None,
            "location": None,
            "salary": None,
            "service": SERVICE,
            "posts": posts,
            "reserved_for": reserved,
            "window": {"from": win[0], "to": win[1]},
            "open_by": OPEN_BY,
        }))
    return out


def local_today(now=None):
    """Porto Alegre's date, 'YYYY-MM-DD', for an aware `now` (default: this instant)."""
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(BRT).date().isoformat()


def find_sheet(get):
    """The tag page → the newest notices → the first week's sheet one of them links, and the
    same notice's disabilities list for the SAME window, when it has one.
    Returns (notice url, sheet url, file name, disabilities sheet url or None) or dies."""
    code, page = get(TAG)
    if code != 200:
        die(f"{TAG}: HTTP {code}")
    notices = list(dict.fromkeys(absolute(h) for h in NOTICE_LINK.findall(page)))
    if not notices:
        die(f"{TAG}: no notice linked — the page changed; a misreading, not an empty week.", EXIT_PARTIAL)
    for notice in notices[:NOTICES_TRIED]:
        code, body = get(notice)
        if code != 200:
            note(f"{notice}: HTTP {code}, next notice.")
            continue
        week, reserved = None, []
        for href, name in SHEET_LINK.findall(body):
            name = urllib.parse.unquote(name)
            if window(name) is None:      # a fair's or a one-day list, not a week's sheet
                note(f"{notice}: «{name}» names no week, next link.")
                continue
            if DISABILITY.search(name):
                reserved.append((absolute(href), name))
            elif week is None:
                week = (absolute(href), name)
        if week:
            pcd = next((u for u, n in reserved if window(n) == window(week[1])), None)
            return notice, week[0], week[1], pcd
    die(f"{TAG}: none of the {min(len(notices), NOTICES_TRIED)} newest notice(s) links a week's sheet "
        f"— a misreading, not an empty week.", EXIT_PARTIAL)


def read_sheet(get, url):
    """(rows, stated total or None, stray) of one sheet, or dies."""
    code, raw = get(url, binary=True)
    if code != 200 or not raw:
        die(f"{url}: HTTP {code}")
    rows, total, stray = parse(_sheet.runs_by_page(raw))
    if not rows:
        die(f"{url}: no row read — the sheet changed; a misreading.", EXIT_PARTIAL)
    return rows, total, stray


def cmd_jobs(a, get=fetch, today=None):
    today = today or local_today()
    notice, sheet, name, pcd = find_sheet(get)
    win = window(name)
    sheets = [(sheet, None, *read_sheet(get, sheet))]
    if pcd:
        sheets.append((pcd, RESERVED, *read_sheet(get, pcd)))
    recs, bad, parts = [], False, []
    for url, reserved, rows, total, stray in sheets:
        read = sum(p for _o, p in rows)
        recs += records(rows, url, win, reserved)
        bad = bad or total is None or read != total or bool(stray)
        parts.append(f"{'the disabilities list' if reserved else 'the general list'} {url}: {len(rows)} row(s), "
                     f"{read} post(s) read against {total if total is not None else 'no'} stated, "
                     f"{stray} stray line(s)")
    if not pcd:
        parts.append("no disabilities list for this window in the notice")
    open_ = today <= win[1]
    emitted = 0
    if open_:
        for r in recs:
            if a.limit and emitted >= a.limit:
                break
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    head = (f"{emitted} vacancy row(s) emitted" if open_
            else f"0 emitted: the newest sheet's window ended {win[1]}, before today ({today})")
    note(f"{head}. From {notice}, window {win[0]} to {win[1]}; " + "; ".join(parts)
         + ". A row carries no place, salary or employer.")
    stale = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(win[1])).days > STALE_DAYS
    if bad or stale:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Sine Municipal de Porto Alegre: the vacancies of the week's sheet.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the rows of the week's sheet the newest notice links, while its window is open")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
