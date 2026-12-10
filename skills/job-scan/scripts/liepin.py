#!/usr/bin/env python3
"""猎聘 Liepin (`www.liepin.com`, China) — a list the site renders by PATH, walked by its own pager.

  liepin.py careers --city bj
  liepin.py jobs --path /city-bj/career/10101/ [--max-pages N] [--limit N]

THE RULES CLOSE EVERY QUERY STRING, AND THE SITE PAGES BY PATH ANYWAY

`robots.txt` (178 B, `*`) writes `Disallow: /*?*`, and the search page
`/zhaopin/` is filled in the browser by an API whose requests carry tokens from
the page's security script (#1519: two POSTs refused with code -1400,
2026-12-08 00:15–00:25Z, ab). That route is not taken: rebuilding a client-side
security scheme is working around an anti-bot.

**But the site's own SEO pages are server-rendered and paged by path.** Each city
page (`/city-bj/`, linked from the home page) links trade pages,
`/city-bj/career/<code>/`, and each trade page renders 40 adverts with a pager
whose links are paths: `/pn1/`, `/pn2/` … (measured 2026-12-08 08:14:27Z and
08:15:15Z: 40 adverts on each of the first two pages, none in common). No query
string is ever written; one is refused here even where the rules would open it.

**The list states no total.** «本期新增N个职位» on the page is a promotion of new
positions across the board, not the size of this list. So a run reports pages,
distinct adverts and repeats, and says the host gave nothing to compare them to.
The walk follows the page's own «下一页» link and stops when there is none, when
a page brings nothing new, or at `--max-pages` (said when it does).

EACH CARD

`/job/<id>.shtml` is an advert posted by an employer, `/a/<id>.shtml` one posted
by a headhunter; both are carried, with `kind` saying which, and the two id
spaces are kept apart in `ledger_id`. Title; place (`北京-朝外`); the salary
AS WRITTEN (`20-40k`, `25-35k·15薪`, `面议`) — **no number and no currency are
derived from it**, because the page never names the currency; the labels
(experience, education, perks); the employer and its tags (industry, stage,
size). **The recruiter shown on the card — a person's name and title — is never
carried.**

No `Crawl-delay` is declared; 3 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.liepin.com"
ROOT = f"https://{HOST}"
CITY = re.compile(r"^[a-z]+$")
CAREER_LINK = re.compile(r'href="https://www\.liepin\.com(/city-[a-z]+/career/[^"/?#]+/)"[^>]*>(.*?)</a>', re.S)
CARD_SPLIT = 'class="job-list-item"'
ADVERT = re.compile(r'data-nick="job-detail-job-info"[^>]*?href="https://www\.liepin\.com/(job|a)/(\d+)\.shtml"', re.S)
TITLE = re.compile(r'<div title="([^"]*)" class="ellipsis-1">')
PLACE = re.compile(r'(?s)<div class="job-dq-box">.*?<span class="ellipsis-1">(.*?)</span>')
SALARY = re.compile(r'(?s)<span class="job-salary">(.*?)</span>')
LABELS = re.compile(r'(?s)<div class="job-labels-box">(.*?)</div>')
LABEL = re.compile(r'(?s)<span class="labels-tag"\s*>(.*?)</span>')
COMPANY = re.compile(r'(?s)<span class="company-name[^"]*">(.*?)</span>')
COMPANY_TAGS = re.compile(r'(?s)<div class="company-tags-box[^"]*">(.*?)</div>')
SPAN = re.compile(r"(?s)<span>(.*?)</span>")
NEXT = re.compile(r'(?s)<li title="下一页"[^>]*class="ant-pagination-next"[^>]*>\s*<a href="(https://www\.liepin\.com/[^"?#]+)"')
KINDS = {"job": "employer", "a": "headhunter"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1519: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert the walk emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "liepin", "host": "www.liepin.com", "by": "terms", "clause": "§ 4.4",
           "says": "非法抓取（采用程序或者非正常浏览等技术或其他手段获取内容数据的行为，包括但不限于采用“蜘蛛”程序、爬虫程序、拟人程序等非真实用户",
           "means": "forbidden: unlawful capture, that is, obtaining content data with programs, abnormal browsing or other "
                   "technical means, «spider» programs, crawlers, programs that imitate a person and other users who are "
                   "not real included",
           "at": "https://wow.liepin.com/t1008237/index.html?agreementType=A0001", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[liepin] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    # The rules are asked first, and then a query string is refused EVEN IF they opened
    # it: `Disallow: /*?*` is their intent today, and a rules file that loses that line
    # does not make this adapter start writing queries.
    if parts.query or "?" in url:
        die(f"{url}: a query string — the host's robots.txt refuses every one (`Disallow: /*?*`); "
            f"this adapter walks paths only.", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def cards(page):
    """[record or None] for each advert card of a list page."""
    out = []
    for body in page.split(CARD_SPLIT)[1:]:
        a = ADVERT.search(body)
        t = TITLE.search(body)
        if not a or not t or not text(t.group(1)):
            out.append(None)
            continue
        kind, aid = a.group(1), a.group(2)
        place, salary = PLACE.search(body), SALARY.search(body)
        labels = LABELS.search(body)
        company, ctags = COMPANY.search(body), COMPANY_TAGS.search(body)
        out.append({
            "source": "liepin", "country": "CN",
            "ledger_id": f"liepin:{kind}:{aid}", "id": aid, "kind": KINDS[kind],
            "url": f"{ROOT}/{kind}/{aid}.shtml",
            "title": text(t.group(1)),
            "location": text(place.group(1)) if place else None,
            "salary_text": text(salary.group(1)) if salary else None,
            "labels": [x for x in (text(v) for v in LABEL.findall(labels.group(1) if labels else "")) if x] or None,
            "employer": text(company.group(1)) if company else None,
            "employer_tags": [x for x in (text(v) for v in SPAN.findall(ctags.group(1) if ctags else "")) if x] or None,
        })
    return out


def next_page(page):
    m = NEXT.search(page)
    return html_mod.unescape(m.group(1)) if m else None


def cmd_careers(a):
    if not CITY.match(a.city):
        die(f"--city {a.city!r}: the letters of a city path as the site writes it (bj, sh, qingdao …).")
    url = f"{ROOT}/city-{a.city}/"
    code, page = fetch(url)
    if code != 200:
        die(f"{url}: HTTP {code}.")
    seen = {}
    for path, name in CAREER_LINK.findall(page):
        if path.startswith(f"/city-{a.city}/career/") and path not in seen:
            seen[path] = text(name) or None
    for path, name in seen.items():
        print(json.dumps({"path": path, "name": name}, ensure_ascii=False))
    note(f"{len(seen)} trade page(s) linked from {url}.")
    if not seen:
        die(f"{url}: no `/city-{a.city}/career/…/` link — the page changed; a misreading.", EXIT_PARTIAL)


def cmd_jobs(a):
    path = a.path if a.path.startswith("/") else "/" + a.path
    url = ROOT + path
    scope = f"the list at {path}, page by page by its own pager; the board states no total for it"
    seen, emitted, bad, repeated, pages, failed, capped = set(), 0, 0, 0, 0, None, False
    while url:
        if pages >= a.max_pages:
            capped = True
            break
        code, page = fetch(url)
        if code != 200:
            failed = f"{url}: HTTP {code}"
            break
        pages += 1
        got = cards(page)
        if not got:
            failed = f"{url}: no advert card"
            break
        new = 0
        for rec in got:
            if rec is None:
                bad += 1
                continue
            if rec["ledger_id"] in seen:
                repeated += 1
                continue
            seen.add(rec["ledger_id"])
            new += 1
            if a.limit and emitted >= a.limit:
                continue
            rec["listing_scope"] = scope
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            break
        if not new:
            failed = f"{url}: a page with nothing new — the pager loops"
            break
        url = next_page(page)
    note(f"{pages} page(s) read from {path}; {len(seen)} distinct, {emitted} emitted, {repeated} repeated, "
         f"{bad} card(s) unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f"; stopped at --max-pages {a.max_pages}, and the list goes on" if capped else "")
         + ". **The board states no total for this list**: nothing to compare the count to.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Chinese job adverts from Liepin, through the pages it renders by path.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("careers", help="the trade pages a city page links")
    c.add_argument("--city", required=True)
    c.set_defaults(fn=cmd_careers)
    j = sub.add_parser("jobs", help="every advert of one list, by its own pager")
    j.add_argument("--path", required=True, help="a list path the site links, e.g. /city-bj/career/10101/")
    j.add_argument("--max-pages", type=int, default=10)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
