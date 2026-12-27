#!/usr/bin/env python3
"""Madajob (Madagascar) — the recruitment agency's public list of open offers, `madajob.mg/jobs` (#2928).

  madajob.py jobs [--limit N]

THE LIST

`/jobs` is a Next.js App Router page rendered on the server: «74 offres ouvertes», and every
offer both as a link `/jobs/<slug>` and as a JSON object in the page's React flight data
(`self.__next_f.push([1, "…"])`, concatenated). Each object starts `{"id":"<uuid>","org_id":…}`
and carries `title`, `slug`, `location`, `contract_type` (CDI, CDD, INTERIM), `workplace_type`,
`department`, `status`, `is_internal`, `published_at`, `company_display_mode`,
`company_display_name`, `client` and `public_url`. No pager: the page holds every open offer. No
login, key or token.

Measured 2026-12-26 on the one page fetched while building this adapter: «74 offres ouvertes», 74
objects, 74 links, the slugs of the two sets equal; all `published`, none internal;
`company_display_mode` «madajob» and `client` null on all 74. **No adapter run was made against
the host.**

AN AGENCY BOARD: the client employer is never named, so `employer` is null and `agency` is the
display name. An object that is not `published`, or `is_internal`, is not emitted and is counted.
The description (a teaser of the missions) is never carried. An e-mail address or a telephone
number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): an object with no title or whose slug is not linked on the page, or fewer
objects than the page states. A page with no object is a misreading, never an empty board.

The rules (2026-12-25): `madajob.mg/robots.txt` answers 404 (a Next.js error page): no rules,
with certainty. No `Crawl-delay`, and a run makes one request. Terms: `no-clause` (see the card).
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "madajob.mg"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
SOURCE_NAME = "Madajob"

FLIGHT = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')
OBJECT = re.compile(r'\{"id":"[0-9a-f-]{36}","org_id":')
STATED = re.compile(r"(\d+)\s*\|?\s*offres ouvertes")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every published, non-internal offer of the one list page.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[madajob] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-MG,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def flight(html):
    """The page's React flight data, its pushed strings decoded and joined."""
    out = []
    for m in FLIGHT.finditer(html or ""):
        try:
            out.append(json.loads('"' + m.group(1) + '"'))
        except ValueError:
            continue
    return "".join(out)


def offers(html):
    """The offer objects of the flight data, each once, in page order."""
    data, dec, seen, out = flight(html), json.JSONDecoder(), set(), []
    for m in OBJECT.finditer(data):
        try:
            o, _ = dec.raw_decode(data, m.start())
        except ValueError:
            continue
        if isinstance(o, dict) and o.get("id") not in seen:
            seen.add(o.get("id"))
            out.append(o)
    return out


def stated(html):
    text = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", "|", re.sub(
        r"(?is)<(script|style)\b.*?</\1>", " ", html or ""))))
    m = STATED.search(text)
    return int(m.group(1)) if m else None


def _txt(v):
    return (re.sub(r"\s+", " ", v).strip() or None) if isinstance(v, str) else None


def day(s):
    try:
        t = datetime.datetime.fromisoformat(str(s or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)).astimezone(
        datetime.timezone.utc).date().isoformat()


def record(o, linked):
    """One object → a record, or None when it has no title or its slug is not linked."""
    title, slug = _txt(o.get("title")), _txt(o.get("slug"))
    if not title or not slug or slug not in linked:
        return None
    return declare({
        "source": "madajob",
        "country": "MG",
        "ledger_id": f"madajob:{o.get('id')}", "id": o.get("id"),
        "url": f"{BASE}/jobs/{slug}",
        "title": scrub(title),
        # An agency board: the client is never named (74 of 74 on 2026-12-26).
        "employer": None, "employer_named": False,
        "agency": _txt(o.get("company_display_name")) or SOURCE_NAME,
        "location": _txt(o.get("location")),
        "contract": _txt(o.get("contract_type")),
        "workplace": _txt(o.get("workplace_type")),
        "department": _txt(o.get("department")),
        "posted": day(o.get("published_at")),
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    found = offers(body)
    if not found:
        die(f"{LIST}: no offer object in {len(body or '')} characters — a misreading, not an empty "
            f"board.", EXIT_PARTIAL)
    total = stated(body)
    linked = set(re.findall(r'href="/jobs/([^"?#/]+)"', body))
    partial, unread, held, emitted = [], 0, 0, 0
    for o in found:
        if o.get("status") != "published" or o.get("is_internal") is True:
            held += 1
            continue
        r = record(o, linked)
        if r is None:
            unread += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if unread:
        partial.append(f"{unread} offer(s) with no title or not linked on the page")
    if total is not None and len(found) < total:
        partial.append(f"{len(found)} offer object(s) against {total} stated")
    note(f"{emitted} offer(s) emitted. {len(found)} read against {total if total is not None else 'no'} "
         f"stated; {held} not published or internal.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Madajob (Madagascar): the public list of open offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every open offer on the list")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
