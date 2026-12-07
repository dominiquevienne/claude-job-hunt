#!/usr/bin/env python3
"""Job.nc (`job.nc`, New Caledonia) — «Trouvez un emploi en Nouvelle Calédonie», the territory's private board.

  jobnc.py jobs [--limit N]

THE LIST AND ITS LAST PAGE

`/offres` is a Drupal view, «les dernières offres»: a table of ten rows a page,
paged by `?page=N` from 0, and its pager names its own end — «dernier »»
→ `/offres?page=9` on 2026-12-07. **No total is stated**, so the last page the
pager declares is the witness: `jobs` reads page 0 to that page, says how
many it read, and calls the run PARTIAL if a page in that range answers
anything but rows.

EACH ROW

the title and the advert's address (`/offres/<slug>` — the slug is the only
identifier the board shows, and it is the ledger key), the first line of the
advert as a teaser, «Posté par» the employer, «Lieu», the date as an ISO
stamp in `content=` (`2026-12-07T15:14:18+11:00`), «Type de contrat». The
teaser is free text and goes through the e-mail and telephone scrub; any
marker is declared.

THE RATE IS THE HOST'S

The rules write `Crawl-delay: 10` for `*` (2026-12-07); `Pace` reads it, so a
full run of ten pages takes about a minute and a half.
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
from _withheld import is_date, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "job.nc"
LIST = f"https://{HOST}/offres"
ROW = re.compile(r'(?s)<tr\s+class="[^"]*">(.*?)</tr>')   # the view writes `<tr  class=` — two spaces
TITLE = re.compile(r'(?s)views-field-title[^>]*>\s*<strong><a href="(/offres/[^"?#]+)">(.*?)</a></strong>(.*?)</td>')
FIELD = re.compile(r'(?s)<strong>\s*([^<:]+?)\s*:\s*</strong>\s*([^<]*)')
STAMP = re.compile(r'content="(\d{4}-\d{2}-\d{2})T[^"]*"')
CONTRACT = re.compile(r"Type de contrat\s*:\s*</strong>\s*([^<]+)")
LAST = re.compile(r'<li class="pager-last[^"]*">\s*<a[^>]*href="/offres\?page=(\d+)"')

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{4,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 6               # New Caledonian numbers are six digits (`26 12 34`), +687 before

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1567: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobnc] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host writes `Crawl-delay: 10`; `Pace` reads it and it wins over our own 2 s.
_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s or ""))


def page_url(n):
    return LIST if n == 0 else f"{LIST}?page={n}"


def rows_of(page):
    out = []
    for row in ROW.findall(page):
        t = TITLE.search(row)
        if not t:
            continue
        slug = t.group(1).rsplit("/", 1)[-1]
        fields = {text(k): text(v) for k, v in FIELD.findall(row)}
        stamp = STAMP.search(row)
        contract = CONTRACT.search(row)
        rec = {
            "source": "jobnc", "country": "NC",
            "ledger_id": f"jobnc:{slug}", "id": slug,
            "url": urllib.parse.urljoin(LIST, t.group(1)),
            "title": text(t.group(2)) or None,
            "teaser": scrub(text(t.group(3))) or None,
            "employer": fields.get("Posté par") or None,
            "location": fields.get("Lieu") or None,
            "posted": stamp.group(1) if stamp else None,
            "contract": text(contract.group(1)) if contract else None,
        }
        held = taken(rec)
        if held:
            rec["withheld_fields"] = held
            if withheld_a_contact(held):
                rec["contacts_withheld"] = True
        out.append(rec)
    return out


def cmd_jobs(a):
    code, page = fetch(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}.")
    last = LAST.search(page)
    last = int(last.group(1)) if last else 0
    seen, emitted, empty, n = set(), 0, [], 0
    while True:
        got = rows_of(page)
        if not got:
            empty.append(n)
        for rec in got:
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        n += 1
        if n > last or (a.limit and emitted >= a.limit):
            break
        code, page = fetch(page_url(n))
        if code != 200:
            empty.append(n)
            break
    note(f"{n} page(s) read; the pager declares pages 0–{last}; {len(seen)} distinct, {emitted} emitted"
         + (f"; **page(s) {empty} answered no row** — a misreading or a cut, not a smaller board" if empty else "")
         + ". **No total is stated**: the witness is the last page the pager declares.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if empty:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="New Caledonian job offers from Job.nc, page by page to the last page its pager declares.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer of the list")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
