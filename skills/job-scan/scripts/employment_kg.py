#!/usr/bin/env python3
"""employment.kg (Kyrgyzstan) — the vacancy list, read from the call the site's own script makes,
against the total the list states.

  employment_kg.py list [--max-age DAYS] [--pages N] [--limit N]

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

THE WINDOW (the pilot, 2026-12-09, as for PunaJuaj #1853 and the Montenegrin service #1858): only
ads at most `--max-age` days old (60 by default) are EMITTED; the older are counted by form and
printed, never emitted. A coarse form is judged by its MAXIMAL age — «неделю» 7 to 13 days,
«N недели» 7N to 7N+6, «месяц» 30 to 59, «N месяцев» 30N to 30N+29, «год» likewise in 365s — so
rounding never lets one past the window. A card whose age cannot be read is emitted, and
counted. The walk and the witness are on the whole list, before the window.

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
MAX_AGE = 60
UNIT = {"week": 7, "month": 30, "year": 365}  # days per unit of a coarse form
COARSE = {"недел": "week", "месяц": "month", "год": "year", "лет": "year"}
TZ = datetime.timezone(datetime.timedelta(hours=6))  # Asia/Bishkek, UTC+6, no summer time since 2005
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
SPAN = re.compile(r"(?:(\d+)\s+)?(недел\w*|месяц\w*|год\w*|лет)")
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
    salary = text(sal.group(1)) if sal else None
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


def max_age(r):
    """The ad's age in days at MOST — exact for a card dated to the day, the top of the span for a
    coarse form («3 недели» 21 to 27 days → 27; «неделю», «месяц» count as 1) — or None when
    the card carries no age the run can read."""
    when = r.get("posted") or r.get("updated")
    if when:
        return (today() - datetime.date.fromisoformat(when)).days
    m = AGE.search("<p>" + (r.get("age_label") or "") + "</p>")
    span = SPAN.fullmatch(text(m.group(3))) if m else None
    if not span:
        return None
    unit = next(v for k, v in COARSE.items() if span.group(2).startswith(k))
    return (int(span.group(1) or 1) + 1) * UNIT[unit] - 1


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
    kept, older, undated = [], {}, 0
    for r in out:
        age = max_age(r)
        if age is None:
            undated += 1
        elif age > a.max_age:
            span = SPAN.search(r.get("age_label") or "") if not (r.get("posted") or r.get("updated")) else None
            key = f"«{next(v for k, v in COARSE.items() if span.group(2).startswith(k))}s»" if span else "dated"
            older[key] = older.get(key, 0) + 1
            continue
        kept.append(r)
    for r in kept[:a.limit] if a.limit else kept:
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
         + (f"; page {stale} brought nothing new" if stale else "") + ". "
         + f"**{len(kept)} emitted** (at most {a.max_age} day(s) old"
         + (f", {undated} of them with no age read" if undated else "") + ")"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + ("; **older, counted and never emitted: " + ", ".join(f"{n} {k}" for k, n in sorted(older.items()))
            + f" — {sum(older.values())} in all**" if older else "") + ".")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="employment.kg (Kyrgyzstan) — the vacancy list through the call the site's own script writes, against its stated total; no ad page, no telephone.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list (or its first N pages)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"emit only ads at most this many days old (default {MAX_AGE}); «N недели» counts as its maximal age, 7N+6 days")
    s_.add_argument("--pages", type=int, help="a declared sample: the first N pages only")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
