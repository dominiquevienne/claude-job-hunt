#!/usr/bin/env python3
"""employment.kg (Kyrgyzstan) — the vacancy list, read from the call the site's own script makes,
against the total the list states.

  employment_kg.py list [--pages N] [--limit N]

THE RULES: `employment.kg/robots.txt` is «User-agent: * / Disallow:» (2026-12-09) — everything
open, no `Crawl-delay`, no `Sitemap`.

THE PAGES: `/vacancies` states «Всего 59 вакансий» and carries no ad: an empty
`filtered_container` is filled by the site's `js/common.js`, which WRITES the address itself —
`$.get('/ajax/vacancies', form.serialize() + "&page=" + page)`, the form being four fields left
empty (`query`, `city_id`, `scope_id`, `busyness_id`). This script asks exactly that, page 1, 2,
… (the pilot's decision (d) on #1861, 2026-12-09: the address is the site's, not a library's
internals). **No `X-Requested-With`**: jQuery adds it on its own, and the call answered without
it — if it ever stops answering without it, the header is NOT added (Q34) and the route falls
back to a tab. Each answer is a fragment of `<li>` cards — link `/vacancies/<id>`, title,
employer, salary lines, city, employment type, and «Опубликована / Обновлена N … назад» — with
two hidden markers: `<div class="total">59 вакансий` and `<div class="show_load_more">1|0`; the
walk ends at `0`.

THE RECORD: id, link, title and employer (scrubbed of contacts), `salary` as shown, `city`,
`employment`, and the age: «Опубликована» (published) or «Обновлена» (updated) with its words
verbatim in `age_label`; minutes and hours date it today, «N дней» N days back — as `posted` or
`updated` accordingly; weeks and months stay a label. The ad page, which shows the contact's
TELEPHONE, is never opened.

THE WITNESS: the distinct ads read against the hidden total — equal, short or over.

Measured for #1861, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "employment.kg"
BASE = "https://employment.kg"
CALL = BASE + "/ajax/vacancies?query=&city_id=&scope_id=&busyness_id=&page={}"
MAX_PAGES = 50
TZ = ZoneInfo("Asia/Bishkek")
RETRY_WAIT = 10
sleep = time.sleep
today = lambda: datetime.datetime.now(TZ).date()  # noqa: E731
CARD = re.compile(r'<li class="[^"]*">\s*<a href="(https://employment\.kg/vacancies/(\d+))"', re.S)
NAME = re.compile(r'<div class="name[^"]*">\s*<p>(.*?)</p>\s*(?:<span>(.*?)</span>)?', re.S)
SALARY = re.compile(r'<div class="salary">(.*?)</div>', re.S)
CITY = re.compile(r'<div class="maps">\s*<span>(.*?)</span>', re.S)
KIND = re.compile(r'<div class="index-box">\s*<span>(.*?)</span>', re.S)
AGE = re.compile(r"<p>\s*((Опубликована|Обновлена)\s+(.*?)\s+назад)\s*</p>", re.S)
DAYS = re.compile(r"(\d+)\s+(?:день|дня|дней)")
TODAY = re.compile(r"(?:\d+\s+)?(?:секунд\w*|минут\w*|час\w*)")
TOTAL = re.compile(r'<div class="total"[^>]*>\s*(\d+)\s+ваканси')
MORE = re.compile(r'<div class="show_load_more"[^>]*>\s*(\d+)\s*<')
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# KG: +996, mobile «0555 123 456», Bishkek «0312 123456» — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[employment_kg] {msg}", file=sys.stderr)


def gate(url):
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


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


def cards(body):
    marks = list(CARD.finditer(body or ""))
    return [(m.group(1), m.group(2), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def record(url, vid, block):
    name = NAME.search(block)
    if not name:
        return None
    title, t1 = scrub(text(name.group(1)) or None)
    employer, t2 = scrub(text(name.group(2)) or None)
    took = t1 + t2
    sal = SALARY.search(block)
    salary = " ".join(text(x) for x in re.findall(r"<span>(.*?)</span>", sal.group(1), re.S)) if sal else None
    city, kind = CITY.search(block), KIND.search(block)
    r = {"source": "employment_kg", "country": "KG", "ledger_id": f"employment_kg:{vid}", "id": vid, "url": url,
         "title": title, "employer": employer, "salary": salary or None,
         "city": text(city.group(1)) or None if city else None,
         "employment": text(kind.group(1)) or None if kind else None}
    age = AGE.search(block)
    if age:
        r["age_label"] = text(age.group(1))
        span = text(age.group(3))
        key = "posted" if age.group(2) == "Опубликована" else "updated"
        days = DAYS.fullmatch(span)
        if days:
            r[key] = (today() - datetime.timedelta(days=int(days.group(1)))).isoformat()
        elif TODAY.fullmatch(span):
            r[key] = today().isoformat()
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    rows, pages, failed, stated, stale = {}, 0, [], None, None
    last = min(a.pages, MAX_PAGES) if a.pages else MAX_PAGES
    more = True
    while more and pages < last:
        url = CALL.format(pages + 1)
        code, body = get(url)
        found = cards(body) if code == 200 else []
        if code == 200 and not found and pages == 0 and not TOTAL.search(body or ""):
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = cards(body) if code == 200 else []
        if code != 200:
            if pages == 0:
                die(f"{url}: HTTP {code} — the list's call is the run's spine; it is never retried with a header "
                    f"the site's script adds (X-Requested-With): a tab is the fallback.")
            failed.append(f"page {pages + 1}: HTTP {code}")
            break
        pages += 1
        total = TOTAL.search(body)
        if pages == 1:
            stated = int(total.group(1)) if total else None
            if not found and stated != 0:
                die(f"{url}: no card and no stated zero — the answer changed shape.")
        if stated == 0:
            break  # a stated zero is the board's state
        new = 0
        for link, vid, block in found:
            r = record(link, vid, block)
            if r and r["id"] not in rows:
                rows[r["id"]] = r
                new += 1
        if not new:
            stale = pages
            break
        flag = MORE.search(body)
        more = bool(flag) and flag.group(1) != "0"
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    if stated is None:
        verdict = "the list states no total"
    elif a.pages and len(out) < stated and more and not failed:
        verdict = f"a SAMPLE of the first {pages} page(s); the list states {stated}"
    elif len(out) == stated:
        verdict = f"the list states {stated} — equal"
    else:
        verdict = f"the list states {stated} — **{'short' if len(out) < stated else 'over'} by {abs(stated - len(out))}**"
    note(f"{pages} page(s) of the list's call: {len(out)} distinct ad(s) read; {verdict}"
         + (f"; page {stale} brought nothing new" if stale else "")
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="employment.kg (Kyrgyzstan) — the vacancy list through the call the site's own script writes, against its stated total; no ad page, no telephone.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list (or its first N pages)")
    s_.add_argument("--pages", type=int, help="a declared sample: the first N pages only")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
