#!/usr/bin/env python3
"""MindKey Recruiting (a Danish ATS, one instance per employer) — the employer's vacancy list, a server-rendered
table (#2815). First instance: Avannaata Kommunia, Greenland.

  mindkey.py list --url https://<instance>/<lang>/default.aspx?VLOCATIONID= [--employer NAME] [--country-code ISO2]

THE INSTANCE is the address the employer's own vacancy page embeds in its iframe — given by the user, never composed
(Avannaata: `avannaata.gl/ledige-stillinger` embeds `mkjobavannaata.azurewebsites.net/da-dk/default.aspx?VLOCATIONID=`).

THE LIST: an ASP.NET page with one table — per row, the posting date (`div.startDate`, dd-mm-yyyy), the title linking
to the vacancy on the employer's own site (`…?VID=<id>`), a summary, and the deadline (`div.endDate`). No pager and
no stated count: the page is the whole list, and the run says it can hold it against nothing.

THE RECORD: id (the `VID`), address (the employer's own page, never opened), title, posting day, deadline (day),
employer and country when given. The summary is not kept.

THE RULES: read per instance by the guard (Avannaata's MindKey host answers 404, 2026-12-23: no rules). Only the list
address the user gave is ever asked.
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

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("list",)}

LIST_PATH = re.compile(r"/[a-z]{2}-[a-z]{2}/default\.aspx")
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mindkey] {msg}", file=sys.stderr)


def is_list(url):
    """An instance's list page: https, `/<lang>/default.aspx`, no query but `VLOCATIONID`."""
    p = urllib.parse.urlsplit(url or "")
    q = urllib.parse.parse_qs(p.query, keep_blank_values=True)
    return (p.scheme == "https" and bool(p.hostname) and LIST_PATH.fullmatch(p.path) is not None
            and set(q) <= {"VLOCATIONID"} and not p.fragment)


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a MindKey list page (`/<lang>/default.aspx`) — never sent", EXIT_REFUSED)
    pace = _PACES.setdefault(parts.netloc, Pace(parts.netloc, own=2.0))
    pace.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def day_of(s):
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def rows(body, employer=None, country=None):
    """`(table seen, [(id or None, record or None)])`."""
    if not re.search(r'<td class="titleTD">|<th>Jobtitel</th>', body or ""):
        return False, []
    out = []
    for tr in re.findall(r'<tr class="(?:even|odd)">(.*?)</tr>', body or "", re.S):
        link = re.search(r'<div class="title"><a href="(https://[^"]+?(?:[?&]|&amp;)VID=([\w-]{1,40}))"\s*>(.*?)</a>', tr, re.S | re.I)
        start = day_of(text((re.search(r'<div class="startDate">(.*?)</div>', tr, re.S) or [0, ""])[1]))
        end = day_of(text((re.search(r'<div class="endDate">(.*?)</div>', tr, re.S) or [0, ""])[1]))
        title = text(link.group(3)) if link else None
        if not (link and title and end):
            out.append((link.group(2) if link else None, None))
            continue
        out.append((link.group(2), {
            "source": "mindkey", "ledger_id": f"mindkey:{urllib.parse.urlsplit(link.group(1)).hostname}:{link.group(2)}",
            "id": link.group(2), "url": htmlmod.unescape(link.group(1)), "title": title, "employer": employer,
            "country": country, "posted": start, "closes": end,
        }))
    return True, out


def cmd_list(a, get=fetch):
    url = (a.url or "").strip()
    if not is_list(url):
        die("--url: the MindKey list address the employer's page embeds, e.g. "
            "https://<instance>/da-dk/default.aspx?VLOCATIONID=", EXIT_REFUSED)
    country = (a.country_code or "").strip().upper() or None
    if country is not None and not re.fullmatch(r"[A-Z]{2}", country):
        die("--country-code: two letters (ISO 3166-1).", EXIT_REFUSED)
    code, body = get(url)
    if code != 200:
        die(f"{url}: HTTP {code}")
    seen_table, got = rows(body, a.employer, country)
    if not seen_table:
        die(f"{url}: HTTP 200 and no vacancy table — the page changed, or a challenge was served.")
    out, seen, broken = [], set(), 0
    for ident, r in got:
        if ident is not None and ident in seen:
            continue
        if ident is not None:
            seen.add(ident)
        if r is None:
            broken += 1
        else:
            out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} vacancy(ies) read on {urllib.parse.urlsplit(url).hostname}; the page is the whole list and "
         f"states no count" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} row(s) did not read (no address, title or deadline).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="MindKey Recruiting: an employer's vacancy list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies of one MindKey instance")
    s_.add_argument("--url", required=True)
    s_.add_argument("--employer")
    s_.add_argument("--country-code")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
