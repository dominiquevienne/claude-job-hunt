#!/usr/bin/env python3
"""topjobs.lk (`www.topjobs.lk`) — Sri Lanka's leading job board, read on the two pages that list its adverts: the home page's «hot jobs» panel and the «All Vacancies» list, merged on the advert's code; **neither page holds them all, and nothing else is read**.

  topjobs.py list [--limit N]

THE RULES: `/robots.txt` answers 200 with the home page (1.2 MB of HTML) — no rule
written, read as an absence (#283, `certain: False`).

TWO PAGES, MEASURED 2026-12-08 18:44–18:50 UTC:
- `/` — the «hot jobs» panel, «3009 new hot jobs and 1000+ more jobs» stated; 3 009
  links, 3 008 distinct codes (`jc`), each a title and an employer (`<h5>`), nothing else.
- `/applicant/vacancybyfunctionalarea.jsp?FA=AV` — «All Vacancies», 905 numbered rows:
  code, title (`<h2>`), employer (`<h1>`), a free-text summary, opening and closing
  dates, place (towns from the site's picker: «Colombo 3», «Kandy, Kurunegala»).
- 646 codes on both, 2 362 on the home page only, 259 on the list only: the union is
  3 267. The `FA=<area>` pages are views of the same list, not read.

THE RECORD: id (`jc`), address — **the page's own advert link** (the panel's
`employer/JobAdvertismentServlet?…&pg=index.jsp`; for a list-only row, the link the list
itself writes in its row, `../employer/JobAdvertismentServlet?rid=…`), never opened —
title and employer (the list's when the row is there, else the panel's), and from the
list: opened, closes, place. `panels` says where the code was seen. **The summary
column is free text and never leaves**; titles and employers are scrubbed of e-mail
addresses and telephone numbers (none on the day) with ASCII boundaries — Sinhala and
Tamil letters are `\\w` in Python. Requests go through `_gated` (#1607); three seconds
between the two.

THE WITNESS: the panel's own figure («3009 new hot jobs») against the codes it lists —
printed; the «1000+ more» is not a number and is compared with nothing.

Measured for #1813, 2026-12-08 18:43–19:00 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.topjobs.lk"
BASE = "https://www.topjobs.lk/"
HOME = BASE
LIST = BASE + "applicant/vacancybyfunctionalarea.jsp?FA=AV"
PANEL_ITEM = re.compile(r"openSizeWindow\('(employer/JobAdvertismentServlet\?ac=[^&']+&ec=[^&']+&jc=(\d+)&pg=index\.jsp)'"
                        r"[^>]*>(.*?)<h5>(.*?)</h5>", re.S)
PANEL_COUNT = re.compile(r"Hot Jobs:\s*(\d[\d,]*)\s*new hot jobs")
ROW = re.compile(r'<tr id="tr\d+".*?</tr>', re.S)
ROW_JC = re.compile(r'<span id="hdnJC\d+" hidden>(\d+)</span>')
ROW_LINK = re.compile(r"openSizeWindow\('(\.\./employer/JobAdvertismentServlet\?rid=\d+&ac=[^&']+&jc=(\d+)&ec=[^&']+&pg=[^']+)'")
ROW_TITLE = re.compile(r"<h2><span>(.*?)</span></h2>", re.S)
ROW_EMPLOYER = re.compile(r"<h1>(.*?)</h1>", re.S)
TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)  # no `/` in the body; no not_after (cd, 08.12: it re-opened «王先生-0912…»)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the records of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[topjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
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


def day(s):
    try:
        return datetime.datetime.strptime(s, "%a %b %d %Y").date().isoformat()
    except (TypeError, ValueError):
        return None


def panel(body):
    """(stated figure or None, {jc: (link, title, employer)}) from the home page's hot-jobs panel."""
    out = {}
    for m in PANEL_ITEM.finditer(body or ""):
        out.setdefault(m.group(2), (BASE + m.group(1), text(m.group(3)), text(m.group(4))))
    c = PANEL_COUNT.search(body or "")
    return (int(c.group(1).replace(",", "")) if c else None), out


def listing(body):
    """{jc: dict} from the «All Vacancies» rows — the summary column is never kept."""
    out = {}
    for raw in ROW.findall(body or ""):
        jc = ROW_JC.search(raw)
        if not jc or jc.group(1) in out:
            continue
        link = ROW_LINK.search(raw)
        visible = COMMENT.sub("", raw)
        cells = [text(c) for c in TD.findall(visible)]
        t, e = ROW_TITLE.search(visible), ROW_EMPLOYER.search(visible)
        out[jc.group(1)] = {
            "url": urllib.parse.urljoin(LIST, link.group(1)) if link else None,
            "title": text(t.group(1)) if t else None,
            "employer": text(e.group(1)) if e else None,
            "opened": day(cells[4]) if len(cells) == 7 else None,
            "closes": day(cells[5]) if len(cells) == 7 else None,
            "place": cells[6] if len(cells) == 7 else None,
        }
    return out


def record(jc, hot, row):
    title = (row or {}).get("title") or (hot[1] if hot else None)
    employer = (row or {}).get("employer") or (hot[2] if hot else None)
    title, took = scrub(title)
    employer, took2 = scrub(employer)
    took = sorted(set(took + took2))
    r = {
        "source": "topjobs", "country": "LK", "ledger_id": f"topjobs:{jc}", "id": jc,
        "url": (hot[0] if hot else None) or (row or {}).get("url"),
        "title": title, "employer": employer,
        "opened": (row or {}).get("opened"), "closes": (row or {}).get("closes"), "place": (row or {}).get("place"),
        "panels": [p for p, v in (("hot", hot), ("all", row)) if v],
    }
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = get(HOME)
    if code != 200:
        die(f"{HOME}: HTTP {code}")
    stated, hot = panel(body)
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}", EXIT_PARTIAL if hot else EXIT_BROKEN)
    rows = listing(body)
    if not hot and not rows and "job-link" not in body and "hdnJC" not in body:
        die("both pages answered 200 with no advert — the site changed shape.", EXIT_PARTIAL)
    codes = list(dict.fromkeys(list(rows) + list(hot)))
    kept = [record(jc, hot.get(jc), rows.get(jc)) for jc in codes]
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    both = len(set(hot) & set(rows))
    note(f"**{len(kept)} distinct advert(s) emitted** — the hot-jobs panel {len(hot)}, «All Vacancies» {len(rows)}, "
         f"{both} on both" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is not None:
        note(f"the panel states «{stated} new hot jobs» against the {len(hot)} codes it lists; "
             "its «1000+ more» is not a number — compared with nothing.")
    else:
        note("the panel stated no figure" + ("; a zero here has no witness." if not kept else "."))   # #2366


def main():
    p = argparse.ArgumentParser(description="topjobs.lk (Sri Lanka) — the hot-jobs panel and «All Vacancies», merged; no advert page, no summary text.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every advert the two pages list")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
