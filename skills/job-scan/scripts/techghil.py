#!/usr/bin/env python3
"""TECHGHIL — Agence nationale pour l'emploi (`network.techghil.mr`, Mauritania): the public
employment agency's offers still open, through the query its own job page sends.

  techghil.py jobs [--limit N]

THE ROUTE IS THE PAGE'S OWN QUERY

`techghil.mr` links its offers to `network.techghil.mr/fr/jobs` («2 482 offres sont
ouvertes en ce moment, les plus récentes d'abord», 2026-12-08), a page built on HrFlow.ai.
The browser reads them from the agency's OWN proxy, `/api/hrflow/jobs/`, with the
parameters its bundle writes for the browse view: `board_keys` (a JSON list), empty
`tags_included`, `names` and `text_keywords`, `limit=24`, `page=N`, `sort_by=created_at`,
`order_by=desc`, `status=true`, and one header, `x-agent-token`.

THE HEADER (owner, 2026-12-21, Q78: «oui»)

The adapter may send the `x-agent-token` header the page writes as a literal in its own
bundle, to the agency's proxy only. **Its value is never written in this repository.** On
every run it is read from the scripts `/fr/jobs` names, in the page's order: the one that
spells the header's name, and the one whose tenant configuration (`message:"Tenant
configuration",data:{key:<name>`) names the literal `<name>="…"`. Found on 2026-12-21 in
the 18th (configuration) and 20th (header) of 37 scripts. The configuration the page itself serves
carries the same word; the two must agree, or nothing is sent. Missing either → exit 6,
the proxy never asked. The value is never printed.

**No secret is sent, because the page sends none.** The HrFlow key stays on the agency's
server (the page's configuration says only `has_secret_key: true`); no cookie, no account.
`board_keys` are read from that configuration, served in `/fr/jobs`, ON EVERY RUN.

THE CERTIFICATE

The host sends its leaf twice and no intermediate (2026-12-08). Browsers fetch the missing
one; urllib cannot. `_tls` supplies the one the leaf's own AIA names, for this host only,
with verification intact (#104, #1808).

WHAT IS OPEN

The answer states `meta.total` (2 482 on 2026-12-08), the number the page prints as «N offres
sont ouvertes», and `meta.maxPage` (104). «Open» is the agency's word; the site's own date
facets put 576 of them within six months. So each offer's own
`techghil_date_limite` decides: **an offer past its deadline is never emitted**, one
without a deadline is counted and not emitted, and so is one whose `techghil_etat_offre`
is not «Validée» (all 24 of page 1 were, 2026-12-08). The walk reads every page the answer
names (≈ 104 requests, 2 s apart, about 4 minutes): the list is sorted by creation, not by
deadline, so no early stop is safe.

The rules (read through `_tls`, 2026-12-08): `User-Agent: *`, `Allow: /`,
`Disallow: /dashboard`. No `Crawl-delay`: 2 s are ours.

EACH OFFER

The key, the agency's reference and offer number, the title, the address the agency gives
(`techghil.mr/offres/show/…`), the employer, the place, the wilaya, the contract, the
number of posts, the publication date and the deadline, and whether the agency marks the
offer as external. The description (`summary`, `html`) is the employer's text: COUNTED,
never copied, so no contact is carried.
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
import _tls    # #1808: the intermediate this host forgets to send

HOST = "network.techghil.mr"
PAGE = f"https://{HOST}/fr/jobs"
API = f"https://{HOST}/api/hrflow/jobs/"
PAGE_SIZE = 24                                  # the page's own `limit`
HEADER = "x-agent-token"
CHUNK_RE = re.compile(r'<script[^>]*\bsrc="(/_next/static/chunks/[A-Za-z0-9_%.\[\]/-]+\.js)"')
TENANT_RE = re.compile(r'message:"Tenant configuration",data:\{key:([A-Za-z_$][\w$]*)[,}]')
VALUE_SHAPE = r'"([a-z0-9_-]{2,40})"'

OPEN_STATE = "Validée"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1808: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# offer emitted. **SCOPE: the offers whose own deadline is today or later, every page read.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[techghil] {msg}", file=sys.stderr)


_PACE = Pace(HOST, own=2.0)


def _robots_gate(url):
    """The rules first, then the pace: one seam, so a bench can stub both."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    _PACE.wait()


def _ours(url):
    """The three kinds of address the page itself asks, and nothing else."""
    s = urllib.parse.urlsplit(url)
    if s.scheme != "https" or s.netloc != HOST:
        return False
    if url == PAGE:
        return True
    if s.path == urllib.parse.urlsplit(API).path:
        return bool(s.query)
    return not s.query and bool(re.fullmatch(r"/_next/static/chunks/[A-Za-z0-9_%.\[\]/-]+\.js", s.path))


def request(url, headers=None):
    """Every request of a run goes through here: the address first, then the rules and the pace."""
    if not _ours(url):
        die(f"{url}: not the page, one of its scripts or its own query — never sent")
    return fetch(url, headers)


def fetch(url, headers=None):
    _robots_gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/json, text/html;q=0.9",
        "Accept-Language": "fr-FR,fr;q=0.9,ar;q=0.8", **(headers or {})})
    try:
        with _gated.urlopen(req, timeout=60,
                            context=_tls.context_for(urllib.parse.urlsplit(req.full_url).netloc)) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def chunks(page):
    """The scripts the page names, in its own order, each once."""
    out = []
    for path in CHUNK_RE.findall(page):
        if path not in out:
            out.append(path)
    return out


def bundle_token(get, page):
    """(value, scripts read, why) — the header's value as the page's own bundle writes it."""
    value, named, n = None, False, 0
    for path in chunks(page):
        code, js = get(f"https://{HOST}{path}")
        n += 1
        if code != 200:
            continue
        named = named or f'"{HEADER}"' in js
        if value is None:
            m = TENANT_RE.search(js)
            if m:
                lit = re.search(r"(?<![\w$])" + re.escape(m.group(1)) + "=" + VALUE_SHAPE, js)
                value = lit.group(1) if lit else None
        if value and named:
            return value, n, None
    why = ("no script names the header" if not named else
           "no script carries the tenant configuration's literal")
    return None, n, why


def configuration(page):
    """(board_keys, tenant) from the configuration `/fr/jobs` serves, or (None, None)."""
    flat = page.replace('\\"', '"')
    at = flat.find('"credentials":{')
    if at < 0:
        return None, None
    keys = re.search(r'"board_keys":(\[[^\]]*\])', flat[at:at + 2000])
    head = flat[max(0, at - 600):at]
    tenant = re.findall(r'"data":\{"key":"([a-z0-9_-]+)"', head)
    try:
        board = json.loads(keys.group(1)) if keys else None
    except ValueError:
        board = None
    return (board or None), (tenant[-1] if tenant else None)


def query(board, n):
    return API + "?" + urllib.parse.urlencode({
        "board_keys": json.dumps(board), "tags_included": "[]", "names": "[]",
        "text_keywords": "[]", "limit": str(PAGE_SIZE), "page": str(n),
        "sort_by": "created_at", "order_by": "desc", "status": "true"})


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def tags(job):
    return {t.get("name"): t.get("value") for t in (job.get("tags") or []) if isinstance(t, dict)}


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(v or ""))
    return m.group(1) if m else None


def record(job):
    key, title = job.get("key"), text(job.get("name"))
    if not key or not title or not job.get("url"):
        return None
    t = tags(job)
    loc = job.get("location") if isinstance(job.get("location"), dict) else {}
    try:
        posts = int(t.get("techghil_nbr_recrute"))
    except (TypeError, ValueError):
        posts = None
    return {
        "source": "techghil", "country": "MR",
        "ledger_id": f"techghil:{key}", "id": key, "url": job["url"],
        "title": title,
        "reference": job.get("reference") or None,
        "employer": text(t.get("techghil_employeur")) or None,
        "location": text(loc.get("text")) or None,
        "wilaya": text(t.get("techghil_wilaya")) or None,
        "contract": text(t.get("techghil_type_contrat")) or None,
        "posts": posts,
        "posted": day(t.get("techghil_date_publication")) or day(job.get("created_at")),
        "closes": day(t.get("techghil_date_limite")),
        "external": str(t.get("techghil_is_offre_externe")) == "True",
        "state": t.get("techghil_etat_offre"),
        # the employer's text: counted, never copied
        "description_chars": len(text(job.get("summary"))) + len(text(job.get("html"))),
    }


def cmd_jobs(a, get=request, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    code, page = get(PAGE)
    if code != 200:
        die(f"{PAGE}: " + (f"HTTP {code}" if code else f"no answer ({page})"))
    board, tenant = configuration(page)
    if not board or not tenant:
        die(f"{PAGE}: no `board_keys` or tenant in the page's configuration — the page changed; "
            f"a misreading, not an empty board.", EXIT_PARTIAL)
    token, read, why = bundle_token(get, page)
    if not token:
        die(f"{PAGE}: {why} ({read} of the page's {len(chunks(page))} script(s) read) — the `{HEADER}` value "
            f"is read from the page's own bundle on every run (Q78); without it the proxy is not asked.",
            EXIT_PARTIAL)
    if token != tenant:
        die(f"{PAGE}: the bundle's `{HEADER}` literal and the tenant the page's configuration serves "
            f"differ — the page changed; nothing sent to the proxy.", EXIT_PARTIAL)
    note(f"`{HEADER}` read from the page's own bundle ({read} script(s) read); its value is not printed.")
    rep = {"total": None, "last": None, "pages": 0, "seen": 0, "expired": 0, "undated": 0,
           "not_validated": 0, "unreadable": 0, "failed": None}
    seen, emitted, n = set(), 0, 1
    while True:
        url = query(board, n)
        code, body = get(url, {HEADER: token})
        if code is None:
            code, body = get(url, {HEADER: token})
        try:
            d = json.loads(body) if code == 200 else None
        except ValueError:
            d = None
        jobs = (d or {}).get("data", {}).get("jobs") if isinstance((d or {}).get("data"), dict) else None
        if d is None or not isinstance(jobs, list):
            rep["failed"] = f"page {n}: " + (f"HTTP {code}" if code != 200 else "not the answer's shape")
            if n == 1:
                die(f"{url.split('?')[0]} {rep['failed']}", EXIT_PARTIAL if code == 200 else EXIT_BROKEN)
            break
        meta = d.get("meta") or {}
        if rep["total"] is None:
            rep["total"], rep["last"] = meta.get("total"), meta.get("maxPage")
        rep["pages"] += 1
        new = 0
        for job in jobs:
            rec = record(job) if isinstance(job, dict) else None
            if rec is None:
                rep["unreadable"] += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            new += 1
            if rec["state"] != OPEN_STATE:
                rep["not_validated"] += 1
                continue
            if rec["closes"] is None:
                rep["undated"] += 1
                continue
            if rec["closes"] < today:
                rep["expired"] += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if not new or not jobs or (rep["last"] and n >= rep["last"]) or (a.limit and emitted >= a.limit):
            break
        n += 1
    rep["seen"] = len(seen)
    short = (rep["last"] or 0) - rep["pages"] if not a.limit else 0
    note(f"{emitted} offer(s) emitted, deadline today ({today}) or later, against {rep['total']} the page "
         f"shows as «ouvertes» (the answer's `meta.total`) over "
         f"{rep['last']} page(s); {rep['pages']} page(s) read, {rep['seen']} distinct: "
         f"{rep['expired']} past their own deadline, {rep['undated']} without one, "
         f"{rep['not_validated']} not «{OPEN_STATE}» (none of these emitted), {rep['unreadable']} unreadable"
         + (f"; stopped: {rep['failed']}" if rep["failed"] else "")
         + (f". **{short} page(s) the answer names were not read.**" if short > 0 else "."))
    if rep["unreadable"] or rep["failed"] or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="TECHGHIL (Mauritania)'s open offers, through its job page's own query.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the offers whose deadline is today or later, every page read")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
