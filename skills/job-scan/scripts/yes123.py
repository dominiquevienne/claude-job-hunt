#!/usr/bin/env python3
"""yes123求職網 (`www.yes123.com.tw`, Taiwan): the public job list, up to the 100 pages its page selector offers.
**3,000 ads of the 36,000 or so the list states: a declared sample whose bound is the site's, not ours.**

  yes123.py list [--pages N] [--max-age DAYS] [--limit N]

THE RULES (#1956): `robots.txt` has only `*` groups; they refuse `/admin/…` paths, `/commonAPI/`, `/WEBAPI/` and
`/ad_rc/`, none of them asked. Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: `/wk_index/joblist.asp`. Its «next» link calls `joblist_search('next')`, a function written in the page
itself. Read on 2026-12-10: it sets the hidden field `strrec` to the first row wanted, joins the form's hidden
fields that are not empty and whose name holds one of nine words, and does
`location.href = 'joblist.asp?' + searchitems`. That is an ordinary GET navigation: no POST, no token, no internal
call (the form's `submit()` is commented out in the function). This script rebuilds that address from what each run
finds in page 1: the hidden fields, the words, the step («*30») and the last page («> 100»). If the page no longer
writes that navigation, the run reads page 1, says so and stops there.

THE WINDOW: the page selector offers 100 pages and the function caps a higher number to 100. The list states a
total («共36429筆»), printed beside what was read. The order is not stable from one request to the next: rows of page 10
came back on page 42, and a whole walk of 3,000 rows held 2,624 distinct ads. Repeats are counted, never emitted twice.

THE DATE: the list writes no closing date. The card shows MM.DD with no year, the day the ad was last refreshed
(«職缺更新» on the ad page); the year is the latest one that does not put it in the future. The `validThrough` of the
ad page's JSON-LD is exactly one year after its `datePosted`: a formula, not a deadline, and it is not used. An ad
not refreshed for `--max-age` days (60 by default, strict) is counted, never emitted. No ad page is opened.

WHAT IS NEVER EMITTED: the ad's text and the contact person, whom the ad page names («連絡人»). Employers write
telephone numbers and names in titles («意者請電洽04-…», «王小姐 06-…»): they are removed, and `withheld_fields` says
which. An agent's own name after «通訊處‧» in an employer's name is removed too.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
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
import _withheld  # #1812: the shared bounds of a telephone number
from _withheld import withheld_a_contact

HOST = "www.yes123.com.tw"
LIST = f"https://{HOST}/wk_index/joblist.asp"
TAIPEI = datetime.timezone(datetime.timedelta(hours=8))     # no summer time

MAIL_RE = re.compile(r"[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", re.A)
# A Taiwanese number starts with 0 or +886. A looser body would take «36000-41000», a salary, for a telephone.
_S = r"[\s.\-()]{0,2}"
PHONE_RE = _withheld.phone(
    r"(?:\+?886" + _S + r"0?" + _S + r"\d{1,3}" + _S + r"\d{3,4}" + _S + r"\d{3,4}"
    r"|\(?0(?:9\d{2}|800)" + _S + r"\d{3}" + _S + r"\d{3}"
    r"|\(?0(?:37|49|82|826|836|89)" + _S + r"\d{2,3}" + _S + r"\d{4}"
    r"|\(?0[2-8]" + _S + r"\d{3,4}" + _S + r"\d{3,4}"
    r"|09\d{6,9}|0\d{1,3}-\d{5,8})")                # mistyped ones: «0971-» and 7 digits, «098» and 5
# Right after a word that announces a telephone, any run of 7 digits or more is one: «請電洽:» and 8 digits, no area code.
CUED_RE = re.compile(r"((?:洽|來電|電話|手機|撥打?|應徵[:：]|[☎✆📞])\ufe0f?[:：\s]{0,3})\d[\d\-\s]{5,12}\d(?!\s*元|\d)")
LINE_RE = re.compile(r"(?i)(?<![a-z])line\s*(?:id)?[】)\]]?\s*[:：@＠]\s*[@＠]?[a-z0-9._\-]{4,}")
SURNAMES = ("陳林黃張李王吳劉蔡楊許鄭謝洪郭邱曾廖賴徐周葉蘇莊呂江何蕭羅高潘簡朱鍾游彭詹胡施沈余盧梁趙顏柯翁魏孫戴范方宋鄧杜傅侯曹薛丁卓阮馬董温溫唐藍石蔣古紀姚連馮"
            "歐程湯黄田康姜白汪鄒尤巫鐘黎涂龔嚴韓袁金童陸夏柳凃邵任錢章毛熊孟秦甘龍賀倪俞柴尹賈伍莫喬魯饒")
# «陳小姐» wherever it stands; a longer name, or a surname right before a rank («王經理»), only where a name can begin:
# «店經理», «會計小姐» and the brand «鄧師傅» stay. All of these were read in titles.
_CUE = r"(?:(?<=洽)|(?<=找)|(?<=絡)|(?<=繫)|(?<![一-鿿]))"
# Right after «洽» or a withheld number, any name with «小姐» or «先生» goes, whatever the surname.
NAME_RE = re.compile(r"(?:(?<=洽)|(?<=withheld\]))(?!或)[一-鿿]{1,3}(?:小姐|先生)|[" + SURNAMES + r"]\s?(?:小姐|先生)|" + _CUE + r"[" + SURNAMES + r"](?:[一-鿿]{1,2}(?:小姐|先生)"
                     r"|[副總]?(?:經理|主任|店長|督導|組長|課長|部長|領班|副理|協理|襄理|處長|廠長|隊長|老闆|老師))")
# A bare name between «洽» and the telephone it goes with.
BARE_RE = re.compile(r"(?<=洽)[" + SURNAMES + r"][一-鿿]{0,2}(?=[\s/:：]*\[(?:telephone|name) withheld\])")
FULLWIDTH = {0xFF10 + i: str(i) for i in range(10)}

# An insurer's office files its ads under the agent's own name: «富邦人壽保險股份有限公司：…通訊處‧<name>».
AGENT_RE = re.compile(r"(?<=處)\s*[‧·・•]\s*[一-鿿]{2,4}$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "salary_as_shown", "job_type",
        "updated", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "updated"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[yes123] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not an address of {HOST}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "zh-TW,zh;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


def scrub(s):
    """Contacts out of an employer's title, and the names of what left (#1238)."""
    if not s:
        return s, []
    took = []
    digits = s.translate(FULLWIDTH)         # same length; used only when a number is found in it
    if PHONE_RE.search(digits) or CUED_RE.search(digits):
        s = digits
    for rx, name, mark in ((MAIL_RE, "e-mail", "[e-mail withheld]"), (LINE_RE, "messaging", "[LINE id withheld]"),
                           (PHONE_RE, "telephone", "[telephone withheld]"), (CUED_RE, "telephone", r"\1[telephone withheld]"),
                           (NAME_RE, "name", "[name withheld]"), (BARE_RE, "name", "[name withheld]")):
        s, n = rx.subn(mark, s)
        if n and name not in took:
            took.append(name)
    return s, took


def card_date(s, today):
    """«12.09» with no year: the latest such day that is not after `today`."""
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})", s or "")
    for year in range(today.year, today.year - 5, -1) if m else ():
        try:
            d = datetime.date(year, int(m.group(1)), int(m.group(2)))
        except ValueError:
            continue
        if d <= today:
            return d
    return None


def cards(page):
    """The ads of a list page, in its order; one that does not read is None."""
    out = []
    for block in re.split(r'(?=<div id="[^"]*" class="Job_opening box_detail_list")', page or "")[1:]:
        a = re.search(r'<h5><a href="(job\.asp\?p_id=([\w]+)&(?:amp;)?job_id=([\w]+))"[^>]*>(.*?)</a></h5>', block, re.S)
        box = re.match(r'<div id="([\w]+)-([\w]+)"', block)
        if not a or not text(a.group(4)) or not box or box.groups() != (a.group(2), a.group(3)):
            out.append(None)
            continue
        one = {k: re.search(rx, block, re.S) for k, rx in (
            ("employer", r"<h6><a [^>]*>(.*?)</a></h6>"), ("salary", r'payment_icon"></div>\s*<span>(.*?)</span>'),
            ("place", r'location_icon"></div>\s*</div>\s*<span>(.*?)</span>'), ("job_type", r'user_icon"></div>\s*</div>\s*<span>(.*?)</span>'),
            ("date", r'class="Job_opening_item_date">.*?<div>\s*(\d{1,2}\.\d{1,2})\s*</div>'))}
        out.append({"id": a.group(3), "url": urllib.parse.urljoin(LIST, htmlmod.unescape(a.group(1))), "title": text(a.group(4)),
                    **{k: text(m.group(1)) if m else None for k, m in one.items()}})
    return out


def stated(page):
    m = re.search(r"<div>\s*共\s*([\d,]+)\s*筆\s*</div>", page or "")
    return int(m.group(1).replace(",", "")) if m else None


def pager(page):
    """{page number: address}, as the page's own `joblist_search()` builds them; {} if it no longer does it that way.

    Nothing is guessed: the hidden fields, the words a field's name must hold, the step and the last page are all
    read in `page`."""
    fn = re.search(r"function joblist_search\(type\)\s*\{(.*?)\n\tfunction ", page or "", re.S)
    code = re.sub(r"(?m)(?<!:)//.*$", "", fn.group(1)) if fn else ""
    form = re.search(r'<form name="f1"(.*?)</form>', page or "", re.S)
    words = re.findall(r'elementname\.indexOf\("(\w+)"\)', code)
    step = re.search(r"var jump_strrec = \(jump_num-1\)\*(\d+);", page or "")
    cap = re.search(r"if \(jump_num > (\d+)\)", page or "")
    if not re.search(r"location\.href\s*=\s*'joblist\.asp\?'\s*\+\s*searchitems\s*;", code) or "submit(" in code or not (form and words and step and cap):
        return {}
    fields = []
    for tag in re.findall(r"<input\b[^>]*>", form.group(1)):
        at = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        name, value = at.get("name"), htmlmod.unescape(at.get("value", ""))
        if at.get("type", "").lower() == "hidden" and name and (name == "strrec" or 0 < len(value) < 30) and any(w in name for w in words):
            fields.append((name, value))
    if "strrec" not in dict(fields):
        return {}
    return {n: LIST + "?" + urllib.parse.urlencode([(k, (n - 1) * int(step.group(1)) if k == "strrec" else v) for k, v in fields])
            for n in range(2, int(cap.group(1)) + 1)}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(TAIPEI).date()
    cutoff = today - datetime.timedelta(days=a.max_age)
    code, first = get(LIST)
    if code != 200 or not cards(first):
        die(f"{LIST}: HTTP {code}, no ad — the markup changed or the list was not served; a misreading, not an empty board.", EXIT_PARTIAL)
    total, links = stated(first), pager(first)
    last = max(links) if links else 1
    asked = min(a.pages, last) if a.pages else last
    seen, unread, read, repeats, missed, old, undated, emitted, unprinted, withheld, pages_read = set(), [], 0, 0, 0, 0, 0, 0, 0, 0, 0
    if not links:
        unread.append("every page after the first")
        note("the page no longer writes the GET navigation this script follows: page 1 only, nothing composed")
    for n in range(1, asked + 1):
        if a.limit and emitted >= a.limit:
            break
        code, page = (200, first) if n == 1 else get(links[n])
        found = cards(page) if code == 200 else []
        if not found:
            unread.append(links[n])
            note(f"{links[n]}: HTTP {code}, no ad — not read, named here")
            continue
        pages_read += 1
        for c in found:
            if c is None:
                missed += 1
                continue
            if c["id"] in seen:
                repeats += 1
                continue
            seen.add(c["id"])
            read += 1
            day = card_date(c["date"], today)
            if day is None:
                undated += 1
                continue
            if day < cutoff:
                old += 1
                continue
            if a.limit and emitted >= a.limit:
                unprinted += 1
                continue
            title, took = scrub(c["title"])
            employer, agent = AGENT_RE.subn("", c["employer"] or "")
            if agent and "name" not in took:
                took.append("name")
            rec = {"source": "yes123", "country": "TW", "ledger_id": f"yes123:{c['id']}", "id": c["id"], "url": c["url"], "title": title,
                   "employer": employer or None, "place": c["place"], "salary_as_shown": c["salary"], "job_type": c["job_type"],
                   "updated": day.isoformat()}
            if took:
                rec["withheld_fields"] = took
                if withheld_a_contact(took):
                    rec["contacts_withheld"] = True
                withheld += 1
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            emitted += 1
    note(f"**emitted {emitted}, the site states {total if total is not None else 'no total'}**: {pages_read} page(s) read of the {last} its page "
         f"selector offers — A DECLARED SAMPLE, the site shows no page past {last}. {read} distinct ad(s) read: {old} not refreshed since "
         f"{cutoff.isoformat()} (--max-age {a.max_age}), {undated} with no date, {unprinted} past --limit. Not counted as read: {repeats} repeat(s) "
         f"(the site's order is not stable between two pages, so as many rows of the window were not shown to us), {missed} card(s) that do not read. {withheld} row(s) had a contact or a name removed.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed or undated:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="yes123求職網 (Taiwan): the public job list, up to the 100 pages of 30 the site shows.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the list, 2 s apart (100 pages on 2026-12-10); no ad page is opened")
    s_.add_argument("--pages", type=int, help="read at most this many pages (default: every page the site shows)")
    s_.add_argument("--max-age", type=int, default=60, help="days since the ad was refreshed (default 60)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
