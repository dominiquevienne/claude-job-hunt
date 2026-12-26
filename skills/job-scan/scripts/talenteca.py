#!/usr/bin/env python3
"""Talenteca (Mexico) — the newest offers of the public job list `talenteca.com/empleos` (#2923).

  talenteca.py jobs [--limit N]

OFF BY DEFAULT: the publisher refuses automated access in writing, and names AI agents in the
same sentence (terms § A.6, quoted in `REFUSED`). The adapter sends nothing — not even for
`robots.txt` — until the user writes `boards.talenteca.terms_acknowledged: true` in their own
`config.yml` (owner's rule of 2026-12-10, #2273; Q48/Q51: the AI clause is said in the warning;
built under Q56, 2026-12-14: one reading to build an adapter that ships off).

THE LIST

`/empleos` is an Elm application. Its HTML carries the first page of the search as a script,
`window._tk_tamarin_job_ad_search_initial_payload = {…}`: `payload.search_response.
job_ads_results` with `total`, `total_pages` and `results` (20 offers). Each offer has `id`,
`title`, `official_company_name_or_default`, `city`, `region`, `country_code`, `category`,
`industry`, `monthly_min_salary` / `monthly_max_salary`, `published_at` (epoch milliseconds),
`job_ad_url`, `is_active` and `recruiter_is_test_account`. No pager link is in the HTML (the Elm
app builds it), and the adapter composes none.

Measured 2026-12-26 on the one page fetched while building this adapter: `total` 7 749,
`total_pages` 369, 20 results, all `mx`, all active, none from a test account. **No adapter run
was made against the host.**

A DECLARED SAMPLE: a run reads the 20 newest offers and prints them against the stated total; it
is never the board. An inactive offer or one from a test account is not emitted and is counted.
No description is carried. An e-mail address or a telephone number in a title is withheld and
declared (`contacts_withheld`).

PARTIAL (exit 6): an offer with no id, title or address on the host, or an empty result list
against a stated total above zero. A page with no payload is a misreading.

The rules (2026-12-25): `robots.txt` refuses `/postular`, `/acceder`, `/admin-console`,
`/api/v1/xml-feeds/*` and the blog's login to `*`; `/empleos` is permitted with `certain: True`.
No `Crawl-delay`, and a run makes one request.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.talenteca.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/empleos"
SOURCE_NAME = "Talenteca"

PAYLOAD = re.compile(r"window\._tk_tamarin_job_ad_search_initial_payload\s*=\s*(\{.*?\})\s*;?\s*</script>", re.S)
AD_URL = re.compile(r"^https://www\.talenteca\.com/anuncio\?j_id=[0-9a-f]+$")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: the 20 newest offers the list page carries — a declared sample.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}

REFUSED = {"board": "talenteca", "host": "www.talenteca.com", "by": "terms", "clause": "§ A.6",
           "says": "no usar ningún sistema automatizado ni manual (bots, scrapers, arañas, IA, Agentic AI, etc), "
                   "de manera directa o indirecta, para acceder, extraer datos o enviar contenido al Servicio",
           "means": "not to use any automated or manual system (bots, scrapers, spiders, AI, agentic AI, etc.), "
                    "directly or indirectly, to access, extract data from or send content to the Service",
           "note": "the clause names AI and agentic AI by name, and the next sentence forbids using the Site to "
                   "develop, train, tune or improve any third-party machine-learning model or AI system",
           "boards": {"www.talenteca.com": "talenteca", "talenteca.com": "talenteca"},
           "at": "https://www.talenteca.com/terminos-y-condiciones", "read": "2026-12-25"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[talenteca] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, parts.netloc)       # the FIRST line: before the rules file is asked for
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "es-MX,es;q=0.9"})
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


def results(html):
    """(total, results) of the embedded first page, or None when the page carries no payload."""
    m = PAYLOAD.search(html or "")
    if not m:
        return None
    try:
        r = json.loads(m.group(1))["payload"]["search_response"]["job_ads_results"]
    except (ValueError, KeyError, TypeError):
        return None
    total = r.get("total") if isinstance(r.get("total"), int) else None
    return total, [o for o in (r.get("results") or []) if isinstance(o, dict)]


def _s(v):
    return (re.sub(r"\s+", " ", v).strip() or None) if isinstance(v, str) else None


def day(ms):
    if not isinstance(ms, (int, float)) or isinstance(ms, bool):
        return None
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).date().isoformat()


def salary(o):
    lo, hi = o.get("monthly_min_salary"), o.get("monthly_max_salary")
    if not isinstance(lo, int) and not isinstance(hi, int):
        return None
    if lo == hi or not isinstance(hi, int):
        return f"MXN {lo:,} / month".replace(",", " ")
    if not isinstance(lo, int):
        return f"MXN {hi:,} / month".replace(",", " ")
    return f"MXN {lo:,}–{hi:,} / month".replace(",", " ")


def record(o):
    """One offer → a record, or None when it has no id, title or address on the host."""
    jid, title, url = _s(o.get("id")), _s(o.get("title")), _s(o.get("job_ad_url"))
    if not jid or not title or not url or not AD_URL.match(url):
        return None
    cc = _s(o.get("country_code"))
    place = ", ".join(p for p in (_s(o.get("city")), _s(o.get("region"))) if p) or None
    return declare({
        "source": "talenteca",
        "country": cc.upper() if cc and len(cc) == 2 else None,
        "ledger_id": f"talenteca:{jid}", "id": jid,
        "url": url,
        "title": scrub(title),
        "employer": scrub(_s(o.get("official_company_name_or_default"))) or None,
        "location": place,
        "category": _s(o.get("category")),
        "industry": _s(o.get("industry")),
        "salary": salary(o),
        "posted": day(o.get("published_at")),
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    got = results(body)
    if got is None:
        die(f"{LIST}: no search payload in {len(body or '')} characters — a misreading, not an empty board.",
            EXIT_PARTIAL)
    total, offers = got
    partial, unread, held, emitted = [], 0, 0, 0
    for o in offers:
        if o.get("is_active") is False or o.get("recruiter_is_test_account") is True:
            held += 1
            continue
        r = record(o)
        if r is None:
            unread += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if unread:
        partial.append(f"{unread} offer(s) with no id, title or address on the host")
    if not offers and total:
        partial.append(f"no offer in the payload against {total} stated")
    note(f"{emitted} offer(s) emitted, the newest {len(offers)} of {total if total is not None else 'an unstated number'} "
         f"stated — a declared sample, never the board; {held} inactive or from a test account.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Talenteca (Mexico): the newest offers of the public list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the 20 newest offers, a declared sample")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
