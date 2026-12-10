#!/usr/bin/env python3
"""Public Service Commission of Mauritius (`psc.govmu.org`): the notices for public-service posts, open by
their CLOSING DATE. One line of the status list is one row.

  psc_mu.py list [--limit N]

THE RULES (#2082): `robots.txt` answers with the site's own home page, so no rule can be read. Every URL is
guarded all the same with `agents=("claude-user",)`. 2 s between requests.

TWO PAGES, because neither is the whole board (2026-12-10):
  - «Advertisement Status» (`?page_id=28`) lists every notice of the year, 188 on that day: issue date, post,
    ministry, closing date, status, and the PDF of the notice. It does not say who may apply.
  - the home page lists the current notices under four headings, «Public Advertisements» and «For Serving
    Officers Only», each «Online» and «Manual Application». It had 3 notices the status list did not have yet.
They are joined by the PDF, never by the title: two notices «Registration Officer / Senior Registration
Officer» close the same day, one for the public and one for serving officers only. The «Manual» notices link a
page of the site (`?p=N`), opened once to read which PDF it shows.

THE DATE DECIDES. «OPEN» outlives the closing date (6 of the 19 notices marked so had closed). A notice is open
on its closing day, in Mauritius time; the home page adds an hour, usually 15:00, kept in `closes_as_shown`.

REPEATED ROWS ARE KEPT. The same post with the same dates is two notices with two PDFs. When one PDF serves
several posts, the post's title is added to the ledger id.

WHAT IS NEVER EMITTED OR ASKED: the PDF's content, the online application (a MauPass sign-in), the results,
the name of the officer who published a page.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "psc.govmu.org"
HOME = f"https://{HOST}/psc/"
STATUS = HOME + "?page_id=28"
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
MAURITIUS = datetime.timezone(datetime.timedelta(hours=4))      # no summer time

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "notice_page", "title", "employer", "issued", "closes", "closes_as_shown",
        "status_as_shown", "serving_officers_only", "heading_on_home_page", "in_status_list")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[psc-mu] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not a page of {HOST}", EXIT_REFUSED)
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
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def visible(page):
    return re.sub(r"(?s)<!--.*?-->|<(script|style)\b.*?</\1>", "", page)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def a_date(s):
    """«21 Dec 2026», «30 DECEMBER 2026 15:00» -> a date; None when it does not read as one."""
    m = re.search(r"\b(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s+(\d{4})\b", s or "", re.I)
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
    except (AttributeError, KeyError, ValueError):
        return None


def pdf_id(url):
    """The notice's own reference, its file name: …/pscuploads/2026_06420_I.pdf -> 2026_06420_I."""
    m = re.search(r"/pscuploads/([^/?&]+)\.pdf$", urllib.parse.urlsplit(url or "").path, re.I)
    return m.group(1) if m else None


def status_rows(page):
    """Every line of the status list, in its order; a line that does not read is None."""
    out = []
    for block in re.split(r'<div class="[^"]*\bvacancy-row\b[^"]*"', visible(page))[1:]:
        cells = [text(c) for c in re.findall(r'<div class="col-sm-\d[^"]*"[^>]*>(.*?)</div>', block, re.S)]
        href = re.search(r'<a class="vacanttitle"\s+href="([^"]+)"', block)
        url = urllib.parse.urljoin(STATUS, htmlmod.unescape(href.group(1))) if href else None
        if len(cells) != 5 or not cells[1] or not pdf_id(url) or not a_date(cells[3]):
            out.append(None)
            continue
        issued = a_date(cells[0])
        out.append({"url": url, "id": pdf_id(url), "title": cells[1], "employer": cells[2] or None, "issued": issued,
                    "closes": a_date(cells[3]), "closes_as_shown": cells[3], "status": cells[4] or None})
    return out


def home_notices(page):
    """The notices of the home page, each with the heading it stands under. None when no heading reads."""
    out, heading, known = [], None, False
    for h, href, title, rest in re.findall(
            r'<h5\b[^>]*>(.*?)</h5>|<a class="vacanttitle"\s+href="([^"]+)"[^>]*>(.*?)</a>(.*?)(?=<a class="vacanttitle"|<h5\b|$)',
            visible(page), re.S):
        if not href:
            heading = text(h)
            known = known or audience([heading]) is not None
            continue
        who = re.search(r"<b>(.*?)</b>", rest, re.S)
        end = re.search(r"Closing date:(.*?)</div>", rest, re.S)
        out.append({"href": urllib.parse.urljoin(HOME, htmlmod.unescape(href)), "title": text(title) or None, "heading": heading,
                    "employer": text(who.group(1)) or None if who else None, "closes_as_shown": text(end.group(1)) or None if end else None})
    return out if known else None


def audience(headings):
    """True: serving officers only. False: the public may apply. None: the site does not say."""
    marks = {"serving" if re.match(r"For Serving Officers Only\b", h, re.I) else "public"
             for h in headings if re.match(r"For Serving Officers Only\b|Public Advertisements\b", h or "", re.I)}
    return None if not marks else "public" not in marks


def shown_pdf(page):
    """The PDF a notice page shows in its viewer."""
    for src in re.findall(r'<iframe\b[^>]*\bsrc="([^"]+)"', visible(page)):
        for f in urllib.parse.parse_qs(urllib.parse.urlsplit(htmlmod.unescape(src)).query).get("file", []):
            u = urllib.parse.urljoin(HOME, f)
            if pdf_id(u):
                return u
    return None


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(MAURITIUS).date()
    code, page = get(STATUS)
    lines = status_rows(page) if code == 200 else []
    unread = []
    if not lines:
        unread.append(STATUS)
        note(f"{STATUS}: HTTP {code}, no notice reads — only the home page's notices can come out, without their issue date")
    year = re.search(r"Advertisements Status (\d{4})", text(visible(page)))
    rows = [r for r in lines if r]
    missed, missed_home = len(lines) - len(rows), 0

    code, page = get(HOME)
    listed = home_notices(page) if code == 200 else None
    if listed is None:
        unread.append(HOME)
        note(f"{HOME}: HTTP {code}, none of its headings reads — who may apply is unknown, and a notice it alone lists is missed")
    by_id, current = {}, {r["id"] for r in rows}
    for n in listed or []:
        pdf, page_url = (n["href"], None) if pdf_id(n["href"]) else (None, n["href"])
        if not pdf:
            here = urllib.parse.urlsplit(page_url).netloc == HOST      # a link to another host is named, never followed
            code, page = get(page_url) if here else (None, "")
            pdf = shown_pdf(page) if code == 200 else None
            if not pdf:
                unread.append(page_url)
                note(f"{page_url}: HTTP {code}, no PDF shown — «{n['title']}» ({n['heading']}) is not joined to the list, named here")
                continue
        known = by_id.setdefault(pdf_id(pdf), dict(n, headings=[], page=page_url, url=pdf))
        known["headings"].append(n["heading"])

    home_only = []
    for i, n in by_id.items():
        if i in current:
            continue
        closes = a_date(n["closes_as_shown"])
        if not n["title"] or not closes:
            missed_home += 1
            note(f"{n['url']}: listed on the home page only, and its post or closing date does not read")
            continue
        home_only.append({"url": n["url"], "id": i, "title": n["title"], "employer": n["employer"], "issued": None, "closes": closes,
                          "closes_as_shown": n["closes_as_shown"], "status": None, "home_only": True})

    shared = collections.Counter(r["id"] for r in rows)
    emitted = closed = held = label = serving = public = 0
    used = collections.Counter()
    for r in rows + home_only:
        key = r["id"] if shared[r["id"]] < 2 else f"{r['id']}-{slug(r['title'])}"
        used[key] += 1
        if used[key] > 1:
            key += f"-{used[key]}"
        if r["closes"] < today:
            closed += 1
            label += r["status"] == "OPEN"
            continue
        if a.limit and emitted >= a.limit:
            held += 1
            continue
        n = by_id.get(r["id"])
        only = audience(n["headings"]) if n else None
        serving += only is True
        public += only is False
        if n and a_date(n["closes_as_shown"]) != r["closes"]:
            note(f"{r['url']}: the status list closes it on {r['closes']}, the home page writes «{n['closes_as_shown']}» — the list's date is used")
        rec = {"source": "psc-mu", "country": "MU", "ledger_id": f"psc-mu:{key}", "id": r["id"], "url": r["url"],
               "notice_page": n["page"] if n else None, "title": r["title"], "employer": r["employer"],
               "issued": r["issued"].isoformat() if r["issued"] else None, "closes": r["closes"].isoformat(),
               "closes_as_shown": (n and n["closes_as_shown"]) or r["closes_as_shown"], "status_as_shown": r["status"],
               "serving_officers_only": only, "heading_on_home_page": " | ".join(h for h in n["headings"] if h) or None if n else None,
               "in_status_list": not r.get("home_only") if lines else None}
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    read = len(lines) + len(home_only) + missed_home
    missed += missed_home
    note(f"«Advertisements Status {year.group(1) if year else '?'}» holds {len(lines)} line(s); the home page lists {len(listed or [])} "
         f"notice(s), {len(home_only)} of them not in the list. **{emitted} open emitted + {closed} closed"
         + (f" + {held} held by --limit" if held else "") + (f" + {missed} that do not read" if missed else "")
         + f" = {read} read.** {label} of the closed still say «OPEN». Of the emitted: {public} for the public, {serving} for serving "
         f"officers only, {emitted - public - serving} the home page does not mark; {len(unread)} page(s) unread. The site states no total.")
    if not emitted:
        sys.exit(EXIT_PARTIAL if unread or missed else EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Public Service Commission of Mauritius: the notices still open by their closing date.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the year's status list joined to the home page (13 requests on 2026-12-10, 2 s apart)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
