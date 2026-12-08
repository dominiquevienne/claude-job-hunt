#!/usr/bin/env python3
"""NZ Government Jobs (`jobs.govt.nz`) — the New Zealand public service's job board, read
through its own search results and its own pager form, against the total the page states.

  jobsgovtnz.py list [--limit N] [--max-pages N]

THE RULES: `*` refuses only `/jobtools/` print, e-mail and login tools and a LinkedIn
callback; the search results and the search action are open.

THE PAGE: `/jobtools/jncustomsearch.searchResults?in_organid=16563&in_jobDate=All` — the
«Find a job» link the home page writes — is rendered by the server: «Results 1 to 20 of N»
and a table of 20 rows (title, agency «at …», location, date listed, closing date, the
contract in the row's `highlight` class, and a link: `jncustomsearch.viewFullSingle?…` or
`/jobs/<place>/<ref>`).

THE PAGER: the page's own `resultsform` — `POST jncustomsearch.searchAction` with the
hidden fields the page writes, `in_pg` set to 20, 40, … and `in_nav=next_set`, as its page
links do. Nothing else is sent: no header of the page's, no field it does not write.

THE WALK: until the distinct rows reach the stated N. A page of repeats only does not stop
it; a page that comes back EMPTY before N is re-read once, ten seconds later — counted and
printed; empty again, the walk stops and says where.

THE RECORD: link (never opened), title, agency, place, contract, pay when the row prints a
number (it prints `<MIN_SAL_PA>` placeholders otherwise), `posted`, `closes`. Title and agency
are scrubbed of e-mail addresses and telephone numbers. Requests go through `_gated`, two
seconds apart.

THE WITNESS: «of N», compared with the distinct rows read.

Measured for #1839, 2026-12-08 21:20–21:40 UTC.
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

HOST = "jobs.govt.nz"
BASE = "https://jobs.govt.nz"
START = BASE + "/jobtools/jncustomsearch.searchResults?in_organid=16563&in_jobDate=All"
ACTION = BASE + "/jobtools/jncustomsearch.searchAction"
PER_PAGE = 20
MAX_PAGES = 200
RETRY_WAIT = 10
sleep = time.sleep

TOTAL = re.compile(r"Results\s+(\d+)\s+to\s+(\d+)\s+of\s+(\d+)")
ROW = re.compile(r'<tr>\s*<td class="job_title">(.*?)</tr>', re.S)
FORM = re.compile(r'<form\b[^>]*\bname="resultsform"[^>]*>(.*?)</form>', re.S | re.I)
HIDDEN = re.compile(r'<input\s+type="hidden"\s+name="(\w+)"\s+value="([^"]*)"', re.I)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# #1829: a NZ fixed number is a 1-digit area code + a 7-digit subscriber number (ITU plan
# T02020000990003, geographic N(S)N 8 digits), written locally as «385 5999» — `seven=True`
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)
# «Surgery Registrars - 2027-2028 - Wellington Region» (2026-12-08): a training-year range is not
# a number — two years 19xx/20xx, the second 0 to 5 after the first, and nothing else
YEARS = re.compile(r"((?:19|20)\d\d)\s*[-\u2013]\s*((?:19|20)\d\d)")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobsgovtnz] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url, form=None):
    """GET `url`, or POST `form` (the page's own fields) to it."""
    gate(url)
    _PACE.wait()
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    headers = {"User-Agent": UA, "Accept": "text/html"}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(wire_url(url), data=data, headers=headers, method="POST" if data else "GET")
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
    """Contacts out of a row's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) or years(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def years(s):
    m = YEARS.fullmatch(s.strip())
    return bool(m) and 0 <= int(m.group(2)) - int(m.group(1)) <= 5


def day(s):
    try:
        return datetime.datetime.strptime((s or "").strip(), "%d-%b-%Y").date().isoformat()
    except ValueError:
        return None


def pay(markup, cls):
    m = re.search(r'<span class="' + cls + r'">(.*?)</span>', markup, re.S)
    v = text(m.group(1)) if m else ""
    v = v.replace(",", "").lstrip("$")
    return float(v) if re.fullmatch(r"\d+(?:\.\d+)?", v) else None


def record(row):
    link = re.search(r'<div class="position">\s*<a\s+href="([^"]+)"[^>]*>(.*?)</a>', row, re.S | re.I)
    if not link:
        return None
    url = urllib.parse.urljoin(BASE + "/jobtools/", html.unescape(link.group(1)))
    title, t1 = scrub(text(link.group(2)) or None)
    at = re.search(r"</div>\s*<div>\s*at\s+(.*?)</div>", row, re.S)
    agency, t2 = scrub(text(at.group(1)) if at else None)
    cell = lambda c: (lambda m: text(m.group(1)) if m else None)(re.search(r'<td class="' + c + r'">(.*?)</td>', row, re.S))
    hl = re.search(r'<div class="highlight\s*([^"]*)"', row)
    lo, hi = pay(row, "minimum-sal"), pay(row, "maximum-sal")
    counter = re.search(r"in_jnCounter=(\d+)", url)
    rid = counter.group(1) if counter else urllib.parse.urlsplit(url).path.rstrip("/").split("/")[-1]
    r = {
        "source": "jobsgovtnz", "country": "NZ", "ledger_id": f"jobsgovtnz:{url}", "id": rid, "url": url,
        "title": title, "employer": agency, "place": cell("job_location") or None,
        "contract": (hl.group(1).strip() or None) if hl else None,
        "pay_min": lo, "pay_max": hi, "currency": "NZD" if (lo or hi) else None,
        "posted": day(cell("job_listed")), "closes": day(cell("job_closing")),
    }
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def page(body):
    """(total, rows, form fields) of a results page — total None if the page has no «of N»."""
    m = TOTAL.search(body or "")
    f = FORM.search(body or "")
    fields = dict(HIDDEN.findall(f.group(1))) if f else None
    return (int(m.group(3)) if m else None), ROW.findall(body or ""), fields


def cmd_list(a):
    code, body = get(START)
    total, rows, fields = page(body)
    if code != 200 or total is None or fields is None:
        die(f"{START}: HTTP {code}, «of N»: {total}, form: {'yes' if fields else 'no'} — the page changed shape or refused.")
    kept, seen, n, repeats, failed, stop, rereads, short = [], set(), 1, 0, None, None, [], []
    while True:
        for row in rows:
            r = record(row)
            if r is None:
                continue
            if r["url"] in seen:
                repeats += 1
                continue
            seen.add(r["url"])
            kept.append(r)
        if 0 < len(rows) < PER_PAGE and len(kept) < total:
            short.append((n, len(rows)))
        if len(kept) >= total:
            stop = "the stated total was reached"
            break
        if not rows:
            stop = f"page {n} came back with no row" + (f" twice, the second time after {RETRY_WAIT} s" if n > 1 else "")
            break
        if n >= a.max_pages:
            stop = f"--max-pages {a.max_pages}"
            break
        n += 1
        form = dict(fields, in_pg=str((n - 1) * PER_PAGE), in_nav="next_set")
        code, body = get(ACTION, form)
        t, rows, f = page(body)
        if code == 200 and not rows:
            sleep(RETRY_WAIT)
            code, body = get(ACTION, form)
            t, rows, f = page(body)
            rereads.append(f"page {n}: {'still empty' if not rows else f'{len(rows)} row(s) on the re-read'}")
        if code != 200 or t is None:
            failed = f"page {n}: HTTP {code}, no «of N»"
            break
        fields = f or fields
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the results, {n} page(s) of {PER_PAGE}: **{len(kept)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) — the list moved under the walk" if repeats else "")
         + (f"; stopped: {stop}" if stop else "") + ".")
    if short:
        note(f"**{len(short)} page(s) brought fewer than {PER_PAGE} rows before the total** — page (rows): "
             + ", ".join(f"{p} ({k})" for p, k in short[:40]) + ".")
    if rereads:
        note(f"{len(rereads)} empty page(s) re-read once after {RETRY_WAIT} s: " + "; ".join(rereads) + ".")
    if len(kept) >= total:
        note(f"the page states {total} — read in full" + (f" ({len(kept) - total} more)" if len(kept) > total else "") + ".")
    else:
        note(f"the page states {total} — **{total - len(kept)} fewer read** ("
             + (f"stopped: {stop}" if stop else "the walk broke") + ").")
    if failed:
        note(f"**the walk broke** — {failed}; the {len(kept)} read are printed.")
    if failed or len(kept) < total:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="NZ Government Jobs (jobs.govt.nz) — every vacancy through its own results and pager form, against the total it states; no vacancy page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy, 20 a page, newest listed first")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
