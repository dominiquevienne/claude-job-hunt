#!/usr/bin/env python3
"""France, Option Carrière (`www.optioncarriere.com`, the Careerjet network) — the job list read from the pages the
user's own browser saved (#1107).

  optioncarriere.py list                                     no request: says NOT READ and the BROWSER ROUTE (exit 9)
  optioncarriere.py list --from page1.html [page2.html …] [--read-at 2026-12-24T11:05Z]

THE ROUTE: our client is served a verification page (HTTP 200, «Vérification requise», 2026-10-09 and 2026-12-08), never
defeated. A tab of the user's own browser shows the list (the pilot's tab, 2026-12-24, and the page the owner saved from
it). So `list` sends nothing and names the address to open, `https://www.optioncarriere.com/emploi`. The page's «Page
suivante» is a button, not a link: **the user reads one page unless they page on**, and saves each page they read.

THE PAGE (the owner's saved copy, 2026-12-24, 459 795 B): the meta description states the count («Consultez nos 378396
offres d'emploi en France»); 20 cards `article.job` with `data-url="/jobad/<id>"`, the title link to
`https://www.optioncarriere.com/jobad/<id>`, the employer (`p.company`), the place (`ul.location`), the salary when given
(`ul.salary`, «27 600-31 550 €/an»), a relative date («Il y a 2 heures», «Il y a 3 jours») and, on some, «Postuler
facilement».

NEVER EMITTED: the description (an excerpt of the employer's text), the save form and its tokens.

THE DATE: «Il y a N minute(s)/heure(s)/jour(s)/semaine(s)/mois», «Aujourd'hui», «Hier». `posted_at` is counted back from
`--read-at` (default: now) with a `posted_precision`; any other phrase leaves both null and keeps `posted_ago`.

THE TERMS: none found after search (2026-12-24: footer, `/about-us`, `/faqs`, `/privacy-policy`) — on by default (Q96).
The API's terms (`/partners/api/terms-and-conditions`) bind the API, which this script does not use; the card quotes them.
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
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}

HOST = "www.optioncarriere.com"
LIST = f"https://{HOST}/emploi"
CARD = re.compile(r'<article class="job clicky" data-url="/jobad/([a-z0-9]{8,64})"(.*?)</article>', re.S)
TITLE = re.compile(r'<h2>\s*<a href="([^"]+)" title="([^"]*)"')
COMPANY = re.compile(r'<p class="company">(.*?)</p>', re.S)
LOCATION = re.compile(r'<ul class="location">(.*?)</ul>', re.S)
SALARY = re.compile(r'<ul class="salary">(.*?)</ul>', re.S)
WHEN = re.compile(r'<span class="badge badge-r badge-s badge-icon">(.*?)</span>', re.S)
STATED = re.compile(r'<meta name="description" content="Consultez nos (\d{1,9}) offres d')
AGO = re.compile(r"^Il y a (\d{1,3}) (minute|heure|jour|semaine|mois)s?$")


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[optioncarriere] {msg}", file=sys.stderr)


def text(s):
    s = re.sub(r"<svg.*?</svg>", " ", s or "", flags=re.S)
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")).strip() or None


def posted(phrase, read_at):
    """`(posted_at, precision)` counted back from `read_at`, or `(None, None)` for a phrase not known."""
    p = (phrase or "").strip()
    if p == "Aujourd'hui":
        return read_at.date().isoformat(), "day"
    if p == "Hier":
        return (read_at - dt.timedelta(days=1)).date().isoformat(), "day"
    m = AGO.match(p)
    if not m:
        return None, None
    n, unit = int(m.group(1)), m.group(2)
    if unit in ("minute", "heure"):
        delta = dt.timedelta(minutes=n) if unit == "minute" else dt.timedelta(hours=n)
        return (read_at - delta).strftime("%Y-%m-%dT%H:00Z"), "hour"
    if unit in ("jour", "semaine"):
        return (read_at - dt.timedelta(days=n * (7 if unit == "semaine" else 1))).date().isoformat(), \
            ("day" if unit == "jour" else "week")
    y, mo = divmod(read_at.year * 12 + read_at.month - 1 - n, 12)
    return f"{y:04d}-{mo + 1:02d}", "month"


def cards(page, read_at):
    out = []
    for m in CARD.finditer(page or ""):
        ident, c = m.group(1), m.group(2)
        t = TITLE.search(c)
        url = htmlmod.unescape(t.group(1)) if t else None
        if url != f"https://{HOST}/jobad/{ident}":
            url = None
        co, loc, sal, when = COMPANY.search(c), LOCATION.search(c), SALARY.search(c), WHEN.search(c)
        ago = text(when.group(1)) if when else None
        at, precision = posted(ago, read_at)
        place = text(loc.group(1)) if loc else None
        out.append({
            "source": "optioncarriere", "country": "FR", "id": ident, "ledger_id": f"optioncarriere:{ident}",
            "url": url, "title": text(htmlmod.unescape(t.group(2))) if t else None,
            "employer": text(co.group(1)) if co else None,
            "place": place, "city": place.split(",")[0].strip() if place else None,
            "salary": text(sal.group(1)) if sal else None,
            "easy_apply": "Postuler facilement" in c,
            "posted_ago": ago, "posted_at": at, "posted_precision": precision,
        })
    return out


def stated(page):
    m = STATED.search(page or "")
    return int(m.group(1)) if m else None


def read_at_of(s):
    if not s:
        return dt.datetime.now(dt.timezone.utc)
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        die(f"--read-at {s!r}: expected YYYY-MM-DDTHH:MMZ, the UTC minute the pages were read")


def cmd_list(a):
    if not a.from_files:
        die(f"[optioncarriere] NOT READ — this host serves our client a verification page (HTTP 200, «Vérification "
            f"requise»), never defeated; **not a server that is down, NOT an empty board and NOT a zero**, and running "
            f"this again will not help. BROWSER ROUTE: open {LIST} in the user's own browser; if it shows a check, the "
            f"user passes it, nothing is clicked for them. Save the page («Web page, HTML only») and run "
            f"`optioncarriere.py list --from <file>`. The user reads one page unless they page on («Page suivante», "
            f"then save that page too). Report how many were read out of the count the page states.", EXIT_BLOCKED)
    when = read_at_of(a.read_at)
    seen, rows, broken, said = set(), [], 0, None
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found = cards(page, when)
        if not found:
            die(f"{f}: no job card (`article.job`) — not the saved list page, or the page changed shape.", EXIT_PARTIAL)
        said = said if said is not None else stated(page)
        for r in found:
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if all(r[k] for k in RUN_CONTRACT["fields"]):
                rows.append(r)
            else:
                broken += 1
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(rows)} job(s) read from {len(a.from_files)} saved page(s), against "
         f"{said if said is not None else 'no count'} stated by the page.")
    if broken:
        note(f"{broken} card(s) did not read (no title, address, employer or place).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="France, Option Carrière: the job list, from pages the user's browser saved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.add_argument("--read-at", help="the UTC minute the pages were read, YYYY-MM-DDTHH:MMZ (default: now)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
