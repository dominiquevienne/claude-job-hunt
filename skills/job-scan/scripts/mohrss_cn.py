#!/usr/bin/env python3
"""中国公共招聘网 — China Public Recruitment Network (`job.mohrss.gov.cn`), the Ministry of Human
Resources and Social Security's public employment board: the newest ads, page by page through
the page's own form, against the count it states.

  mohrss_cn.py list [--pages N] [--limit N]

THE HOST: a subdomain of the ministry's domain `mohrss.gov.cn`; its pages title themselves
«中国公共招聘网 - 人力资源和社会保障部». The official links are `http://`; `https://` refused the
connection on 2026-12-09. Nothing here composes an address the site does not write.

THE RULES: `http://job.mohrss.gov.cn/robots.txt` answered HTTP 200 with 0 bytes, after about
48 s (2026-12-09). The guard reads that as `unreadable`: allowed, never certain (#283).

THE PAGE: `/cjobs/jobinfolist/listJobinfolist`, rendered by the server — «当前第 1 页 /共 N条»,
20 rows per page, newest first. The rows are JSON in the hidden field `#findjoblist`, about 90
fields each, **among them the contact's name, mobile number and street address (`aae004`,
`aae005`, `aae006`): they are never read into a record** — the record is an allow-list.

THE PAGER: there is no link to page 2. `_gotoPage(1)` submits the page's own GET form
`#jobinfolistForm` with `pageNo` raised by one; this script does the same, with every field as
the page rendered it (the pilot's decision (a), #1871, 2026-12-09). `--pages 5` by default, a
declared sample: «共 N条» is printed beside what was read, never used as its denominator.

THE RECORD: id (`acb200`), url (the job page the list's own script links: `../jobinfolist/cb21/
showgw?id=<acb200>`), title (`aca112`),
occupation (`aca111_`), employer (`aab004`), district and city (`aab302`, `area_`), monthly pay
in yuan (`acb241`–`acb242`), openings (`acb240`), `posted` (`s_aae397`), `closes`
(`s_aae398`), the relaying employment office (`org_`) and its source page (`ace760`). Title and
employer pass through the telephone and e-mail scrub — an 11-digit mobile is often written into
a Chinese title.

Measured for #1871, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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

HOST = "job.mohrss.gov.cn"
BASE = "http://job.mohrss.gov.cn"
LIST = BASE + "/cjobs/jobinfolist/listJobinfolist"
JOB = BASE + "/cjobs/jobinfolist/cb21/showgw?id={}"
RETRY_WAIT = 10
sleep = time.sleep
ROWS = re.compile(r'<input\b(?=[^>]*\bid="findjoblist")[^>]*\bvalue="(\[.*?\])"', re.S)
FORM = re.compile(r'<form action="/cjobs/jobinfolist/listJobinfolist"\s+method="get"\s+id="jobinfolistForm"\s*>(.*?)</form>', re.S)
CONTROL = re.compile(r'<input\b([^>]*)>|<select\b([^>]*)>(.*?)</select>', re.S)
ATTR = re.compile(r'\b(name|value|type)\s*=\s*"([^"]*)"')
OPTION = re.compile(r'<option\b([^>]*)>', re.S)
STATED = re.compile(r"当前第\s*(\d+)\s*页\s*/共\s*(\d+)条")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mohrss_cn] {msg}", file=sys.stderr)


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
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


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


def rows(body):
    """The page's JSON rows, or None when the field is absent or unreadable."""
    m = ROWS.search(body or "")
    if not m:
        return None
    try:
        data = json.loads(html.unescape(m.group(1)))
    except ValueError:
        return None
    return data if isinstance(data, list) else None


def form_fields(markup):
    """The form's controls as a browser submits them: every named `input` (text and hidden
    alike) and `select`, in document order; a select gives its `selected` option, else its
    first."""
    fields = []
    for m in CONTROL.finditer(markup):
        if m.group(1) is not None:
            at = dict(ATTR.findall(m.group(1)))
            if at.get("name") and at.get("type", "text").lower() not in ("button", "submit", "image", "reset", "file", "checkbox", "radio"):
                fields.append((at["name"], html.unescape(at.get("value", ""))))
        else:
            name = dict(ATTR.findall(m.group(2))).get("name")
            opts = OPTION.findall(m.group(3))
            pick = next((o for o in opts if re.search(r"\bselected\b", o)), opts[0] if opts else None)
            if name and pick is not None:
                fields.append((name, html.unescape(dict(ATTR.findall(pick)).get("value", ""))))
    return fields


def next_url(body, page):
    """The URL `_gotoPage(1)` submits: the page's own form, every field as rendered, `pageNo`
    set to `page`. None when the page carries no such form."""
    f = FORM.search(body or "")
    if not f:
        return None
    fields = form_fields(f.group(1))
    if not any(n == "pageNo" for n, _ in fields):
        return None
    return LIST + "?" + urllib.parse.urlencode([(n, str(page) if n == "pageNo" else v) for n, v in fields])


def text(v):
    v = "" if v is None else str(v).strip()
    return None if v in ("", "None") else v


def day(v):
    m = DAY.match(text(v) or "")
    return m.group(0) if m else None


def number(v):
    v = text(v)
    return int(v) if v and v.isdigit() else None


def record(row):
    jid = text(row.get("acb200"))
    if not jid or not jid.isdigit():
        return None
    title, t1 = scrub(text(row.get("aca112")))
    employer, t2 = scrub(text(row.get("aab004")))
    took = t1 + t2
    source = text(row.get("ace760"))
    r = {"source": "mohrss_cn", "country": "CN", "ledger_id": f"mohrss_cn:{jid}", "id": jid, "url": JOB.format(jid),
         "title": title, "occupation": text(row.get("aca111_")), "employer": employer,
         "district": text(row.get("aab302")), "city": text(row.get("area_")),
         "pay_min": number(row.get("acb241")), "pay_max": number(row.get("acb242")), "pay_unit": "CNY/month",
         "openings": number(row.get("acb240")), "posted": day(row.get("s_aae397")), "closes": day(row.get("s_aae398")),
         "office": text(row.get("org_")),
         "source_page": source if source and source.startswith(("http://", "https://")) else None}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    out, seen, unread, pages, failed, stated, url = [], set(), 0, 0, [], None, LIST
    while url:  # `url` is None once page --pages is read
        code, body = get(url)
        found = rows(body) if code == 200 else None
        if code == 200 and found is None and pages == 0:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = rows(body) if code == 200 else None
        if code != 200 or found is None:
            why = f"HTTP {code}" if code != 200 else "no row JSON — the page changed shape"
            if pages == 0:
                die(f"{url}: {why} — the first page is the run's spine.")
            failed.append(f"page {pages + 1}: {why}")
            break
        pages += 1
        s = STATED.search(body)
        if s and stated is None:
            stated = int(s.group(2))
        new = 0
        for row in found:
            r = record(row) if isinstance(row, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
                new += 1
        if found and not new:
            failed.append(f"page {pages}: nothing new")
            break
        url = next_url(body, pages + 1) if pages < a.pages else None
        if pages < a.pages and url is None:
            failed.append(f"page {pages}: no pager form to page {pages + 1}")
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    said = f"the board states «共 {stated}条»" if stated is not None else "the board states no count"
    note(f"{pages} page(s), {len(out)} distinct ad(s) read" + (f", **{unread} row(s) unreadable**" if unread else "")
         + f" — a declared sample of --pages {a.pages}, newest first; {said}, never this run's denominator.")
    if a.limit:
        note(f"{a.limit} printed under --limit.")
    if failed or unread:
        if failed:
            note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="中国公共招聘网 (China) — the newest ads through the page's own pager; never a contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first N pages, newest first")
    s_.add_argument("--pages", type=int, default=5)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
