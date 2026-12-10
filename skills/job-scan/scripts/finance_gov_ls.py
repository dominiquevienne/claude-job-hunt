#!/usr/bin/env python3
"""Ministry of Finance, Lesotho — the government's vacancy table on `www.finance.gov.ls/vacancies`, read as served.

  finance_gov_ls.py list [--limit N]

A SERVER-RENDERED GRID WHOSE OTHER PAGES AND DOCUMENTS ARE NOT LINKS

`https://www.finance.gov.ls/vacancies` is a Blazor Server page with a
Syncfusion grid: row id (hidden column), «Vacancy Title», «Short
Description», the uploader's government e-mail, «Date Published», «Valid
until Date», and a «Download» button. Measured 2026-12-07 14:16 UTC: the
pager states **«1 of 4 pages (37 items)»**; the first page is served in the
HTML, 12 rows sorted by publication date, newest first (latest published
06-11-2026, valid until 04-12-2026).

**WHAT THE ADAPTER DOES NOT READ, AND SAYS EACH RUN:**
- **the other pages of the grid** — the pager is a Blazor interaction over a
  live connection, not a URL: 25 of the 37 rows on 2026-12-07, all older
  than the first page by the grid's own sort;
- **the adverts themselves** — each is a PDF behind a «Download» button that
  is a Blazor event, not a link.

**THE RECORD: one per row the page serves**, with `expired` when its own
«Valid until Date» is past (all 12 on 2026-12-07 — the ministry had nothing
open that day); such a row is counted and, since #2168, never emitted. Rows that are attachments rather than vacancies — an
application form, a job profile — are kept, marked `kind: form` or
`kind: profile` by their title. There is no per-row address: `url` is the
table's page and `ledger_id` the grid's row id.

**THE UPLOADER'S E-MAIL COLUMN IS NEVER EMITTED**, and the short
description is scrubbed of e-mails and numbers (#1238/#1321; a candidate
kept only when it IS a valid date, #1609).

THE WITNESS: the pager's own «(N items)» against the rows served, printed
with the difference named as unread. No rules file (404, absent, certain).
Redirects are re-gated (#1605).

Measured for #1565 (opened under #1378), 2026-12-07 14:13–14:20 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact
from _zero import empty_first_page
from _open import Open, add_max_age, today_utc
import _gated  # #1607

HOST = "www.finance.gov.ls"
LIST = "https://www.finance.gov.ls/vacancies"
ROW_RE = re.compile(r'<tr[^>]*class="e-row\b[^"]*"[^>]*>(.*?)</tr>', re.S)
CELL_RE = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
ITEMS_RE = re.compile(r"\((\d+)\s+items?\)")
PAGES_RE = re.compile(r"(\d+)\s+of\s+(\d+)\s+pages?")
FORM_RE = re.compile(r"application\s+(?:for\s+employment\s*-?\s*)?form", re.I)
PROFILE_RE = re.compile(r"\bprofiles?\b", re.I)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the 12
# rows of 2026-12-07 14:18 UTC (`employer` is the government; `url` the table's page).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[finance_gov_ls] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "en"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def is_date(s):
    m = DATE_RE.fullmatch(s.strip())
    if not m:
        return False
    d, mo = (int(m.group(3)), int(m.group(2))) if m.group(1) else (int(m.group(4)), int(m.group(5)))
    return 1 <= d <= 31 and 1 <= mo <= 12


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def iso(d):
    m = re.fullmatch(r"\s*(\d{1,2})-(\d{1,2})-(\d{4})\s*", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def rows_of(body, today):
    out = []
    for tr in ROW_RE.findall(body or ""):
        cells = [text(c) for c in CELL_RE.findall(tr)]
        if len(cells) < 6 or not (cells[0] or "").isdigit():
            continue
        ident, title, short, _uploader, published, valid = cells[:6]   # the uploader's e-mail is never kept
        description, took = scrub(short if short and short != title else None)
        closes = iso(valid)
        r = {
            "source": "finance_gov_ls", "country": "LS", "ledger_id": f"finance_gov_ls:{ident}", "id": ident,
            "url": LIST,
            "title": title,
            "kind": "form" if title and FORM_RE.search(title) else ("profile" if title and PROFILE_RE.search(title) else "vacancy"),
            "employer": "Government of Lesotho — Ministry of Finance",
            "posted": iso(published),
            "closes": closes,
            "expired": bool(closes and closes < today),
            "description": description,
            "document": "PDF behind a «Download» button (a Blazor event, not a link) — not read",
            "withheld_fields": took,
        }
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
        out.append(r)
    return out


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    rows = rows_of(body, today_utc().isoformat())
    m = ITEMS_RE.search(body)
    stated = int(m.group(1)) if m else None
    pages = PAGES_RE.search(text(body) or "")
    if not rows:
        if stated == 0:
            note(empty_first_page("finance_gov_ls", "", "vacancy", where=LIST))
            return
        die(f"{LIST}: HTTP 200 and no grid row" + (f" while the pager states {stated} items" if stated else "")
            + " — the page changed shape.", EXIT_PARTIAL)
    opened = Open(today_utc(), max_age=getattr(a, "max_age", 60))
    out = [r for r in rows if opened.keep(r["closes"], r["posted"])]
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    kinds = {k: sum(1 for r in out if r["kind"] == k) for k in ("vacancy", "form", "profile")}
    note(f"{len(rows)} row(s) served on the grid's first page, **{len(out)} emitted**"
         + ("" if not out else ": ")
         + ", ".join(f"{n} {k}" for k, n in kinds.items() if n)
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    note(opened.said())
    if stated is None:
        note("the pager states no «(N items)» — no witness this run.")
    elif stated == len(rows):
        note(f"the pager states {stated} item(s), {len(rows)} served — equal.")
    else:
        note(f"the pager states {stated} item(s)" + (f" over {pages.group(2)} page(s)" if pages else "")
             + f", {len(rows)} served — **{stated - len(rows)} NOT READ**: the other pages are a Blazor "
             "interaction, not a URL, and they are older than the first by the grid's own sort.")
    note("the adverts are PDFs behind «Download» buttons (Blazor events, not links) — not read; "
         "the uploader's e-mail column is never emitted.")


def main():
    p = argparse.ArgumentParser(description="Ministry of Finance, Lesotho — the vacancy grid's first page as served; the pager's «(N items)» is the witness, the rest named as unread.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every row the grid's first page serves")
    s.add_argument("--limit", type=int)
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
