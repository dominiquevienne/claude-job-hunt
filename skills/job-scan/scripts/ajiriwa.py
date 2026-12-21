#!/usr/bin/env python3
"""Ajiriwa (`www.ajiriwa.net`, Tanzania): the job list `/browse-jobs`, page after page as the page itself
writes the next one, then each advert's own JobPosting. Issue #2607.

  ajiriwa.py list [--limit N]

THE RULES: `*` allows `/` and refuses accounts, `/api/` and `/search?*`; no agent is named, so the request
goes out under Claude-User. `/browse-jobs?page=N` is allowed, and it is never composed: each page writes its
`rel="next"` link, which is followed until a page writes none.

THE TERMS: `/` links no terms of use, only a privacy policy, which has no clause on automated access
(read 2026-12-20).

THE ROUTE: `/` writes `/browse-jobs`. A list page shows «N results» and 10 cards, each linking its advert
(`/view-job/<slug>`) with a relative age only («18 hours ago»), so each advert page is read for its JSON-LD
`JobPosting`: `identifier.value`, `title`, `hiringOrganization.name`, `jobLocation`, `employmentType`,
`datePosted`, `validThrough`. The description is never read into the record.

An advert past its `validThrough` is set aside and counted. An advert with no readable JobPosting makes the
run partial. `--limit N` stops reading once N records are emitted.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.ajiriwa.net"
BASE = f"https://{HOST}"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
LIST_RE = re.compile(r'href="(?:https://www\.ajiriwa\.net)?(/browse-jobs)"')
NEXT_RE = re.compile(r'<a href="(https://www\.ajiriwa\.net/browse-jobs\?page=\d+)" rel="next"')
ADVERT_RE = re.compile(r'href="(?:https://www\.ajiriwa\.net)?/view-job/([A-Za-z0-9-]+)"')
STATED_RE = re.compile(r'\bof\s*(?:<span[^>]*>)?\s*([\d,]+)\s*(?:</span>)?\s*results\b')
LD_RE = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ajiriwa] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=1.5)).wait()   # no Crawl-delay written; 1.5 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def list_page(markup):
    """A list page → (advert slugs in order, the next page's address as written or None, the stated count)."""
    seen, slugs = set(), []
    for s in ADVERT_RE.findall(markup or ""):
        if s not in seen:
            seen.add(s)
            slugs.append(s)
    nxt = NEXT_RE.search(markup or "")
    stated = STATED_RE.search(markup or "")
    return slugs, htmlmod.unescape(nxt.group(1)) if nxt else None, int(stated.group(1).replace(",", "")) if stated else None


def job_posting(markup):
    """An advert page → its JSON-LD JobPosting dict, or None."""
    for block in LD_RE.findall(markup or ""):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for x in d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []:
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def day(stamp):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", stamp or "")
    return m.group(1) if m else None


def place_of(loc):
    locs = loc if isinstance(loc, list) else [loc] if isinstance(loc, dict) else []
    names, countries = [], []
    for l in locs:
        addr = (l or {}).get("address") or {}
        if isinstance(addr, dict):
            if addr.get("addressLocality"):
                names.append(addr["addressLocality"].strip())
            c = addr.get("addressCountry")
            c = c.get("name") if isinstance(c, dict) else c
            if c:
                countries.append(str(c).strip())
    return ", ".join(dict.fromkeys(names)) or None, (countries[0] if countries else None)


def record(slug, jp):
    """A JobPosting → the record, or None when it cannot be named. The advert's own fields; no description."""
    ident = jp.get("identifier")
    rid = ident.get("value") if isinstance(ident, dict) else ident
    title = (jp.get("title") or "").strip()
    if not rid or not title:
        return None
    place, country = place_of(jp.get("jobLocation"))
    et = jp.get("employmentType")
    return {
        "source": "ajiriwa", "country": (country or "TZ").upper(),
        "ledger_id": f"ajiriwa:{rid}", "id": str(rid), "title": htmlmod.unescape(title),
        "employer": htmlmod.unescape(((jp.get("hiringOrganization") or {}).get("name") or "").strip()) or None,
        "place": place, "contract": ", ".join(et) if isinstance(et, list) else et,
        "posted": day(jp.get("datePosted")), "closes": day(jp.get("validThrough")),
        "url": f"{BASE}/view-job/{slug}",
    }


def cmd_list(a):
    today = datetime.date.today().isoformat()
    code, root = request(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}", EXIT_PARTIAL)
    m = LIST_RE.search(root)
    if not m:
        die(f"{BASE}/: 200 but no `/browse-jobs` is written — the page changed; not an empty board", EXIT_PARTIAL)
    url, stated, pages, slugs, seen = BASE + m.group(1), None, 0, [], set()
    emitted = closed = bad = 0
    while url and not (a.limit and emitted >= a.limit):
        code, page = request(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        found, nxt, n = list_page(page)
        stated = stated if stated is not None else n
        pages += 1
        if not found and pages == 1:
            die(f"{url}: 200 but no advert is written — the page changed; not an empty board", EXIT_PARTIAL)
        for slug in found:
            if slug in seen or (a.limit and emitted >= a.limit):
                continue
            seen.add(slug)
            adv = f"{BASE}/view-job/{slug}"
            code, body = request(adv)
            jp = job_posting(body) if code == 200 else None
            r = record(slug, jp) if jp else None
            if r is None:
                bad += 1
                note(f"{adv}: HTTP {code}, no readable JobPosting")
                continue
            if r["closes"] and r["closes"] < today:
                closed += 1
                continue
            print(json.dumps(r, ensure_ascii=False), flush=True)
            emitted += 1
        url = nxt
    note(f"{emitted} emitted from {len(seen)} adverts on {pages} list pages, of the {stated} stated; "
         f"{closed} past their closing date, {bad} that do not read"
         + ("" if not url else f"; stopped at --limit {a.limit}, the next page is not read"))
    note("no description is read into a record; the list's own `rel=next` is followed, no address is composed.")
    if bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ajiriwa (Tanzania) — /browse-jobs page by page, then each advert's JobPosting. Issue #2607.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="`/`, the list pages it writes, then each advert (1 request each)")
    s.add_argument("--limit", type=int, help="stop once N records are emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
