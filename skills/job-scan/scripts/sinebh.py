#!/usr/bin/env python3
"""SINE BH — the municipal SINE posts of Belo Horizonte (Prefeitura de Belo Horizonte, Brazil):
the vacancies of THE DAY'S spreadsheet, the PDF the city links from its SINE page.

  sinebh.py jobs [--limit N]

THE LIST (#1845)

Found through the site's own navigation, never guessed:
`/` → «Oportunidades de Trabalho» → `/desenvolvimento/vagas-de-emprego-nos-postos-municipais-do-sine`.
That page links one PDF, «DIVULGAÇÃO - VAGAS DE EMPREGO – SINEs PBH», dated in its header
(«Data: 09/12/2026»). Its file name changes form over the months (`planilhas-de-vagas-06.07.2026`,
`…-17_07_2026`, `divulgacao-da-planilha-13_11_26`), so **it is taken from the page's link, never
built**. One run makes two requests: the page, then the PDF.

THE SHEET

There are four sections: COM EXPERIÊNCIA, COM EXPERIÊNCIA (EXCLUSIVA PCD), SEM EXPERIÊNCIA and
SEM EXPERIÊNCIA (EXCLUSIVA PCD). **Each states its «TOTAL DE VAGAS»**, and the posts read are
checked against it, section by section. A difference is a misreading, and the run is partial.
On 2026-12-09 that was 135 rows and 1 020 + 1 + 555 + 62 = 1 638 posts, all four equal.

The PDF (iLovePDF, a Type0 font with a `ToUnicode` CMap) is decoded by the reader of
`employmentgovsc.py`: its objects, streams, CMaps and runs with their x positions. Each run
goes to the column whose header centre is nearest. The headers are re-read at every table,
because the «SEM EXPERIÊNCIA» tables drop the experience column. A row is a line with a post
count. A line without one is a cell written on two lines: it joins the nearest row of its
section on its page, and the pieces are joined top to bottom.

WHAT IS OPEN

The sheet is the service's list **of the day**. Its footer says the vacancies «poderão sofrer
alterações ao longo do dia, portanto o encaminhamento não é garantido». A row is emitted only
when the sheet is dated **today or later — today in Belo Horizonte (UTC−3)**, never the
machine's day, and the record says so: `"open_by": "daily-sheet"`,
`"sheet_date"`, no `closes`. A sheet dated before today emits nothing. Past 7 days, the run is
partial: the city may have stopped publishing.

EACH VACANCY

The occupation, the place of work, the number of posts, the experience asked, the education
and the pay, as the sheet writes them, plus the section. The sheet has no per-vacancy id or
address: `url` is the sheet itself. `id` is a digest of the row's own cells, so the same
vacancy keeps its id from one day's sheet to the next. A row repeated identically within one
sheet gets a suffix «-2», «-3».

On 2026-12-09 the rows carried 0 e-mails and 0 telephone numbers. A number would be withheld
all the same, and declared.

The rules (`prefeitura.pbh.gov.br/robots.txt`, 2026-12-08) refuse only Drupal's `/core/`,
`/profiles/` and READMEs. No `Crawl-delay`: 2 s are ours.

**GO BH** (`gobh.pbh.gov.br`), the platform the same page points to, is NOT read: its API sends
a Bearer token from a Firebase authentication the page configures itself. That is the owner's
class, so it is not used (#1845).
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
import employmentgovsc as _pdf   # the ToUnicode PDF reader, reused rather than written twice

HOST = "prefeitura.pbh.gov.br"
BASE = f"https://{HOST}"
PAGE = f"{BASE}/desenvolvimento/vagas-de-emprego-nos-postos-municipais-do-sine"
SHEET_LINK = re.compile(r'href="((?:https://prefeitura\.pbh\.gov\.br)?/sites/default/files/[^"]*/trabalho-e-emprego/'
                        r'(?:divulgacao-da-planilha|planilhas?-de-vagas)[^"/]*\.pdf)"', re.I)
HEAD = {"OCUPAÇÃO": "occupation", "LOCAL": "place", "TRABALHO": "place", "Nº": "posts", "VAGAS": "posts",
        "EXPERIÊNCIA": "experience", "ESCOLARIDADE": "education", "REMUNERAÇÃO": "pay"}
SECTION = re.compile(r"^(COM|SEM)EXPERIÊNCIA(\(EXCLUSIVAPCD\))?$")   # compared with every space removed
TOTAL = re.compile(r"TOTAL DE VAGAS\s*:\s*(\d+)")
DATE = re.compile(r"Data:\s*(\d{2})/(\d{2})/(\d{4})")
JOIN_WITHIN = 12.0           # points: a cell's second line sits within this of its row's baseline
STALE_DAYS = 7
# «Today» is Belo Horizonte's day, not the machine's nor UTC's: the 09.12 sheet was served at
# 22:24Z on the 8th, evening there, and at 00:30Z on the 10th it is still the 9th there. Brazil
# abolished daylight saving in 2019 (Decree 9.772), so the city's clock is UTC−3 all year: a
# fixed offset, no tz database needed.
BRT = datetime.timezone(datetime.timedelta(hours=-3))
OPEN_BY = "daily-sheet"

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every vacancy
# emitted. **SCOPE: the rows of the ONE sheet the SINE page links, when that sheet is dated
# today or later; its four «TOTAL DE VAGAS» checked.** A sheet dated before today emits nothing.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sinebh] {msg}", file=sys.stderr)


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


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", s or ""))


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def runs_by_page(raw):
    """The PDF → [[(y, x, text, width)] per page], through employmentgovsc's ToUnicode reader."""
    objs = _pdf._objects(raw)
    cmaps = {}
    for num, body in objs.items():
        tu = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", body)
        if tu:
            d = _pdf._stream(objs.get(int(tu.group(1)), b""))
            if d:
                cmaps[num] = _pdf._cmap(d)
    metrics = _pdf._metrics(objs)
    out = []
    for _num, contents, fonts in _pdf._page_objects(objs):
        data = b"\n".join(d for d in (_pdf._stream(objs.get(c, b"")) for c in contents) if d)
        runs = _pdf._runs(data, cmaps, fonts, metrics) if data else []
        out.append([(y, x, t.strip(), w) for y, x, t, _size, w in runs if t.strip()])
    return out


def parse(pages):
    """[[(y, x, text, width)] per page] → (sheet date 'YYYY-MM-DD' or None, sections)."""
    date, sections, cols, in_header = None, [], None, False
    for runs in pages:
        lines = {}
        for y, x, t, w in runs:
            lines.setdefault(round(y, 1), []).append((x, x + w, t))
        pending, page_rows = [], []
        for y in sorted(lines, reverse=True):
            cells = sorted(lines[y])
            text = " ".join(t for _a, _b, t in cells)
            m = DATE.search(text)
            if m and date is None:
                try:
                    date = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
                except ValueError:
                    pass
            sm = SECTION.match(re.sub(r"\s+", "", text))
            if sm:
                sections.append({"name": sm.group(1) + " EXPERIÊNCIA" + (" (EXCLUSIVA PCD)" if sm.group(2) else ""),
                                 "rows": [], "total": None, "open": True})
                continue
            m = TOTAL.search(text)
            if m and sections:
                sections[-1]["total"], sections[-1]["open"] = int(m.group(1)), False
                continue
            heads = [(a, b, t) for a, b, t in cells if t.split()[0] in HEAD]
            if heads and len(heads) == len(cells):        # a header line: every run is a header word
                # the header is a BLOCK of consecutive lines («LOCAL DE / Nº DE», «OCUPAÇÃO …»,
                # «TRABALHO / VAGAS»); only its first line starts a new set of columns
                newc = {} if not in_header else dict(cols or {})
                for a, b, t in heads:
                    for word in t.split():
                        if word in HEAD:
                            newc.setdefault(HEAD[word], (a + b) / 2)
                cols, in_header = newc, True
                continue
            in_header = False
            if cols is None or not sections or not sections[-1]["open"]:
                continue
            row = {}
            for a, b, t in cells:
                c = min(cols, key=lambda k: abs(cols[k] - (a + b) / 2))
                row.setdefault(c, []).append((y, t))
            if "posts" in row and all(re.fullmatch(r"\d+", t) for _y, t in row["posts"]):
                r = [y, row]
                sections[-1]["rows"].append(r)
                page_rows.append((sections[-1], r))
            else:
                pending.append((sections[-1], y, row))
        for sec, y, row in pending:
            near = min((r for s2, r in page_rows if s2 is sec), key=lambda r: abs(r[0] - y), default=None)
            if near is not None and abs(near[0] - y) <= JOIN_WITHIN:
                for c, pieces in row.items():
                    near[1].setdefault(c, []).extend(pieces)
            else:
                sec.setdefault("stray", 0)
                sec["stray"] += 1
    return date, sections


def cell(row, key):
    """A cell's pieces joined top to bottom."""
    return " ".join(t for _y, t in sorted(row.get(key, []), key=lambda p: -p[0])).strip()


def records(date, sections, sheet_url):
    out, seen = [], {}
    for s in sections:
        for _y, row in s["rows"]:
            occ, place = cell(row, "occupation"), cell(row, "place")
            if not occ:
                out.append(None)
                continue
            fields = [s["name"], occ, place, cell(row, "experience"), cell(row, "education"), cell(row, "pay")]
            h = hashlib.sha1("\x1f".join(fields).encode("utf-8")).hexdigest()[:12]
            seen[h] = seen.get(h, 0) + 1
            rid = h if seen[h] == 1 else f"{h}-{seen[h]}"
            out.append(declare({
                "source": "sinebh", "country": "BR",
                "ledger_id": f"sinebh:{rid}", "id": rid, "url": sheet_url,
                "title": scrub(occ),
                "employer": None,
                "location": scrub(place) or None,
                "posts": int(cell(row, "posts")),
                "experience": scrub(cell(row, "experience")) or None,
                "education": scrub(cell(row, "education")) or None,
                "salary": scrub(cell(row, "pay")) or None,
                "section": s["name"],
                "sheet_date": date,
                "open_by": OPEN_BY,
            }))
    return out


def local_today(now=None):
    """Belo Horizonte's date, 'YYYY-MM-DD', for an aware `now` (default: this instant)."""
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(BRT).date().isoformat()


def cmd_jobs(a, get=fetch, today=None):
    today = today or local_today()
    code, page = get(PAGE)
    if code != 200:
        die(f"{PAGE}: HTTP {code}")
    links = SHEET_LINK.findall(page)
    if not links:
        die(f"{PAGE}: no spreadsheet link — the page changed; a misreading, not an empty day.", EXIT_PARTIAL)
    sheet = links[0] if links[0].startswith("http") else BASE + links[0]
    sheet = html_mod.unescape(sheet)
    code, raw = get(sheet, binary=True)
    if code != 200 or not raw:
        die(f"{sheet}: HTTP {code}")
    date, sections = parse(runs_by_page(raw))
    if date is None or not sections:
        die(f"{sheet}: no «Data:» or no section — the sheet changed; a misreading.", EXIT_PARTIAL)
    bad = [s for s in sections if s["total"] is None
           or sum(int(cell(r, "posts")) for _y, r in s["rows"]) != s["total"]]
    recs = records(date, sections, sheet)
    unreadable = sum(1 for r in recs if r is None)
    posts = sum(int(cell(r, "posts")) for s in sections for _y, r in s["rows"])
    stated = sum(s["total"] or 0 for s in sections)
    emitted = 0
    if date >= today:
        for r in recs:
            if r is None or (a.limit and emitted >= a.limit):
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    head = (f"{emitted} vacancy row(s) emitted" if date >= today
            else f"0 emitted: the page's sheet is dated {date}, before today ({today})")
    note(f"{head}. Sheet {sheet} dated {date}, open by the day's sheet (no deadline exists); "
         f"{len(sections)} section(s), {len(recs)} row(s), {posts} post(s) read against {stated} stated"
         + "".join(f"; «{s['name']}» read {sum(int(cell(r, 'posts')) for _y, r in s['rows'])} vs stated {s['total']}"
                   for s in bad)
         + f"; {unreadable} unreadable.")
    stale = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(date)).days > STALE_DAYS
    if bad or unreadable or stale:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="SINE BH (Belo Horizonte): the vacancies of the day's spreadsheet.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the rows of the sheet the SINE page links, when dated today or later")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
