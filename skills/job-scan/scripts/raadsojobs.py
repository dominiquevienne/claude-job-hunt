#!/usr/bin/env python3
"""Raadso Jobs (`raadsojobs.com`) — a Hargeisa recruitment firm's job list (WordPress, Jobster theme), read on the board's own list and enriched from its REST collection.

  raadsojobs.py list [--limit N]

THE LIST SAYS WHAT IS OPEN; THE REST COLLECTION KEEPS EVERYTHING

`/jobs-list/` is the board's own list of live jobs and states its count
(«Showing 0 jobs» on 2026-12-07 14:52 UTC). The WordPress REST collection
`/wp-json/wp/v2/job` exposes **19 published job posts the same minute**,
the newest dated 2026-01-23 — the theme hides from the list the jobs it
holds expired, and that expiry is not in the REST fields. So the list is
the authority on what is open, and the REST collection only fills the
fields of the jobs the list links (`/jobs/<slug>/`): title, posting date,
location (`job_location-*` — Hargeisa, Berbera, Djibouti, Kenya, …), job
type and description.

**A ZERO IS SAID, NOT TAKEN AS A FAILURE** (#1398): «Showing 0 jobs», with
the count of posts the REST collection still publishes and the newest one's
date — the firm's state that day.

THE WITNESS: the list's own «Showing N jobs» against the distinct job
addresses it links. The description is scrubbed of e-mails and numbers
(#1238/#1321; a candidate kept only when it IS a valid date, #1609). The
`candidate` and `company` types the REST API also exposes are never read.
Rules open; redirects are re-gated (#1605).

Measured for #1577 (opened under #1383), 2026-12-07 14:50–14:58 UTC.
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
from _open import stated_zero
import _gated  # #1607
import _withdrawn  # noqa: E402  (#2273, Q96)

HOST = "raadsojobs.com"
BASE = "https://raadsojobs.com"
LIST = BASE + "/jobs-list/"
REST = BASE + "/wp-json/wp/v2/job?per_page=100&page={page}"
STATED_RE = re.compile(r'Showing</span>\s*(\d+)\s*<span[^>]*>\s*jobs?', re.I)
# the firm's `job_location-*` slugs seen on 2026-12-07 → country; Somaliland's cities end in -sld / -sl
PLACE_COUNTRY = {"dji-dj": "DJ", "kenya": "KE", "zimbabwe": "ZW"}
JOB_RE = re.compile(r'href="(https://raadsojobs\.com/jobs/([a-z0-9][a-z0-9-]*)/?)"')

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d", seven=True)
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys a listed job fills
# (`employer` is the firm's client when named, else Raadso); on 2026-12-07 the list showed 0, said.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[raadsojobs] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/json;q=0.9", "Accept-Language": "en"})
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
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>", "\n", markup or "")
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def rest_jobs():
    """Every published `job` post the REST collection serves, by slug."""
    out, page = {}, 1
    while True:
        code, body = get(REST.format(page=page))
        if code == 400 and page > 1:
            break
        if code != 200:
            note(f"REST collection page {page}: HTTP {code} — the listed jobs keep their address only.")
            break
        items = json.loads(body or "[]")
        if not items:
            break
        for j in items:
            out[j.get("slug")] = j
        if len(items) < 100:
            break
        page += 1
    return out


# the registrar's parking page read at the board's address, 2026-12-10 08:12:21Z (#2164)
PARKED_RE = re.compile(r"""ap\s*:\s*["']parking["']|/parking-lander/""")


def record(url, slug, j):
    j = j or {}
    classes = j.get("class_list") or []
    places = [c[len("job_location-"):] for c in classes if c.startswith("job_location-")]
    kinds = [c[len("job_type-"):] for c in classes if c.startswith("job_type-")]
    description, took = scrub(text((j.get("content") or {}).get("rendered")))
    r = {
        "source": "raadsojobs", "country": next((PLACE_COUNTRY[p] for p in places if p in PLACE_COUNTRY), "SOL"), "ledger_id": f"raadsojobs:{j.get('id') or slug}", "id": str(j.get("id") or slug),
        "url": url,
        "title": text((j.get("title") or {}).get("rendered")) or slug.replace("-", " "),
        "employer": "Raadso (recruiting for a client)",
        "places": places,
        "job_types": kinds,
        "posted": j.get("date"),
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    m = STATED_RE.search(body)
    stated = int(m.group(1)) if m else None
    listed = []
    for url, slug in JOB_RE.findall(body):
        if slug not in [s for _, s in listed]:
            listed.append((url, slug))
    if stated is None and not listed and PARKED_RE.search(body):
        die(f"{LIST}: **the domain is parked** — a registrar's parking page answers in place of the board (HTTP 200, {len(body)} characters). "
            f"Not an empty board and not a change of shape: the site is not there. Its links are not followed.", EXIT_PARTIAL)
    if stated is None and not listed:
        die(f"{LIST}: HTTP 200, no «Showing N jobs» and no job link — the page changed shape.", EXIT_PARTIAL)
    rest = rest_jobs()
    rows = [record(u, s, rest.get(s)) for u, s in listed]
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the list states «Showing {stated if stated is not None else '?'} jobs»; {len(listed)} distinct job address(es) linked, "
         f"**{len(rows)} emitted**" + (f"; {a.limit} printed under --limit" if a.limit else "") + ".")
    if stated is not None and stated != len(listed):
        note(f"{len(listed)} linked, the list states {stated} — {abs(stated - len(listed))} "
             + ("short" if stated > len(listed) else "more than it states") + ".")
    unlisted = [j for s, j in rest.items() if s not in {s for _, s in listed}]
    if unlisted:
        newest = max(unlisted, key=lambda j: j.get("date") or "")
        note(f"the REST collection still publishes {len(unlisted)} job post(s) the list does not show — the newest "
             f"«{text((newest.get('title') or {}).get('rendered'))}», dated {(newest.get('date') or '')[:10]}: "
             "held expired by the board, not emitted.")
    if not rows and stated == 0:
        note(stated_zero("the list states «Showing 0 jobs» and links no job"))   # #2366
    elif not rows:
        note(f"0 emitted, while the list states {stated} — not a zero the board said.")


WITHDRAWN = {"board": "raadsojobs", "why": "its domain is parked: closed by the owner",
             "decided": "Q96", "since": "2026-12-24", "card": "shared/boards/raadsojobs.md"}


def main():
    _withdrawn.stop(WITHDRAWN)     # #2273, Q96: the owner withdrew this board; no key reopens it
    p = argparse.ArgumentParser(description="Raadso Jobs — the board's own /jobs-list/ says what is open; the REST collection fills the fields; a zero is said.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the jobs the board's own list shows")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
