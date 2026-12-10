#!/usr/bin/env python3
"""Public Service Commission, Vanuatu — the civil service's vacancy notices on `psc.gov.vu/index.php/vacancies`, read on the page's own timeline.

  psc_vu.py list [--limit N]

A TIMELINE OF NOTICES, EACH WITH ITS DEADLINE AND A PDF

The page (Joomla, SP Page Builder) lists the Commission's vacancy notices
as a timeline: «Deadline 18th March 2026», a title («Advertisement - Office
of the Public Service Commission»), and a link to the advert as a PDF
(`/images/2026/Vacancy/Advert.pdf`). Measured 2026-12-07 14:44 UTC: **one
notice, its deadline 18 March 2026, past — zero open**, said as such with
the deadline of the newest notice: the Commission's state that day, not a
failure of ours (#1398). Other ministries publish on their own `*.gov.vu`
hosts; this adapter reads the Commission's page only.

THE RECORD: one per notice whose own deadline is today or later — title,
deadline (ISO), the PDF's address as `url` (the advert is NOT read: its
text, and any contact in it, stays in the PDF). A notice with no readable
deadline is emitted and counted apart.

THE WITNESS: none stated — the notices on the page against the ones
emitted, the closed ones counted. Rules open; redirects are re-gated
(#1605).

Measured for #1587 (opened under #1387), 2026-12-07 14:42–14:48 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
import _gated  # #1607

HOST = "psc.gov.vu"
LIST = "https://psc.gov.vu/index.php/vacancies"
ITEM_RE = re.compile(r'<div class="sppb-row timeline-movement[^"]*">(.*?)(?=<div class="sppb-row timeline-movement|</div></div></div></div></div></div>)', re.S)
DEADLINE_RE = re.compile(r'Deadline\s*:?\s*(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\s+(\d{4})', re.I)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys a notice fills
# (`employer` the Government of Vanuatu); on 2026-12-07 the page held one, closed: 0 emitted, said.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[psc_vu] {msg}", file=sys.stderr)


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


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def iso(m):
    try:
        return dt.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%d %B %Y").date().isoformat()
    except ValueError:
        return None


def notices(body):
    out = []
    for item in ITEM_RE.findall(body or ""):
        title = re.search(r'<p class="title">(.*?)</p>', item, re.S)
        link = re.search(r'href="([^"]+\.pdf)"', item, re.I)
        if not title and not link:
            continue
        dl = DEADLINE_RE.search(text(item) or "")
        url = urllib.parse.urljoin(LIST, htmlmod.unescape(link.group(1))) if link else LIST
        ident = urllib.parse.urlsplit(url).path.strip("/").replace("/", ":") if link else None
        out.append({
            "source": "psc_vu", "country": "VU", "ledger_id": f"psc_vu:{ident}" if ident else None, "id": ident,
            "url": url,
            "title": text(title.group(1)) if title else text(link and re.search(r'>(.*?)</a>', item, re.S).group(1)),
            "employer": "Government of Vanuatu — Public Service Commission",
            "closes": iso(dl) if dl else None,
            "document": "PDF — not read",
        })
    return out


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    found = notices(body)
    if not found:
        if "timeline" in body:
            note(f"the page carries no notice at all — 0 on {LIST}; the Commission's state, not a failure.")
            return
        die(f"{LIST}: HTTP 200 and no timeline — the page changed shape.", EXIT_PARTIAL)
    today = dt.date.today().isoformat()
    rows = [n for n in found if not n["closes"] or n["closes"] >= today]
    closed = [n for n in found if n["closes"] and n["closes"] < today]
    undated = sum(1 for n in rows if not n["closes"])
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"no count is stated: {len(found)} notice(s) on the page, **{len(rows)} open emitted**, "
         f"{len(closed)} past their own deadline" + (f", {undated} with no readable deadline" if undated else "")
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if not rows:
        newest = max(closed, key=lambda n: n["closes"])
        note(f"0 open today — the newest notice, «{newest['title']}», closed {newest['closes']}: "
             f"the Commission's state, not a failure. 0 open today among the {len(closed)} read.")


def main():
    p = argparse.ArgumentParser(description="PSC Vanuatu — the vacancy timeline of psc.gov.vu; only notices whose own deadline is not past are emitted, the PDFs are not read.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the open notices on the vacancy page")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
