#!/usr/bin/env python3
"""DME+ Job Search Portal (`domeskilltests.lk`) — the job portal of Sri Lanka's Department of Manpower and Employment, read through the one request its own search page sends on load: every vacancy, one table.

  dme_lk.py list [--limit N]

THE ROUTE: `dome.gov.lk` redirects to `dme.lk`, whose «Job Search» link opens
`domeskilltests.lk/DME_Career_Go_v8/search.php`; the three hosts answer 404 to
`/robots.txt` — no rules, certain (#283). On load the page posts
`{vacancy_title: "", location: "", industry: ""}` to `search_vacancies.php` and puts the
answer, an HTML table, in the page: 42 rows on 2026-12-08, no total, no pager.

THE RECORD: id and address (the row's `view_jobs.php?id=N` — never opened), title,
employer, `place` (the district, from the site's picker), category, `closes` (the
deadline). Titles and employers are scrubbed of e-mail addresses and telephone numbers
(none on the day) with ASCII boundaries. Requests go through `_gated` (#1607).

THE WITNESS: none — the table states no total, so a zero has no witness and stays a failure (#2366).

Measured for #1814, 2026-12-08 18:43–18:55 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "domeskilltests.lk"
BASE = "https://domeskilltests.lk/DME_Career_Go_v8/"
DATA = BASE + "search_vacancies.php"
ROW = re.compile(r"<tr class=\"hover:bg-slate-50[^\"]*\".*?</tr>", re.S)
TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
LINK = re.compile(r'href="(view_jobs\.php\?id=(\d+))"')
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)  # no `/` in the body; no not_after (cd, 08.12: it re-opened «王先生-0912…»)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "closes"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dme_lk] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def post(url, form):
    gate(url)
    req = urllib.request.Request(wire_url(url), data=urllib.parse.urlencode(form).encode(),
                                 headers={"User-Agent": UA, "X-Requested-With": "XMLHttpRequest",
                                          "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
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


def rows(body):
    out, seen = [], set()
    for raw in ROW.findall(body or ""):
        link = LINK.search(raw)
        cells = [text(c) for c in TD.findall(raw)]
        if not link or len(cells) < 5 or link.group(2) in seen:
            continue
        seen.add(link.group(2))
        title, t1 = scrub(cells[0])
        employer, t2 = scrub(cells[1])
        took = sorted(set(t1 + t2))
        r = {
            "source": "dme_lk", "country": "LK", "ledger_id": f"dme_lk:{link.group(2)}", "id": link.group(2),
            "url": BASE + link.group(1),
            "title": title, "employer": employer, "place": cells[2], "category": cells[3],
            "closes": cells[4] if cells[4] and re.fullmatch(r"\d{4}-\d{2}-\d{2}", cells[4]) else None,
        }
        if took:
            r["withheld_fields"] = took
            if withheld_a_contact(took):
                r["contacts_withheld"] = True
        out.append(r)
    return out


def cmd_list(a):
    code, body = post(DATA, {"vacancy_title": "", "location": "", "industry": ""})
    if code != 200:
        die(f"{DATA}: HTTP {code}")
    found = rows(body)
    if not found and "<table" not in (body or ""):
        die(f"{DATA}: HTTP 200 and no table — the portal changed shape.", EXIT_PARTIAL)
    for r in found[:a.limit] if a.limit else found:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the portal's vacancy table, one request as its page sends it: **{len(found)} vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    note("the table states no total — nothing to compare" + ("; a zero here has no witness." if not found else "."))   # #2366


def main():
    p = argparse.ArgumentParser(description="DME+ Job Search Portal (Sri Lanka, Department of Manpower and Employment) — every vacancy in one table; no vacancy page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the portal lists")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
