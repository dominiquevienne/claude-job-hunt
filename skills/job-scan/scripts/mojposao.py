#!/usr/bin/env python3
"""MojPosao (Alma Career) — the Bosnian portal `www.mojposao.ba` and the Croatian `www.mojposao.hr`, read through the search route their own front calls.

  mojposao.py list [--limit N] [--portal ba|hr]
  mojposao.py ad --id <uuid> [--portal ba|hr]

THE FRONT'S PROXY IS SHARED, AND A HEADER CHOOSES THE PORTAL

The Nuxt front calls `GET /api/proxy/jobs/search?page=N` (its bundle's
`baseURL: "/api/proxy"`) with an `x-app` header carrying the portal's domain.
**Without that header the same route on `www.mojposao.ba` answers for the
CROATIAN portal**: measured 2026-12-07 12:05 UTC, `total: 1081` over 11
pages, 377 of the 1 081 in Zagreb and «cijela Hrvatska» among the places.
With `x-app: mojposao.ba` it answers `total: 413`, `totalPages: 5`, Sarajevo
first — the same 413 the server-rendered search page carries in its store
(`pinia.jobs-search-store-normal.totalItems`). **The adapter always sends the
header, and prints the page's own count beside the API's**, so a proxy that
ignored it would be seen, not trusted.

**WHY NOT THE SITEMAP.** `sitemap-job-1.xml` lists 14 182 addresses with
lastmods back to 2025 — an archive, not the live list (the same finding as
the Croatian card, `mojposao.md`). `?page=N` on `/pretraga-poslova` serves
page one again; the pages beyond are the API's.

THE RECORD: the job uuid, title, the public address `/posao/<uuid>/<slug>`
(without the tracking query the cards add — the rules refuse several
`?source=` variants), employer, place, publication and closing dates,
salary when stated, the ad's format. Results come as groups (one employer,
several jobs); every job is its own record.

THE ADVERTISEMENT (`ad`) is `GET /api/proxy/jobs/<uuid>`: the text (`html`,
`description`, `requirements`, `benefits`), positions, work types,
education. The page carries no `JobPosting`. Contacts in the text pass the
scrub (#1238/#1321).

THE RULES (563 B): `*` `Allow: /`, a handful of `?source=` tracking variants
and `?utm_source` refused, `Crawl-delay: 1` — honoured by `_pace`.

**TWO PORTALS EXERCISED, ONE CARD EACH** (#1102): Bosnia (`--portal ba`,
card `mojposao-ba.md`) and **Croatia (`--portal hr`, card `mojposao.md`,
#1446)**: `www.mojposao.hr` with `x-app: mojposao.hr` answers `total: 1136`
over 12 pages on 2026-12-07 15:25 UTC, and its own search page's store states
1 136 the same minute — Kaufland Hrvatska, Zagreb first among the places.
The Croatian rules are the Bosnian ones (`Crawl-delay: 1`, a few `?source=`
variants refused).

Measured for #1511 (opened under #1365), 2026-12-07 11:58–12:08 UTC; the
Croatian instance for #1446 (opened under #1372), 15:22–15:30 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import math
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
from _withheld import withheld_a_contact, is_date
from _zero import empty_first_page
import _gated  # #1607: redirects follow only where the rules allow the target

# measured portals only — `x-app` is the domain the front sends; `country` is what the board serves
PORTALS = {
    "ba": {"host": "www.mojposao.ba", "app": "mojposao.ba", "country": "BA", "lang": "bs"},
    "hr": {"host": "www.mojposao.hr", "app": "mojposao.hr", "country": "HR", "lang": "hr"},   # #1446, 2026-12-07
}
NUXT_RE = re.compile(r'<script[^>]*id="__NUXT_DATA__"[^>]*>(.*?)</script>', re.S)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d", seven=True)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on 413 of
# the 413 jobs of the run of 2026-12-07 12:08 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mojposao] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def get(url, portal, accept="application/json"):
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    _PACES.setdefault(host, Pace(host, own=1.0)).wait()   # the rules write Crawl-delay: 1; Pace reads it
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": accept, "x-app": portal["app"], "Accept-Language": portal["lang"]})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def get_json(url, portal):
    code, body = get(url, portal)
    if code != 200:
        return code, None
    try:
        return code, json.loads(body)
    except ValueError:
        die(f"{url}: HTTP 200 and not JSON — {body[:120]!r}", EXIT_PARTIAL)


def nuxt_total(html):
    """`totalItems` of the server-rendered search store, decoded from `__NUXT_DATA__` (devalue)."""
    m = NUXT_RE.search(html or "")
    if not m:
        return None
    try:
        a = json.loads(m.group(1))
    except ValueError:
        return None
    def deref(i, hops=0):
        # a devalue slot is a value, or a `["Ref", i]` / `["ShallowRef", i]` wrapper around one
        v = a[i] if isinstance(i, int) and 0 <= i < len(a) else None
        if isinstance(v, list) and len(v) == 2 and v[0] in ("Ref", "ShallowRef", "Reactive", "ShallowReactive") and hops < 4:
            return deref(v[1], hops + 1)
        return v
    for v in a:
        if isinstance(v, dict) and "totalItems" in v and "totalPages" in v:
            t = deref(v["totalItems"])
            if isinstance(t, int) and not isinstance(t, bool):
                return t
    return None


def text(markup):
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", markup or "")
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", t)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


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


def th(n):
    return f"{n:,}".replace(",", " ")


def public_url(portal, ident, slug):
    return f"https://{portal['host']}/posao/{ident}/{urllib.parse.quote(slug or '-', safe='-')}"


def record(job, group, portal):
    org = job.get("organization") or group.get("organization") or {}
    # the Croatian portal writes `"organization": "incognito"` for an employer it keeps anonymous
    # (6 of 1 136 on 2026-12-07): no name to give, said by `employer_hidden`
    hidden = isinstance(org, str)
    if hidden:
        org = {}
    ident = job.get("id")
    return {
        "source": "mojposao", "country": portal["country"], "ledger_id": f"mojposao:{ident}", "id": ident,
        "url": public_url(portal, ident, job.get("slug")),
        "title": (job.get("title") or "").strip() or None,
        "employer": (org.get("name") or "").strip() or None,
        # a string in the search results, `{"summary": …}` in the job's own record
        "place": ((job.get("location") or {}).get("summary") if isinstance(job.get("location"), dict)
                  else (job.get("location") or "").strip()) or None,
        "posted": job.get("publishedAt"),
        "closes": job.get("endsAt"),
        "salary": job.get("salary"),
        "format": (job.get("format") or {}).get("name"),
        "external_url": job.get("externalDetailsUrl") or None,
        **({"employer_hidden": True} if hidden else {}),
    }


def cmd_list(a):
    portal = PORTALS[a.portal]
    base = f"https://{portal['host']}"
    rows, seen, raw, total, pages, page = [], set(), 0, None, None, 1
    while True:
        url = f"{base}/api/proxy/jobs/search" + (f"?page={page}" if page > 1 else "")
        code, d = get_json(url, portal)
        if code != 200 or not isinstance(d, dict):
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        groups = d.get("items") or []
        if page == 1:
            total, pages = d.get("total"), d.get("totalPages")
            if not groups:
                die(empty_first_page("mojposao", "", "job", where=url), EXIT_PARTIAL)
            if not isinstance(total, int) or not isinstance(pages, int):
                die(f"{url}: no `total`/`totalPages` — the API changed shape.", EXIT_PARTIAL)
        if not groups:
            break
        for g in groups:
            for j in g.get("jobs") or []:
                raw += 1
                if not j.get("id") or j["id"] in seen:
                    continue
                seen.add(j["id"])
                rows.append(record(j, g, portal))
        if page >= pages:
            break
        page += 1
    # the server-rendered search page's own count: the check that the header chose this portal
    code, html = get(f"{base}/pretraga-poslova", portal, accept="text/html")
    page_total = nuxt_total(html) if code == 200 else None
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    hidden = sum(1 for r in rows if r.get("employer_hidden"))
    if hidden:
        note(f"{hidden} job(s) whose employer the board keeps anonymous («incognito») — emitted, `employer_hidden`.")
    note(f"{raw} job(s) over {page} API page(s); **{len(rows)} distinct id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    n = len(rows)
    if n == total:
        note(f"{th(n)} emitted, the board states {th(total)} — equal.")
    else:
        note(f"{th(n)} emitted, the board states {th(total)} — {th(abs(total - n))} "
             + ("short" if total > n else "more than it states")
             + "; the list moves while it is walked.")
    if page_total is None:
        note("the search page states no count this run — the portal check is not made.")
    elif page_total != total:
        note(f"the search page of {portal['host']} states {th(page_total)}, the API {th(total)}: "
             "they part — the `x-app` header may no longer choose the portal.")
        sys.exit(EXIT_PARTIAL)
    else:
        note(f"the search page of {portal['host']} states {th(page_total)} too — the API answered for this portal.")


def cmd_ad(a):
    portal = PORTALS[a.portal]
    ident = a.id.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", ident):
        die(f"--id {a.id}: not a job uuid")
    url = f"https://{portal['host']}/api/proxy/jobs/{ident}"
    code, d = get_json(url, portal)
    if code == 404:
        die(f"{url}: HTTP 404", EXIT_GONE)
    if code != 200 or not isinstance(d, dict) or not d.get("id"):
        die(f"{url}: HTTP {code} and no job — gone, or the API changed shape.", EXIT_PARTIAL)
    rec = record(d, {}, portal)
    rec["employer"] = rec["employer"] or ((d.get("employer") or {}).get("name"))
    parts = [text(d.get(k)) for k in ("html", "description", "requirements", "benefits")]
    description, took = scrub("\n\n".join(p for p in parts if p) or None)
    rec.update({
        "active": bool(d.get("isActive")),
        "positions": [p.get("name") for p in [d.get("position")] + (d.get("additionalPositions") or []) if isinstance(p, dict) and p.get("name")],
        "work_types": d.get("workTypes") or [],
        "number_of_workers": d.get("numberOfWorkers"),
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    })
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="MojPosao (Alma Career) — the search route its own front calls, with the x-app header that chooses the portal; the search page's count is the check.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every live job of the portal — /api/proxy/jobs/search, 100 a page, to totalPages")
    s.add_argument("--limit", type=int)
    s.add_argument("--portal", choices=sorted(PORTALS), default="ba")
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one job, from /api/proxy/jobs/<uuid>")
    d.add_argument("--id", required=True)
    d.add_argument("--portal", choices=sorted(PORTALS), default="ba")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
