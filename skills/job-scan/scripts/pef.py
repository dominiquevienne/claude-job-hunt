#!/usr/bin/env python3
"""Palestinian Employment Fund, البوابة الفلسطينية للتشغيل (`e.pef.ps`, Palestine): the job list `/ar/Jobs`, every
page its pager writes. **A small board: two entries on 2026-12-13, both published by the fund itself.**

  pef.py list

THE RULES (#1774): `/robots.txt` serves an HTML page, not rules — an absence of rules, open (#283). No terms of use were
found (2026-12-10: the footer links «عن المنصة», a text on the fund's mission). Nothing but the list and its pages is
asked; no advert page is opened.

THE ROUTE: the list is server-rendered. Each entry is a `div.job-block`: the link `/ar/Jobs/Details/<id>` and the title
in its `<h4>`, the publisher under it, then a list: the place when there is one, «تاريخ الاعلان» (posted), «نهاية
الاعلان» (closes), «عدد الشواغر» (vacancies: a number, or «غير محدد», unspecified), then the working time and the sector.
Dates are written `YYYY/MM/DD` with a right-to-left mark (U+200F) before each slash. The page's own script carries a
`job-block` template (`' + jobs[i].id + '`) for its sorting: scripts are removed before the blocks are read. The pager writes its last page under «الأخيرة»; every page
from 1 to it is read.

WHAT IS EMITTED: every entry whose closing date has not passed — what the board publishes, as it publishes it.
`vacancies` is the integer the entry states, or null when it says «غير محدد». **An entry stating 0 vacancies is still
emitted**, with `vacancies: 0`: on 2026-12-13 the Gaza entry of 2024 says 0 and closes 2026-12-31. A closed entry is
counted, not emitted.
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

from _decode import decode_body
from _open import kept_zero
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "e.pef.ps"
BASE = f"https://{HOST}"
LIST = BASE + "/ar/Jobs"
MAX_PAGES = 50   # a fence, not a sample: the pager said 1 on 2026-12-13

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "posted", "closes",
        "vacancies", "working_time", "sector")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[pef] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?PageNumber={n}"


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST or parts.path != "/ar/Jobs" or not (
            parts.query == "" or re.fullmatch(r"PageNumber=[1-9]\d{0,2}", parts.query)):
        die(f"{url}: not a page of the job list of {HOST} — this tool asks for nothing else, never sent")
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ar,en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    s = htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s.replace("\u200f", "").replace("\u200e", "")).strip()


def _date(s):
    m = re.search(r"(\d{4})\s*/\s*(\d{1,2})\s*/\s*(\d{1,2})", s or "")
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def entries(page):
    """One dict per `div.job-block`; None for a block that does not read, so it can be counted."""
    out = []
    page = re.sub(r"(?is)<script\b.*?</script>", "", page)   # the page's own JS template writes a job-block too
    starts = [m.start() for m in re.finditer(r'<div class="job-block\b', page)]
    for k, s in enumerate(starts):
        block = page[s:starts[k + 1] if k + 1 < len(starts) else len(page)]
        a = re.search(r'(?s)<h4[^>]*>\s*<a href="/ar/Jobs/Details/(\d+)">(.*?)</a>', block)
        employer = re.search(r'(?s)<div class="font-4[^"]*">(.*?)</div>', block)
        info = {}
        for li in re.findall(r"(?s)<li>(.*?)</li>", block.split('class="job-info"', 1)[-1].split("</ul>", 1)[0]):
            t = text(li)
            if "fa-location-dot" in li:
                info["location"] = t
            elif t.startswith("تاريخ الاعلان"):
                info["posted"] = _date(t)
            elif t.startswith("نهاية الاعلان"):
                info["closes"] = _date(t)
            elif t.startswith("عدد الشواغر"):
                v = t.split(":", 1)[-1].strip()
                info["vacancies"] = int(v) if v.isdigit() else None
                info["vacancies_read"] = v.isdigit() or v == "غير محدد"
        time_ = re.search(r'(?s)<li class="time">(.*?)</li>', block)
        sector = re.search(r'(?s)<li class="privacy">(.*?)</li>', block)
        if not (a and info.get("closes") and info.get("vacancies_read")):
            out.append(None)
            continue
        out.append({"id": a.group(1), "title": text(a.group(2)), "employer": text(employer.group(1)) if employer else None,
                    "location": info.get("location") or None, "posted": info.get("posted"), "closes": info["closes"],
                    "vacancies": info["vacancies"], "working_time": text(time_.group(1)) if time_ else None,
                    "sector": text(sector.group(1)) if sector else None})
    return out


def last_page(page):
    m = re.search(r'href="/ar/Jobs\?PageNumber=(\d+)">\s*الأخيرة\s*<', page)
    return int(m.group(1)) if m else None


def record(e):
    return {"source": "pef", "country": "PS", "ledger_id": f"pef:{e['id']}", "id": e["id"],
            "url": f"{BASE}/ar/Jobs/Details/{e['id']}", "title": e["title"], "employer": e["employer"],
            "location": e["location"], "posted": e["posted"].isoformat() if e["posted"] else None,
            "closes": e["closes"].isoformat(), "vacancies": e["vacancies"], "working_time": e["working_time"],
            "sector": e["sector"]}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    read = emitted = closed = unread = missed = zero = unstated = 0
    seen, last, n = set(), None, 1
    while True:
        url = page_url(n)
        code, page = get(url)
        found = entries(page) if code == 200 else []
        if code != 200 or (not found and 'id="jobsListCont"' not in page):
            if n == 1:
                die(f"{url}: HTTP {code}, no job list — the list did not read; this is not an empty board.", EXIT_PARTIAL)
            note(f"{url}: HTTP {code}, no job list — not read, named here")
            missed += 1
            break
        if n == 1:
            last = last_page(page)
            if last is None:
                note("the pager writes no last page («الأخيرة»): page 1 alone is read, and that is said.")
                last = 1
            elif last > MAX_PAGES:
                note(f"the pager says {last} pages; {MAX_PAGES} are read, the rest is named and not read.")
        unread += found.count(None)
        for e in found:
            if e is None or e["id"] in seen:
                continue
            seen.add(e["id"])
            read += 1
            if e["closes"] < today:
                closed += 1
                continue
            zero += e["vacancies"] == 0
            unstated += e["vacancies"] is None
            rec = record(e)
            print(json.dumps({k: rec[k] for k in KEEP}, ensure_ascii=False), flush=True)
            emitted += 1
        if n >= min(last, MAX_PAGES):
            break
        n += 1
    note(f"{n} list page(s) of {last} the pager writes; {read} entr(y/ies) read: **emitted {emitted}** (open on "
         f"{today.isoformat()}) · closed: {closed} · blocks that do not read: {unread} · pages not read: {missed}.")
    if emitted:
        note(f"vacancies as stated: {zero} entr(y/ies) say 0, {unstated} say «غير محدد» (unspecified); both are emitted "
             f"as the board publishes them.")
    if not emitted and read and not unread and not missed:
        note(kept_zero(read))
    if unread or missed or (last or 0) > MAX_PAGES:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Palestinian Employment Fund: the job list of e.pef.ps, every page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the job list and every page its pager writes; no advert page is opened")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
