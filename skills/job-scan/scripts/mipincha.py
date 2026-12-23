#!/usr/bin/env python3
"""Mi Pincha (`mipinchacuba.com`, Cuba): the board's own job API, as its `/jobs` page asks it. Issue #2736.

  mipincha.py list [--limit N]

THE TERMS (`/legal`, «Aviso Legal», linked from `/`, read 2026-12-22): «Se permite su uso personal, pero no su
reproducción comercial sin autorización previa». `/terms` (same day) is about accounts and postings. Nothing names
robots, scraping or automated means: `personal-use`, the board runs (`shared/reading-terms.md`).

THE RULES: `robots.txt` answers 404 (2026-12-22): no rules, for certain. No crawl delay; 2 s is ours. Claude-User.

THE LIST: `/jobs` is drawn by its own script, which asks `GET /backend/jobs/explore?page=N` (the form's filters are
added only when the user fills them; the adapter sends none) and gets `{"success": true, "data": {"jobs": [...],
"total": T, "page": N, "limit": 30, "total_pages": P}}` — 36 jobs, 2 pages on 2026-12-22. The walk reads pages 1 to
`total_pages`; the witness is `total`, met when the distinct ids read equal it. A job whose `status` is not `active`, or
whose `expires_at` is past, is counted and not emitted; one posted more than 60 days ago is emitted and counted as
likely stale.

THE RECORD: the id and the job page (`/job?id=N`), title, employer (and whether the board verified it), place,
category, industry, contract, modality, openings, salary and currency when stated, posted, expires. **Withheld:** the
employer's e-mail (`company_email`, a contact), and the gender and age the advert prefers (#183): they leave the record
and are named in `withheld_fields` when the job carried one; «Cualquiera» (any) is no preference, and
not named (24 of 30 genders, 23 of 30 ages on page 1, 2026-12-22). The description is not emitted; its length is.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "mipinchacuba.com"
BASE = f"https://{HOST}"
API = f"{BASE}/backend/jobs/explore"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 40
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
DROPPED = (("company_email", "company.email"), ("gender_preference", "gender"), ("age_range", "age"))
ANY = {"cualquiera", "indistinto"}   # «any»: the advert states no preference, and nothing is withheld
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mipincha] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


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
    if (parts.scheme != "https" or parts.netloc != HOST or parts.path != "/backend/jobs/explore" or parts.fragment
            or not re.fullmatch(r"page=[1-9]\d*", parts.query)):
        die(f"{url}: only {API}?page=N is asked — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def clean(v):
    v = re.sub(r"\s+", " ", str(v)).strip() if v is not None else ""
    return v or None


def day(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(v or ""))
    return m.group(1) if m else None


def record(j):
    """The job's record, or None when it has no id or title."""
    jid, title = j.get("id"), clean(j.get("title"))
    if not isinstance(jid, int) or not title:
        return None
    took = sorted(name for key, name in DROPPED if clean(j.get(key)) and clean(j.get(key)).casefold() not in ANY)
    r = {"source": "mipincha", "country": "CU", "ledger_id": f"mipincha:{jid}", "id": str(jid),
         "url": f"{BASE}/job?id={jid}", "title": title, "employer": clean(j.get("company_name")),
         "employer_verified": bool(j.get("company_verified")), "place": clean(j.get("location")),
         "category": clean(j.get("category")), "industry": clean(j.get("industry")),
         "contract": clean(j.get("employment_type")), "modality": clean(j.get("modality")),
         "openings": j.get("positions") if isinstance(j.get("positions"), int) else None,
         "salary": clean(j.get("salary")), "currency": clean(j.get("currency")) if clean(j.get("salary")) else None,
         "posted": day(j.get("created_at")), "expires": day(j.get("expires_at")),
         "description_chars": len(clean(j.get("description")) or ""), "withheld_fields": took}
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    on = today().isoformat()
    seen, emitted, gone, stale, undated, bad, failed = set(), 0, 0, 0, 0, 0, []
    total = pages = None
    n = 1
    while n <= (pages or 1) and n <= MAX_PAGES:
        url = f"{API}?page={n}"
        code, body = request(url)
        try:
            doc = json.loads(body) if code == 200 else None
        except ValueError:
            doc = None
        data = doc.get("data") if isinstance(doc, dict) and doc.get("success") is True else None
        if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
            if n == 1:
                die(f"{url}: HTTP {code}, no job list in the answer — INDETERMINATE, not a zero.", EXIT_PARTIAL)
            failed.append(f"page {n} ({code})")
            n += 1
            continue
        if total is None:
            total, pages = data.get("total"), data.get("total_pages")
            if not isinstance(total, int) or not isinstance(pages, int):
                die(f"{url}: the answer states no total or no page count — INDETERMINATE.", EXIT_PARTIAL)
        for j in data["jobs"]:
            r = record(j) if isinstance(j, dict) else None
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if j.get("status") != "active" or (r["expires"] and r["expires"] < on):
                gone += 1
                continue
            if not r["posted"]:
                undated += 1
            elif (today() - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
                stale += 1                       # emitted all the same, and said: the rule for weak boards
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        n += 1
    note(f"«total {total}» stated over {pages} page(s); {len(seen)} distinct read: {emitted} emitted, {gone} not active "
         f"or past their expiry (not emitted), {stale} posted more than {STALE_DAYS} days ago (likely stale), "
         f"{undated} with no date, {bad} job(s) that do not read")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if pages > MAX_PAGES:
        note(f"stopped at {MAX_PAGES} of {pages} pages")
    if len(seen) + bad != total:
        note(f"read {len(seen) + bad} against {total} stated: the run is not whole")
    if failed or bad or pages > MAX_PAGES or len(seen) + bad != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Mi Pincha — the board's job API, every page. Issue #2736.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every active job; the expired counted, the stale said")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
