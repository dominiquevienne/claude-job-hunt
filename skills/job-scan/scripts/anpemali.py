#!/usr/bin/env python3
"""ANPE Mali (`anpe-mali.org`), Mali's public employment service (#1928): the adverts its own
list shows, each read for the EARLIEST closing date it states.

  anpemali.py jobs [--limit N]

THE LIST IS THE PAGE'S OWN ENDPOINT. `/offres-demploi/` is WP Job Manager rendered by script.
Its config writes `ajax_url: /jm-ajax/%%endpoint%%/`, and its own `ajax-filters.js` fills the
endpoint with `get_listings`, POSTs it, and reads `found_jobs` / `max_num_pages`; the page
writes `data-per_page="10"`. All read on 2026-12-09, none composed. The walk goes to
`max_num_pages`, and a short page before it is a gap (exit 6).

THE DEADLINE WRITTEN IN THE TEXT COMES BEFORE THE FIELD. The advert read on 2026-12-09
(«RÉCEPTIONNISTE (HF)», GROUPE SABA) carries `validThrough: 2027-01-08` in its JobPosting,
and «Date limite de candidature : 31 décembre 2026» in its description: the field is the
platform's expiry, the text is the employer's deadline. So the text is ALWAYS read, inside
`div.job_description` only (never a neighbour's date), and the closing date is the EARLIEST of
the field and every deadline written there (`date limite`, `au plus tard`, `clôture`, in
«31 décembre 2026» or «31/12/2026» form). Both are carried. An expired advert is never
emitted; one with no date anywhere is emitted with `closes: None` and counted.

The list mixes things that are not jobs (a supplier-database notice, a consultancy for works,
2026-12-09): they are emitted as the board lists them, and the card says so.

No advert body is carried, so no contact is carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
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

BOARD, COUNTRY = "anpe-mali", "ML"
BASE = "https://anpe-mali.org"
LIST = BASE + "/jm-ajax/get_listings/"
PER_PAGE = 10
ADVERT = re.compile(r'href="(https://anpe-mali\.org/poste/[^"/?#]+/)"')
LDJSON = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
DESCRIPTION = re.compile(r'(?s)<div class="job_description">(.*?)</div>\s*(?:<div class="job_application|<!--|</div>)')
KEY = r"(?:date\s+limite|au\s+plus\s+tard|cl[ôo]ture)"
WORDS = re.compile(KEY + r"\D{0,60}?(\d{1,2})(?:er)?\s+([a-zéû]+)\s+(\d{4})", re.I)
DIGITS = re.compile(KEY + r"\D{0,60}?(\d{1,2})[/.](\d{1,2})[/.](\d{4})", re.I)
MOIS = {m: i for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
                                    "août", "septembre", "octobre", "novembre", "décembre"), 1)}
MOIS.update({"fevrier": 2, "aout": 8, "decembre": 12})

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1928: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-09:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

_PACE = Pace("anpe-mali.org", own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)


def fetch(url, form=None):
    gate(url)
    _PACE.wait()
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    headers = {"User-Agent": UA, "Accept-Language": "fr-ML,fr;q=0.9",
               "Accept": "application/json" if form is not None else "text/html"}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        with _gated.urlopen(urllib.request.Request(wire_url(url), data=data, headers=headers), timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def label(v, key="name"):
    if isinstance(v, list):
        v = v[0] if v else None
    if isinstance(v, dict):
        v = v.get(key)
    return text(str(v)) if v not in (None, "") else None


def day(s):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s or "")
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None


def written(page):
    """Every deadline written in the advert's own description, the earliest, or None."""
    m = DESCRIPTION.search(page)
    if not m:
        return None
    t = text(m.group(1))
    found = []
    for d, mo, y in WORDS.findall(t):
        if mo.lower() in MOIS:
            try:
                found.append(datetime.date(int(y), MOIS[mo.lower()], int(d)).isoformat())
            except ValueError:
                pass
    for d, mo, y in DIGITS.findall(t):
        try:
            found.append(datetime.date(int(y), int(mo), int(d)).isoformat())
        except ValueError:
            pass
    return min(found) if found else None


def posting(page):
    for block in LDJSON.findall(page):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for x in (d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []):
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def record(url, page):
    p = posting(page)
    if not p or not label(p.get("title")):
        return None
    valid, in_text = day(label(p.get("validThrough"))), written(page)
    dates = [d for d in (valid, in_text) if d]
    loc = p.get("jobLocation")
    loc = loc[0] if isinstance(loc, list) and loc else loc
    addr = loc.get("address") if isinstance(loc, dict) else None
    slug = url.rstrip("/").rsplit("/", 1)[-1]
    return {"source": BOARD, "country": COUNTRY, "ledger_id": f"{BOARD}:{slug}", "id": slug, "url": url,
            "title": label(p.get("title")), "company": label(p.get("hiringOrganization")),
            "place": label(addr, "addressLocality") if isinstance(addr, dict) else label(addr),
            "posted": day(label(p.get("datePosted"))), "closes": min(dates) if dates else None,
            "valid_through_ldjson": valid, "closes_in_text": in_text}


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    urls, pages, last, failed = [], 0, None, []
    page = 1
    while last is None or page <= last:
        code, body = get(LIST, {"per_page": PER_PAGE, "orderby": "featured", "order": "DESC", "page": page})
        try:
            d = json.loads(body) if code == 200 else None
        except ValueError:
            d = None
        if not isinstance(d, dict) or "max_num_pages" not in d:
            failed.append(f"page {page}: " + (f"HTTP {code}" if code else f"no answer ({body})") if not d else f"page {page}: no `max_num_pages`")
            if last is None:
                die(f"{LIST}: " + "; ".join(failed), EXIT_PARTIAL)
            page += 1
            continue
        last = last or int(d["max_num_pages"])
        pages += 1
        got = list(dict.fromkeys(ADVERT.findall(d.get("html") or "")))
        if not got or (page < last and len(got) < PER_PAGE):
            failed.append(f"page {page}: {len(got)} advert(s) of {PER_PAGE}")
        urls += [u for u in got if u not in urls]
        page += 1
    emitted = expired = undated = 0
    bad = []
    for u in urls:
        if a.limit and emitted >= a.limit:
            break
        code, body = get(u)
        rec = record(u, body) if code == 200 else None
        if rec is None:
            bad.append(f"{u} ({'HTTP %s' % code if code != 200 else 'no JobPosting with a title'})")
            continue
        if rec["closes"] is None:
            undated += 1
        elif rec["closes"] < today:
            expired += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{pages} of {last} list page(s) read, {len(urls)} advert(s) listed: {emitted} emitted, {expired} past "
         f"their closing date (not emitted), {undated} without one (emitted), {len(bad)} unreadable"
         + (": " + "; ".join(bad[:5]) if bad else "") + (". Gaps: " + "; ".join(failed) if failed else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ANPE Mali: the open adverts of its own list, at their earliest stated date.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the list shows, none past its closing date")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
