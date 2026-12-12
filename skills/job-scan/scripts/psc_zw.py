#!/usr/bin/env python3
"""PSC e-recruitment (`erecruitment.psc.gov.zw`, Zimbabwe) — the Public Service Commission's own
vacancy list, its root page, then each vacancy's page for its full deadline.

  psc_zw.py list [--limit N]

THE ROUTE (#2031): a bare GET of `/`. The list is rendered on the server and counts itself,
«Showing 1 - 5 of 5» (2026-12-10). The search form, the CSRF token the page carries for its forms,
`/login`, `/register` and «Sign in to Apply» are never used. If the list ever writes a next page
(`?page=N`), it is followed; on 2026-12-10 it wrote none.

THE DEADLINE: a card says «Closes Jan 13», with no year. So each vacancy `/jobs/<id>` is opened
once: it writes «Application Deadline January 13, 2027», the Ref and the «Vacancy No». A vacancy
past its deadline is counted, never emitted; one closing today is open. If the card and the page
name two different days, the run says so and the page is kept.

«GOVERNMENT EMPLOYEES ONLY» is a FIELD, `internal_only: true`, never a filter (pilot's ruling):
such a post is open only to current government employees, checked by their EC Number. The user
decides.

Old vacancy pages stay readable (`/jobs/197`, closed in August 2026). Only what the list shows is
read. The vacancy's text is counted (`description_chars`), never copied.

THE RULES (2026-12-10): `robots.txt` is `User-agent: *` with an empty `Disallow:`. 2 s between
requests are ours.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "erecruitment.psc.gov.zw"
BASE = f"https://{HOST}"
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
SHOWING = re.compile(r"Showing\s+(\d+)\s*-\s*(\d+)\s+of\s+(\d+)")
LINK = re.compile(r'<a href="https://erecruitment\.psc\.gov\.zw/jobs/(\d+)"')
INTERNAL = "government employees only"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "reference", "vacancy_no",
        "contract", "internal_only", "closes", "description_chars")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[psc-zw] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    s = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", s or "")
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def a_date(s):
    """«January 13, 2027», or None."""
    m = re.fullmatch(r"([A-Za-z]{3})[a-z]*\s+(\d{1,2}),\s*(\d{4})", (s or "").strip())
    if not m or m.group(1).lower() not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2)))
    except ValueError:
        return None


def cards(page):
    """[(id, internal_only, the day the card writes or None)], in the list's order."""
    out = []
    for block in page.split('<div class="group relative ')[1:]:
        m = LINK.search(block)
        if not m:
            continue
        t = text(block)
        c = re.search(r"Closes\s+([A-Z][a-z]{2})\w*\s+(\d{1,2})\b", t)
        out.append((m.group(1), INTERNAL in t.lower(), (MONTHS.get(c.group(1).lower()), int(c.group(2))) if c else None))
    return out


def read_vacancy(page):
    """The vacancy page's own fields, or None when it carries no title."""
    h = re.search(r"(?s)<h1\b[^>]*>(.*?)</h1>(.*?)Application Deadline\s*</span>\s*<span[^>]*>(.*?)</span>", page)
    if not h:
        h = re.search(r"(?s)<h1\b[^>]*>(.*?)</h1>(.*?)<!-- Action Bar -->()", page)
    if not h or not text(h.group(1)):
        return None
    tags = [text(x) for x in re.findall(r'(?s)<div class="inline-flex items-center px-3 py-1 rounded-full[^>]*>(.*?)</div>',
                                        page[:h.start()])]
    lines = [text(x) for x in re.findall(r"(?s)<div class=\"mt-[24] [^>]*>(.*?)</div>", h.group(2))]

    def tagged(label):
        return next((t.split(":", 1)[1].strip() or None for t in tags if t.startswith(label + ":")), None)

    body = re.search(r"(?s)Role Overview(.*?)</main>", page) or re.search(r"(?s)Role Overview(.*)", page)
    return {"title": text(h.group(1)), "employer": lines[0] if lines else None,
            "location": lines[1] if len(lines) > 1 else None,
            "reference": tagged("Ref"), "vacancy_no": tagged("Vacancy No"),
            "contract": next((t for t in tags if ":" not in t and INTERNAL not in t.lower()), None),
            "internal_only": any(INTERNAL in t.lower() for t in tags),
            "deadline_as_written": text(h.group(3)) or None,
            "description_chars": len(text(body.group(1))) if body else 0}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()   # Harare, UTC+2
    listed, stated, page_no, unread = [], None, 1, []
    while True:
        url = BASE + "/" if page_no == 1 else f"{BASE}/?page={page_no}"
        code, page = get(url)
        m = SHOWING.search(text(page)) if code == 200 else None
        got = cards(page) if code == 200 else []
        if page_no == 1:
            if code != 200:
                die(f"{url}: HTTP {code}.")
            stated = int(m.group(3)) if m else None
            if not got:
                if stated == 0 or re.search(r"(?i)no (?:vacancies|jobs|opportunities)", text(page)):
                    note("0 vacancy listed. " + stated_zero("the list states 0" if stated == 0 else "the page says it has no vacancy"))   # #2366
                    return
                die(f"{url}: no vacancy card{f' while the list states {stated}' if stated else ''} — the page changed; "
                    "a misreading, not an empty list.", EXIT_PARTIAL)
        elif not got:
            unread.append(url)
            break
        known = {i for i, _, _ in listed}
        new = [c for c in got if c[0] not in known]
        listed += new
        if not new or not re.search(rf'href="[^"]*[?&](?:amp;)?page={page_no + 1}\b', page):
            break
        page_no += 1
    emitted, closed, internal, undated, differ = 0, 0, 0, 0, []
    for ident, card_internal, card_day in listed:
        url = f"{BASE}/jobs/{ident}"
        code, page = get(url)
        v = read_vacancy(page) if code == 200 else None
        if v is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, no vacancy read — not read, named here")
            continue
        closes = a_date(v["deadline_as_written"])
        if v["deadline_as_written"] and closes is None:
            note(f"{url}: the deadline «{v['deadline_as_written']}» does not read — `closes` left null")
        if closes and card_day and card_day != (closes.month, closes.day):
            differ.append(ident)
        if closes and closes < today:
            closed += 1
            continue
        undated += closes is None
        if a.limit and emitted >= a.limit:
            continue
        only = v["internal_only"] or card_internal
        internal += only
        rec = {"source": "psc-zw", "country": "ZW" if (v["location"] or "").endswith("Zimbabwe") else None,
               "ledger_id": f"psc-zw:{ident}", "id": ident, "url": url, **v, "internal_only": only,
               "closes": closes.isoformat() if closes else None}
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    agree = ("no «Showing … of N» this run" if stated is None else
             f"the list states {stated} — " + ("equal" if stated == len(listed) else f"{abs(stated - len(listed))} apart"))
    note(f"{page_no} list page(s), {len(listed)} vacancy(ies) listed, {agree}; **emitted {emitted}**, of them {internal} "
         f"«Government Employees Only» (`internal_only`, a field and not a filter); {closed} past their deadline, not emitted; "
         f"{undated} without a readable deadline (emitted, `closes` null); {len(unread)} not read"
         + (f"; the card and the page name two days for {', '.join(differ)} (the page is kept)" if differ else "") + ".")
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Zimbabwe's Public Service Commission: the vacancies its own list shows.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the root list, then each vacancy's page for its full deadline")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
