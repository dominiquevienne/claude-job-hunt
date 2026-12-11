#!/usr/bin/env python3
"""BOSS直聘 BOSS Zhipin (`www.zhipin.com`, China) — the home page's showcase, a DECLARED SAMPLE: neither a list nor an order.

  zhipin.py jobs

WHAT IS SERVED, AND WHAT IS NOT

The rules refuse every query-string filter (`?query=`, `?city=`, `?page=` …),
`/job_detail/l*.html` and `/*.js*`. The lists by path alone (`/c<city>-p<post>/`)
answer 302 to `/web/passport/zp/verify.html`, the site's security check, which
is never followed (bound 2; `ab`, 2026-12-08 00:18–00:31Z). What the declared
client IS served is the root: on 2026-12-08 it carried 108 `/job_detail/<id>.html`
links, none in the refused `l*` fraction — 81 recommended cards and 27 jobs
grouped under company blocks. **That showcase is what this adapter reads: 108
adverts of the platform, chosen by the site, in no established order; it is a
sample, not a list, and it says so on every run, in every record
(`listing_scope`) and here.**

EACH CARD

Title, city, experience, education and tags as written, the company. **The
salary cell is empty in the served HTML** (filled by script), so none is
carried. The card's recruiter identifiers (`data-bossid`, `data-securityid`)
are never carried. Each advert address is asked of the guard on its own path,
never at the host level (#156): an `l*` one would be refused and counted.
No `Crawl-delay`; one request, 2 s ours.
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
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal  # #2273

HOST = "www.zhipin.com"
ROOT = f"https://{HOST}/"
JOB = re.compile(r'href="/job_detail/([A-Za-z0-9_~-]+)\.html"')
CARD_SPLIT = re.compile(r'<div class="sub-li">')
COMPANY_BLOCK_SPLIT = re.compile(r'<div class="company-info">')
JOB_ITEM_SPLIT = re.compile(r'<li class="company-job-item">')
NAME = re.compile(r'<p class="name">(.*?)</p>', re.S)
JOB_TEXT = re.compile(r'<p class="job-text">(.*?)</p>', re.S)
SPAN = re.compile(r"<span[^>]*>(.*?)</span>", re.S)
BOTTOM_NAME = re.compile(r'<div class="sub-li-bottom">.*?<span class="name">(.*?)</span>', re.S)
H3 = re.compile(r"<h3>(.*?)</h3>", re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1518: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted. **SCOPE: a DECLARED SAMPLE — the
# home page's showcase (108 on 2026-12-08), neither a list nor an order; every list is behind
# the site's security check or a refused query string.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}
SCOPE = "a DECLARED SAMPLE: the home page's showcase, neither a list nor an order"


REFUSED = {"board": "zhipin", "host": "www.zhipin.com", "by": "terms", "clause": "articles 4, 7.5 and 7.7",
           "says": "未经BOSS直聘公司的许可自行或授权、允许、协助任何第三人对平台内的任何信息内容进行非法获取；“非法获取”是指采"
                   "用包括但不限于“蜘蛛”(spider)程序、爬虫程序、拟人程序等非真实用户或避开、破坏技术措施等非正常浏览的手段"
                   "、方式，读取、复制、转存、获得数据和信息内容的行为",
           "means": "forbidden: unlawfully obtaining any content of the platform without its permission, that is,"
                    " reading, copying, storing or obtaining data with spider programs, crawlers, programs that "
                    "imitate a person and other users who are not real, or by ways other than normal browsing",
           "at": "https://about.zhipin.com/agreement?id=registerprotocol", "read": "2026-12-11"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zhipin] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def advert_allowed(aid):
    """The guard asked on the advert's own path (#156) — True, False (refused) or None (unknown)."""
    return robots_allowed(HOST, f"/job_detail/{aid}.html")["allowed"]


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.7"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def _record(aid, body, company):
    name = NAME.search(body)
    title = text(name.group(1)) if name else ""
    if not title:
        return None
    jt = JOB_TEXT.search(body)
    bits = [text(x) for x in SPAN.findall(jt.group(1))] if jt else []
    bits = [b for b in bits if b]
    return {
        "source": "zhipin", "country": "CN",
        "ledger_id": f"zhipin:{aid}", "id": aid, "url": f"https://{HOST}/job_detail/{aid}.html",
        "title": title, "employer": company or None,
        "location": bits[0] if len(bits) > 0 else None,
        "experience": bits[1] if len(bits) > 1 else None,
        "education": bits[2] if len(bits) > 2 else None,
        "tags": bits[3:] or None,
        "listing_scope": SCOPE,
    }


def showcase(page):
    """[(id, record or None)] for every advert link of the showcase, in the page's order."""
    out = []
    for card in CARD_SPLIT.split(page)[1:]:
        m = JOB.search(card)
        if not m:
            continue
        bottom = BOTTOM_NAME.search(card)
        out.append((m.group(1), _record(m.group(1), card, text(bottom.group(1)) if bottom else None)))
    for block in COMPANY_BLOCK_SPLIT.split(page)[1:]:
        h3 = H3.search(block)
        for item in JOB_ITEM_SPLIT.split(block)[1:]:
            m = JOB.search(item)
            if m:
                out.append((m.group(1), _record(m.group(1), item, text(h3.group(1)) if h3 else None)))
    return out


def cmd_jobs(a):
    code, page = fetch(ROOT)
    if code != 200:
        die(f"{ROOT}: HTTP {code}.")
    links = set(JOB.findall(page))
    got = showcase(page)
    seen, emitted, bad, refused = set(), 0, 0, 0
    for aid, rec in got:
        if aid in seen:
            continue
        seen.add(aid)
        if advert_allowed(aid) is not True:
            refused += 1
            continue
        if rec is None:
            bad += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    unplaced = len(links - seen)
    note(f"{len(links)} advert link(s) on the home page; {emitted} emitted, {bad} unreadable, "
         f"{refused} refused or unknown to the guard on their own path, {unplaced} in no known card shape. "
         f"**{SCOPE}: every list is behind the site's security check or a refused query string.**")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if bad or unplaced:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="BOSS Zhipin's home-page showcase — a declared sample, not a list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts the home page shows")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
