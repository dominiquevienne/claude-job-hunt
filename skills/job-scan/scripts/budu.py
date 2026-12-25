#!/usr/bin/env python3
"""Russia, Буду (`budu.jobs`) — IT and digital vacancies published by employers: every vacancy the sitemap lists, read
from its own page's JobPosting, against the count the list states (#2796).

  budu.py list [--limit N]

THE ROUTE (measured 2026-12-24): `/vacancies` states its count («Вакансии ( 24 )») and server-renders only the first 10;
the rest load behind «Показать еще» through the app's own calls, and `robots.txt` refuses `/rest/`. **The sitemap the rules
declare lists every vacancy** — 24 `/vacancy/<uuid>` addresses on 2026-12-24, the stated 24 — and each vacancy page carries
a JSON-LD `JobPosting`. So a run reads the list (for its count), the sitemap (for the addresses), then each vacancy page,
and says what it read against the count. Nothing is composed; the 7 774 company pages (`/c/<slug>`) of the sitemap are
never read, nor `/rest/`, `/hr/`, `/admin/`, `/candidate/`, `/cv/`.

THE RECORD (the page's JobPosting): id (the uuid), address, title, employer, the day posted, the day it is valid through,
the place (`addressLocality`, often null), the country as the posting names it («Россия» → RU; another name is kept as
printed and the country left null), the employment types given. **A vacancy past its `validThrough` is counted apart and not
emitted.**

THE TERMS: the footer's «Пользовательское соглашение» (`/docs/agreement`) and `/docs` both render «Страница не найдена» in a
tab (2026-12-23), after a data-centre restore the site's banner announces. `none-found`, which is not a permission; the
terms are to be read again (deferred task of 30.12). The rules open every path this script asks.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}

HOST = "budu.jobs"
BASE = f"https://{HOST}"
LIST = f"{BASE}/vacancies"
SITEMAP = f"{BASE}/sitemap.xml"
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
VACANCY = re.compile(re.escape(BASE) + r"/vacancy/(" + UUID + r")")
AGENTS = ("claude-user",)
COUNTRY = {"Россия": "RU"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[budu] {msg}", file=sys.stderr)


def asked(url):
    return url in (LIST, SITEMAP) or VACANCY.fullmatch(url or "") is not None


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not asked(url):
        die(f"{url}: not the list, the sitemap or a vacancy page — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,application/xml"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def stated(body):
    m = re.search(r"Вакансии</span><span[^>]*>(?:<!--[^>]*-->)*\((?:<!--[^>]*-->)*(\d{1,6})(?:<!--[^>]*-->)*\)",
                  re.sub(r' data-reactid="\d+"', "", body or ""))
    return int(m.group(1)) if m else None


def vacancies_in(sitemap):
    seen, out = set(), []
    for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap or ""):
        m = VACANCY.fullmatch(loc)
        if m and m.group(1) not in seen:
            seen.add(m.group(1))
            out.append(loc)
    return out


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(s or "")).strip() or None


def posting(body):
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', body or "", re.S):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


def day(s):
    try:
        return dt.date.fromisoformat((s or "")[:10]).isoformat()
    except ValueError:
        return None


def record(url, d):
    """`(record, why)`: why is None for a record, "broken" or "expired"."""
    ident = VACANCY.fullmatch(url).group(1)
    title, employer = text(d.get("title")), text((d.get("hiringOrganization") or {}).get("name"))
    posted, until = day(d.get("datePosted")), day(d.get("validThrough"))
    if not (title and employer and posted):
        return None, "broken"
    if until and until < dt.date.today().isoformat():
        return None, "expired"
    addr = ((d.get("jobLocation") or {}).get("address") or {}) if isinstance(d.get("jobLocation"), dict) else {}
    cname = text((addr.get("addressCountry") or {}).get("name")) if isinstance(addr.get("addressCountry"), dict) else None
    kinds = [k for k in (d.get("employmentType") or []) if isinstance(k, str) and k] if isinstance(d.get("employmentType"), list) else []
    return {"source": "budu", "ledger_id": f"budu:{ident}", "id": ident, "url": url, "title": title, "employer": employer,
            "posted": posted, "valid_through": until, "place": text(addr.get("addressLocality")), "country_named": cname,
            "country": COUNTRY.get(cname), "employment_types": kinds, "language": "ru"}, None


def cmd_list(a, get=fetch):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    said = stated(body)
    code, smap = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code}")
    urls = vacancies_in(smap)
    if not urls:
        die(f"{SITEMAP}: HTTP 200, no /vacancy/<uuid> address — the sitemap changed.")
    rows, apart = [], {}
    for url in urls[:a.limit] if a.limit else urls:
        code, page = get(url)
        d = posting(page) if code == 200 else None
        r, why = record(url, d) if d else (None, "gone" if code in (404, 410) else "broken")
        if r is None:
            apart[why] = apart.get(why, 0) + 1
        else:
            rows.append(r)
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    kept = ", ".join(f"{v} {k}" for k, v in sorted(apart.items()) if k != "broken")
    note(f"{len(rows)} vacancy(ies) read from {len(urls)} in the sitemap, against {said if said is not None else 'no'} stated by "
         f"the list" + (f"; counted apart and not emitted: {kept}" if kept else "")
         + (f" ({a.limit} asked under --limit)" if a.limit else "") + ".")
    if said is not None and not a.limit and said != len(urls):
        note(f"the sitemap lists {len(urls)} vacancies and the list states {said}: they disagree today.")
    if apart.get("broken"):
        note(f"{apart['broken']} vacancy page(s) did not read (no JobPosting, or no title, employer or day).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Russia, Буду (budu.jobs): IT and digital vacancies.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the sitemap lists, from its own page")
    s_.add_argument("--limit", type=int, help="read only the first N vacancy pages")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
