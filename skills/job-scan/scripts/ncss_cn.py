#!/usr/bin/env python3
"""China's national graduate employment platform (`ncss.cn`, 国家大学生就业服务平台), run for the
Ministry of Education: the jobs employers post for graduates, province by province. Issue #2530.

  ncss_cn.py list [--query "数据"] [--area 11] [--max-age 60] [--limit N]

THE ROUTE is the list the site's own job page reads (`jobindex-1.0.21.js`):
`GET /student/jobs/jobslist/ajax/?areaCode=<province>&jobName=<words>&offset=<page>&limit=20`, JSON
`{flag, data: {list, pagenation: {count, total, limit, offset}}}`, newest first after one or more
pinned jobs (`sortPriority` not 0).

**THE CAP**: without an account the server answers 5 pages of 20, then «请登录后查看» (log in to
view) with `data: null` (2026-12-20, Guangdong, pages 6 to 10). So one pass sees the 100 newest jobs
of a province at most; Guangdong's 100 were all from the last two days. That is why a run makes one
pass per province (`--area` narrows it) and why `--query` is sent to the server, which looks for the
words in the job title and the employer's name: a search reaches past the newest 100. A pass that
meets the login answer is counted as capped, not as a misreading. We never log in.

Pay is in thousands of yuan a month (`lowMonthPay`, `highMonthPay`); 0 and 0 is «negotiable», not
unpaid. No job page is opened: the address is `/student/jobs/<jobId>/detail.html`.

`robots.txt` is a «404» page served with HTTP 200: no rule is written (`certain: False`). The root
links no legal text, only «网站介绍» and «联系我们» (`none-found`, 2026-12-20).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import urllib.parse

import _adverts
from _adverts import text

HOST = "www.ncss.cn"
SOURCE = "ncss-cn"
PER = 20
PAGES = 5
BEIJING = datetime.timezone(datetime.timedelta(hours=8))
JOB_ID = re.compile(r"^[A-Za-z0-9]{6,40}$")
LOGIN = "登录"

# `provincesShort` in the site's `datas-1.0.2.js` (2026-12-20). The last three are their own country.
PROVINCES = {"11": "北京", "12": "天津", "13": "河北", "14": "山西", "15": "内蒙古", "21": "辽宁", "22": "吉林",
             "23": "黑龙江", "31": "上海", "32": "江苏", "33": "浙江", "34": "安徽", "35": "福建", "36": "江西",
             "37": "山东", "41": "河南", "42": "湖北", "43": "湖南", "44": "广东", "45": "广西", "46": "海南",
             "50": "重庆", "51": "四川", "52": "贵州", "53": "云南", "54": "西藏", "61": "陕西", "62": "甘肃",
             "63": "青海", "64": "宁夏", "65": "新疆", "71": "台湾", "81": "香港", "82": "澳门"}
COUNTRY = {"71": "TW", "81": "HK", "82": "MO"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="zh-CN")


def list_url(area, words, page):
    q = urllib.parse.urlencode({"areaCode": area, "jobName": words or "", "offset": page, "limit": PER})
    return f"https://{HOST}/student/jobs/jobslist/ajax/?{q}"


def page_of(code, body):
    """`(jobs, count)`; `"login"` for the answer past the anonymous pages; `None` for anything else."""
    if code != 200:
        return None
    try:
        got = json.loads(body)
    except ValueError:
        return None
    if not isinstance(got, dict):
        return None
    data = got.get("data")
    if got.get("flag") is False and data is None and any(LOGIN in str((g or {}).get("des")) for g in got.get("global") or []):
        return "login"
    if got.get("flag") is not True or not isinstance(data, dict) or not isinstance(data.get("list"), list):
        return None
    return data["list"], (data.get("pagenation") or {}).get("count")


def posted(job):
    ms = job.get("publishDate")
    if not isinstance(ms, (int, float)) or isinstance(ms, bool) or ms <= 0:
        return None
    return datetime.datetime.fromtimestamp(ms / 1000, BEIJING).date()


def pay(v):
    return round(v * 1000) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else None


def row_of(job, area):
    """One job, or `None` when it carries no usable id, title or date."""
    ident, title, day = str(job.get("jobId") or ""), text(job.get("jobName") or ""), posted(job)
    if not JOB_ID.match(ident) or not title or day is None:
        return None
    low, high = pay(job.get("lowMonthPay")), pay(job.get("highMonthPay"))
    tags = [text(job.get(k) or "") for k in ("recProperty", "degreeName", "major")]
    return {"source": SOURCE, "country": COUNTRY.get(area, "CN"), "ledger_id": f"{SOURCE}:{ident}", "id": ident,
            "url": f"https://{HOST}/student/jobs/{ident}/detail.html", "title": title,
            "employer": text(job.get("recName") or "") or None,
            "region": text(job.get("areaCodeName") or "") or PROVINCES.get(area),
            "posted": day.isoformat(), "closes": None, "tags": [t for t in tags if t] or None,
            "salary_min": low, "salary_max": high, "salary_currency": "CNY" if low or high else None,
            "salary_unit": "MONTH" if low or high else None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    bad = [x for x in a.area if x not in PROVINCES]
    if bad:
        READER.die(f"--area {bad[0]!r} is not a province code of the site ({', '.join(PROVINCES)}).")
    areas = a.area or list(PROVINCES)
    since = today - datetime.timedelta(days=a.max_age)
    seen = set()
    n = dict.fromkeys(("passes", "pages", "jobs", "old", "broken", "repeated", "asked", "emitted", "capped", "unread"), 0)
    for area in areas:
        for words in a.query or [None]:
            n["passes"] += 1
            for p in range(1, PAGES + 1):
                url = list_url(area, words, p)
                got = page_of(*get(url))
                if got == "login":
                    n["capped"] += 1
                    break
                if got is None:
                    n["unread"] += 1
                    READER.note(f"{url}: does not read as a job list")
                    break
                jobs, count = got
                n["pages"] += 1
                older = False
                for job in jobs:
                    n["jobs"] += 1
                    r = row_of(job, area) if isinstance(job, dict) else None
                    if r is None:
                        n["broken"] += 1
                        continue
                    if r["posted"] < since.isoformat():
                        n["old"] += 1
                        older = older or not job.get("sortPriority")
                        continue
                    if r["id"] in seen:
                        n["repeated"] += 1
                        continue
                    seen.add(r["id"])
                    if not _adverts.wanted(f"{r['title']} {r['employer'] or ''}", a.query):
                        n["asked"] += 1
                        continue
                    if a.limit and n["emitted"] >= a.limit:
                        continue
                    n["emitted"] += 1
                    _adverts.emit(r)
                if older or len(jobs) < PER:
                    break
                if p == PAGES and isinstance(count, int) and count > PAGES * PER:
                    n["capped"] += 1
    READER.note(f"{n['passes']} pass(es) over {len(areas)} province(s), {n['pages']} page(s), {n['jobs']} job(s) read; "
                f"**{n['capped']} pass(es) stopped at the {PAGES * PER} jobs the site shows without an account** -- "
                f"older jobs of those provinces were not seen; set aside: {n['old']} posted before {since}, "
                f"{n['repeated']} already met in another pass"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} job(s) and {n['unread']} page(s) that do not read; **{n['emitted']} job(s) emitted**.")
    if not n["pages"]:
        READER.die("no job list read in any pass -- a misreading, not an empty board.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="China's graduate employment platform (ncss.cn): the newest jobs of "
                                            "each province, from the site's own list.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the jobs posted in the window")
    s.add_argument("--query", action="append", default=[],
                   help="sent to the site, which looks in the title and the employer; may be repeated (one pass each)")
    s.add_argument("--area", action="append", default=[], help="a province code (11 Beijing, 44 Guangdong…); "
                                                               "may be repeated; all 34 by default")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE, help="keep jobs of the last N days (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
