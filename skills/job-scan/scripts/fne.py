#!/usr/bin/env python3
"""Fonds National de l'Emploi — Cameroon's public employment service (`fnecm.org`), read from the offer addresses its sitemap lists, one `JobPosting` per offer page.

  fne.py jobs [--limit N]

THE ROUTE (#2533): `sitemap.xml`, which `robots.txt` names, lists every `/offre/<reference>` (51 on
2026-12-19, the same 51 that the list `/offres` states: «51 offres disponibles»). The adapter reads
the list's first page for that count, then the sitemap, then each offer page. Each offer page
carries one schema.org `JobPosting`.

THE RULES: `robots.txt` (2026-12-19) refuses `/api/`, `/public/ajax/`, the dashboards and
`/*?lang=` to `*`. `/offres`, `/offre/…` and `/sitemap.xml` are open, and no `Crawl-delay` is
written, so the 2 s are ours.
THE TERMS: none published. The footer links `/mentions-legales` and `/politique-confidentialite`,
and both answered 404 on 2026-12-19 (`none-found`).

THE WITNESS: the «N offres disponibles» the list states, compared with the sitemap's count.

THE RECORD:
- **title** is the page's `<h1>`. The `JobPosting`'s own `title` holds the job LEVEL («Cadre»), not
  the post, so it is carried as `level`.
- **id** is `identifier.value` (e.g. `NET-OE-2026-009446`), and **url** is the offer page read.
- Also: the town and country from `jobLocation`, `posted`, `closes` (from `validThrough`, read in
  Cameroon's time, UTC+1 all year), `employmentType` and `totalJobOpenings`.
- `hiringOrganization` is the FNE itself, an intermediary, so `employer` is null and `published_by`
  names the FNE.
- The description is never carried. A contact in a title is withheld and declared.
An offer whose last day is before today (UTC+1) is not emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmllib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _ldjson import one, label, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "fnecm.org"
BASE = f"https://{HOST}"
LIST = f"{BASE}/offres"
SITEMAP = f"{BASE}/sitemap.xml"
LOCAL = datetime.timezone(datetime.timedelta(hours=1))
SOURCE_NAME = "Fonds National de l'Emploi (FNE, Cameroun)"

OFFER_RE = re.compile(r"<loc>\s*https://fnecm\.org/offre/([A-Za-z0-9][A-Za-z0-9-]*)\s*</loc>")
STATED_RE = re.compile(r"(\d[\d\s  ]*)\s*offres?\s+disponibles?", re.I)
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S | re.I)
PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `jobs` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-19. **SCOPE: every offer the sitemap lists, less those past their last day.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[fne] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def is_ours(url):
    """Only three kinds of address leave: the list's first page, the sitemap, an offer page."""
    if url in (LIST, SITEMAP):
        return True
    return re.fullmatch(r"https://fnecm\.org/offre/[A-Za-z0-9][A-Za-z0-9-]*", url or "") is not None


def fetch(url):
    if not is_ours(url):
        die(f"{url}: not the list, the sitemap or an offer page — never sent", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml", "Accept-Language": "fr-CM,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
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


def stated(body):
    m = STATED_RE.search(re.sub(r"<[^>]+>", " ", body or ""))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def offers(xml):
    seen = []
    for s in OFFER_RE.findall(xml or ""):
        if s not in seen:
            seen.append(s)
    return seen


def heading(body):
    m = H1_RE.search(body or "")
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))).strip() if m else ""


def local_day(s):
    """An ISO 8601 instant → its date in Cameroon (UTC+1), or None."""
    try:
        t = datetime.datetime.fromisoformat(str(s or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        return t.date().isoformat()
    return t.astimezone(LOCAL).date().isoformat()


def record(jp, body, ref):
    """One offer page → a record, or None when it has no heading."""
    title = scrub(heading(body))
    if not title:
        return None
    ident = label(one(jp.get("identifier")), "value")
    key = ident if ident and re.fullmatch(r"[\w-]+", ident) else ref
    addr = one(one(jp.get("jobLocation")).get("address"))
    cc = label(addr, "addressCountry")
    n = jp.get("totalJobOpenings")
    return declare({
        "source": "fne", "country": cc.upper() if cc and re.fullmatch(r"[A-Za-z]{2}", cc) else None,
        "ledger_id": f"fne:{key}", "id": key,
        "url": f"{BASE}/offre/{ref}",
        "title": title,
        "level": scrub(label(jp.get("title"))) or None,
        "employer": None,
        "place": scrub(label(addr, "addressLocality")) or None,
        "employment_type": label(jp.get("employmentType")) or None,
        "positions": n if isinstance(n, int) else None,
        "posted": local_day(jp.get("datePosted")),
        "closes": local_day(jp.get("validThrough")),
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(LOCAL).date().isoformat()
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    count = stated(body)
    code, xml = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}")
    refs = offers(xml)
    if not refs and count != 0:
        die(f"{SITEMAP}: no `/offre/` address — a misreading, not an empty board.")
    emitted, past, failed, unread, undated, partial = 0, 0, 0, 0, 0, []
    for ref in refs:
        if a.limit and emitted >= a.limit:
            break
        code, page = get(f"{BASE}/offre/{ref}")
        if code != 200:
            failed += 1
            continue
        jp = next(iter(postings(page)), None)
        r = record(jp, page, ref) if jp else None
        if r is None:
            unread += 1
            continue
        if r["closes"] and r["closes"] < today:
            past += 1
            continue
        undated += r["closes"] is None
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if failed:
        partial.append(f"{failed} offer page(s) did not answer 200")
    if unread:
        partial.append(f"{unread} offer page(s) with no readable JobPosting or heading")
    note(f"{emitted} offer(s) emitted. {len(refs)} listed by the sitemap, {past} past their `validThrough` "
         f"(today {today}, UTC+1), {undated} emitted with no `validThrough`.")
    if count is None:
        note("the list stated no «offres disponibles» — nothing to compare.")
    elif count == len(refs):
        note(f"the list states {count} offres disponibles — the sitemap lists as many.")
    else:
        note(f"the list states {count} offres disponibles — the sitemap lists **{len(refs)}**.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Fonds National de l'Emploi (Cameroon): every offer its sitemap lists, one JobPosting per page; no description, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("jobs", help="every offer the sitemap lists, read from its own page")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
