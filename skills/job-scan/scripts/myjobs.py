#!/usr/bin/env python3
"""MyJobs (`myjobs.ge`, Georgia — a national job board run by TNET): the newest ads from the
public list its own client calls — **never the description, never an e-mail address**.

  myjobs.py list [--pages N] [--limit N]

THE ADDRESS, read from the site's client bundle (`/_next/static/chunks/…js`, 2026-12-09):
`API_URL:"https://api.myjobs.ge/api"`, requests built as `API_URL + "/" + lang + path`,
`getVacanciesSearch` → `GET /public/vacancies`. `/public/vacancies/<id>/view` increments the
ad's view count and is never called. The ad page is `https://myjobs.ge/ka/vacancy/<id>`
(`/en/vacancy/<id>` redirects to a 404).

THE RULES: `myjobs.ge/robots.txt` answers 404 — a certain absence of rules;
`api.myjobs.ge/robots.txt` is `User-agent: *` / `Disallow:` — nothing refused.

THE PAGE: `data[]` (10) and `meta` {current_page, last_page, per_page, total}. An ad carries
id, title, company {brand_name, …, vacancy_email, user_id}, recruiter_company_name,
category_data, country {title, city}, employment_type, job_type, hire_types,
experience_levels, salary_* with show_salary, created_at, duration, status, is_international —
and the description (HTML) and `vacancy_emails`. The first page held 27 e-mail addresses.

THE RECORD — an allow-list: id, url, title and employer (scrubbed of telephones and e-mail
addresses), category, sub-category, city, country, employment type, job type, hire types,
experience levels, salary (only when `show_salary` is set), published (date only),
`duration_days` as the board states it, international. An ad whose status is not `active` is
counted, not emitted.

THE WITNESS: `meta.total` printed beside the pages read — never this run's denominator.

Measured for #1899, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "api.myjobs.ge"
API = "https://api.myjobs.ge/api/en/public/vacancies?page={}"
AD = "https://myjobs.ge/ka/vacancy/{}"
RETRY_WAIT = 10
sleep = time.sleep
ID = re.compile(r"^\d{1,12}$")
DAY = re.compile(r"^(\d{4}-\d{2}-\d{2})T")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d", seven=False)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


REFUSED = {"board": "myjobs-ge", "host": "myjobs.ge", "by": "terms", "clause": "article 19",
           "says": "აკრძალვა ვრცელდება მონაცემთა შეგროვების ნებისმიერ მეთოდზე, რაც მოიცავს, მაგრამ არ შემოიფარგლება: "
                   "ნებისმიერი სახის რობოტის (robot), ვებ-ობობას (spider), სკრეპერის (scraper), ქროულერის (crawler) ან სხვა "
                   "ავტომატური მოწყობილობის, ალგორითმისა თუ პროგრამის გამოყენებას მონაცემების მოსაპოვებლად (Data Scraping / "
                   "Web Crawling / Data Extraction).",
           "means": "the prohibition covers any method of collecting data, including but not limited to any robot, spider, "
                   "scraper, crawler or other automatic device, algorithm or program used to obtain data",
           "at": "https://auth.tnet.ge/ka/rules", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[myjobs] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def page_of(body):
    """The answer if it carries `data[]`, else None."""
    try:
        d = json.loads(body)
    except (ValueError, TypeError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get("data"), list) else None


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(v):
    if not isinstance(v, str):
        return None
    v = v.strip()
    return v or None


def count(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def strings(v):
    return [x for x in v if isinstance(x, str) and x] or None if isinstance(v, list) else None


def record(a):
    aid = a.get("id")
    aid = str(aid) if isinstance(aid, (str, int)) else None  # True → "True", which ID refuses
    if not aid or not ID.match(aid):
        return None
    title, t1 = scrub(text(a.get("title")))
    if not title:
        return None
    co = a.get("company") if isinstance(a.get("company"), dict) else {}
    employer, t2 = scrub(text(co.get("brand_name")) or text(a.get("recruiter_company_name")))
    cat = a.get("category_data") if isinstance(a.get("category_data"), dict) else {}
    sub = cat.get("sub_category") if isinstance(cat.get("sub_category"), dict) else {}
    ctry = a.get("country") if isinstance(a.get("country"), dict) else {}
    city = ctry.get("city") if isinstance(ctry.get("city"), dict) else {}
    lv = a.get("experience_levels") if isinstance(a.get("experience_levels"), list) else []
    levels = [x.get("experience_level") for x in lv if isinstance(x, dict) and isinstance(x.get("experience_level"), str)]
    shown = a.get("show_salary") in (1, True)
    m = DAY.match(a.get("created_at")) if isinstance(a.get("created_at"), str) else None
    r = {"source": "myjobs", "country": "GE", "ledger_id": f"myjobs:{aid}", "id": aid, "url": AD.format(aid),
         "title": title, "employer": employer, "category": text(cat.get("title")), "sub_category": text(sub.get("title")),
         "city": text(city.get("title")), "work_country": text(ctry.get("title")),
         "employment_type": text(a.get("employment_type")), "job_type": text(a.get("job_type")),
         "hire_types": strings(a.get("hire_types")), "experience_levels": levels or None,
         "salary_from": count(a.get("salary_from")) if shown else None, "salary_to": count(a.get("salary_to")) if shown else None,
         "salary_period": text(a.get("salary_period")) if shown else None, "salary_type": text(a.get("salary_type")) if shown else None,
         "published": m.group(1) if m else None, "duration_days": count(a.get("duration")),
         "international": a.get("is_international") is True}
    took = t1 + t2
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, total, unread, failed, pages, gone = set(), [], None, 0, None, 0, 0
    for n in range(1, a.pages + 1):
        url = API.format(n)
        code, body = get(url)
        data = page_of(body) if code == 200 else None
        if n == 1 and data is None:
            sleep(RETRY_WAIT)
            code, body = get(url)
            data = page_of(body) if code == 200 else None
            if data is None:
                die(f"{url}: " + (f"HTTP {code}" if code != 200 else "no `data` — the answer changed shape") + ".")
        if data is None:
            failed = f"page {n}: " + (f"HTTP {code}" if code != 200 else "no `data`")
            break
        pages += 1
        meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
        if total is None:
            total = count(meta.get("total"))
        if not data["data"]:
            break
        for ad in data["data"]:
            if isinstance(ad, dict) and ad.get("status") not in (None, "active"):
                gone += 1
                continue
            r = record(ad) if isinstance(ad, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        last = count(meta.get("last_page"))
        if last is not None and n >= last:
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) read, {len(out)} distinct ad(s)" + (f", {gone} not active" if gone else "")
         + (f", **{unread} unreadable**" if unread else "")
         + f" — a declared sample (--pages {a.pages}); the board states total {total if total is not None else '(none)'}, never this run's denominator"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ". No description and no e-mail address is read into a record.")
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="MyJobs (Georgia) — the newest ads; never the description, never an e-mail address.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest ads, page by page")
    s_.add_argument("--pages", type=int, default=10)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
