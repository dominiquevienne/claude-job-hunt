#!/usr/bin/env python3
"""Vietnam, TopCV (`www.topcv.vn`, TopCV JSC) — the national job list (`/viec-lam-tot-nhat`), read from the pages the
user's own browser saved (#2746).

  topcv.py list                                             no request: says NOT READ and the BROWSER ROUTE (exit 9)
  topcv.py list --from page1.html [page2.html …] [--read-at 2026-12-24T11:05Z]

THE ROUTE: our client is served Cloudflare's challenge (403 «Just a moment...» on `/robots.txt` and the terms, 2026-12-24).
The user's own browser shows a check the user passes by hand (Q40); nothing is clicked for them. So `list` sends nothing
and names `https://www.topcv.vn/viec-lam-tot-nhat`; the page's own pager links `?page=N`, each saved and given to `--from`.

THE PAGE (the owner's saved copy, 2026-12-24, 1 625 366 B): «Tìm thấy 802 việc làm»; 50 cards `div.job-item-default`
with `data-job-id`, a title link in one of two forms — `/viec-lam/<slug>/<id>.html` or `/brand/<brand>/tuyen-dung/
<slug>-j<id>.html` — carrying a `?ta_source=…` tracker that is never kept; the employer, the salary as printed («15 - 25
triệu», «Từ 12 triệu», «1,000 - 2,000 USD», «Thoả thuận»), the places («Hà Nội & Hải Phòng (mới)»), «Còn 28 ngày để ứng
tuyển» (the days left to apply) and «Cập nhật 16 giây trước» (last updated).

NEVER EMITTED: logos, the tracker, the apply and save controls (both lead to a sign-in), the relevance stars.

THE TERMS: «Điều Khoản Dịch Vụ», no clause on automation (the pilot's tab reading, 2026-12-24) — on; the card quotes § 6.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys

EXIT_BROKEN, EXIT_PARTIAL, EXIT_BLOCKED = 2, 6, 9

# #1398: what a `list --from` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "places", "salary"), "sweep": ("list",)}

HOST = "www.topcv.vn"
LIST = f"https://{HOST}/viec-lam-tot-nhat"
START = re.compile(r'<div class="job-item-default')
JOB_ID = re.compile(r'data-job-id="(\d{1,10})"')
TITLE = re.compile(r'<h3 class="title[^"]*">\s*<a [^>]*href="([^"]+)"[^>]*>\s*<span[^>]*>(.*?)</span>', re.S)
ADDRESS = re.compile(r"https://www\.topcv\.vn/(?:viec-lam/[a-z0-9-]{1,300}/(\d{1,10})\.html"
                     r"|brand/[a-z0-9-]{1,100}/tuyen-dung/[a-z0-9-]{1,300}-j(\d{1,10})\.html)")
EMPLOYER = re.compile(r'<span class="company-name"[^>]*>(.*?)</span>', re.S)
SALARY = re.compile(r'<label class="title-salary">(.*?)</label>', re.S)
PLACE = re.compile(r'<label class="address"[^>]*>\s*([^<]*?)\s*</label>')
LEFT = re.compile(r'<label class="time[^"]*">\s*Còn\s*<strong>(\d{1,4})</strong>\s*ngày để ứng tuyển\s*</label>')
UPDATED = re.compile(r"^Cập nhật (\d{1,3}) (giây|phút|giờ|ngày|tuần|tháng) trước$")
STATED = re.compile(r'<h2>Tìm thấy <b class="text-highlight">([\d.,]{1,9})</b> việc làm')
PAGER = re.compile(r'<li class="active"[^>]*><span>(\d{1,4})</span></li>\s*<li><a href="(https://www\.topcv\.vn/'
                   r'viec-lam-tot-nhat\?page=(\d{1,4}))">')
RANGE = re.compile(r"^([\d.,]+) - ([\d.,]+) (triệu|USD)$")
FROM = re.compile(r"^Từ ([\d.,]+) (triệu|USD)$")
UPTO = re.compile(r"^Tới ([\d.,]+) (triệu|USD)$")


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[topcv] {msg}", file=sys.stderr)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")).strip() or None


def number(s, unit):
    """«15» triệu → 15 000 000 VND; «1,000» USD → 1000 (the comma groups thousands); «2.5» triệu → 2 500 000."""
    if unit == "USD":
        return int(s.replace(",", "")) if re.fullmatch(r"\d{1,3}(?:,\d{3})*", s) else None
    return int(round(float(s) * 1_000_000)) if re.fullmatch(r"\d{1,4}(?:\.\d{1,2})?", s) else None


def salary(s):
    """`(min, max, currency)` from the printed salary, or `(None, None, None)` when negotiable or unknown."""
    s = text(s) or ""
    m = RANGE.match(s)
    if m:
        cur = "USD" if m.group(3) == "USD" else "VND"
        return number(m.group(1), m.group(3)), number(m.group(2), m.group(3)), cur
    for pat, lo in ((FROM, True), (UPTO, False)):
        m = pat.match(s)
        if m:
            n, cur = number(m.group(1), m.group(2)), "USD" if m.group(2) == "USD" else "VND"
            return (n, None, cur) if lo else (None, n, cur)
    return None, None, None


def updated(phrase, read_at):
    m = UPDATED.match((phrase or "").strip())
    if not m:
        return None, None
    n, unit = int(m.group(1)), m.group(2)
    if unit in ("giây", "phút", "giờ"):
        delta = {"giây": dt.timedelta(seconds=n), "phút": dt.timedelta(minutes=n), "giờ": dt.timedelta(hours=n)}[unit]
        return (read_at - delta).strftime("%Y-%m-%dT%H:00Z"), "hour"
    if unit in ("ngày", "tuần"):
        return (read_at - dt.timedelta(days=n * (7 if unit == "tuần" else 1))).date().isoformat(), \
            ("day" if unit == "ngày" else "week")
    y, mo = divmod(read_at.year * 12 + read_at.month - 1 - n, 12)
    return f"{y:04d}-{mo + 1:02d}", "month"


def cards(page, read_at):
    page = page or ""
    starts = [m.start() for m in START.finditer(page)]
    out = []
    for k, s in enumerate(starts):
        c = page[s:starts[k + 1] if k + 1 < len(starts) else len(page)]
        jid, t = JOB_ID.search(c), TITLE.search(c)
        ident = jid.group(1) if jid else None
        url = htmlmod.unescape(t.group(1)).split("?", 1)[0] if t else None
        a = ADDRESS.fullmatch(url or "")
        if not (a and ident and (a.group(1) or a.group(2)) == ident):
            url = None
        emp, sal, left = EMPLOYER.search(c), SALARY.search(c), LEFT.search(c)
        labels = [text(x) for x in PLACE.findall(c)]
        # two labels share `class="address"`: the places, and «Cập nhật … trước» (last updated) — told apart by text
        where = next((x for x in labels if x and not x.startswith("Cập nhật")), None)
        upd = next((x for x in labels if x and x.startswith("Cập nhật")), None)
        at, precision = updated(upd, read_at)
        lo, hi, cur = salary(sal.group(1)) if sal else (None, None, None)
        out.append({
            "source": "topcv", "country": "VN", "id": ident, "ledger_id": f"topcv:{ident}" if ident else None,
            "url": url, "title": text(t.group(2)) if t else None, "employer": text(emp.group(1)) if emp else None,
            "places": [p.strip() for p in where.split(" & ") if p.strip()] if where else [],
            "salary": text(sal.group(1)) if sal else None, "salary_min": lo, "salary_max": hi, "salary_currency": cur,
            "closes_at": (read_at + dt.timedelta(days=int(left.group(1)))).date().isoformat() if left else None,
            "updated_ago": upd, "updated_at": at, "updated_precision": precision,
        })
    return out


def stated(page):
    m = STATED.search(page or "")
    digits = re.sub(r"\D", "", m.group(1)) if m else ""
    return int(digits) if digits else None


def read_at_of(s):
    if not s:
        return dt.datetime.now(dt.timezone.utc)
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        die(f"--read-at {s!r}: expected YYYY-MM-DDTHH:MMZ, the UTC minute the pages were read")


def cmd_list(a):
    if not a.from_files:
        die(f"[topcv] NOT READ — this host serves our client a Cloudflare challenge (HTTP 403), never defeated; **not a "
            f"server that is down, NOT an empty board and NOT a zero**, and running this again will not help. BROWSER "
            f"ROUTE: open {LIST} in the user's own browser; the user passes its check by hand, nothing is clicked for "
            f"them. Save the page («Web page, HTML only») and run `topcv.py list --from <file>`; for more, the `?page=N` "
            f"addresses the page's own pager links. Report how many were read out of the count the page states.",
            EXIT_BLOCKED)
    when = read_at_of(a.read_at)
    seen, rows, broken, said, nxt = set(), [], 0, None, None
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found = cards(page, when)
        if not found:
            die(f"{f}: no job card (`job-item-default`) — not the saved list page, or the page changed shape.",
                EXIT_PARTIAL)
        said = said if said is not None else stated(page)
        p = PAGER.search(page)
        if p and int(p.group(3)) == int(p.group(1)) + 1:
            nxt = p.group(2)
        for r in found:
            if r["id"] and r["id"] in seen:
                continue
            if r["id"]:
                seen.add(r["id"])
            if all(r[k] for k in RUN_CONTRACT["fields"]):
                rows.append(r)
            else:
                broken += 1
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(rows)} job(s) read from {len(a.from_files)} saved page(s), against "
         f"{said if said is not None else 'no count'} stated by the page.")
    if nxt:
        note(f"the last page's own pager links the next one: {nxt}")
    if broken:
        note(f"{broken} card(s) did not read (no title, address, employer, place or salary).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Vietnam, TopCV: the job list, from the pages the user's browser saved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.add_argument("--read-at", help="the UTC minute the pages were read, YYYY-MM-DDTHH:MMZ (default: now)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
