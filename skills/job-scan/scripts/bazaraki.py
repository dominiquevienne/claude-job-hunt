#!/usr/bin/env python3
"""Cyprus, Bazaraki (`www.bazaraki.com`, BZRK LTD) — the «Jobs» section of Cyprus's general classifieds site, read from
the pages the user's own browser shows (#2845).

  bazaraki.py list                                        no request: says NOT READ and the BROWSER ROUTE (exit 9)
  bazaraki.py list --from page1.html [page2.html …] [--read-at 2026-12-24T11:05Z]

THE ROUTE: our client is served a challenge (HTTP 403, 2026-12-23 17:31:58Z), never defeated. A tab of the user's own
browser shows the list without one (the pilot's tab, 2026-12-24, and the page the owner saved from it). So `list` sends
nothing and names the address to open: `https://www.bazaraki.com/jobs-and-services/`, then the `?page=N` addresses the
page's own pager links. `list --from` reads the pages saved from that tab («Web page, HTML only»).

THE PAGE (the owner's saved copy, 2026-12-24, 917 484 B): `h1[data-component=ListingTitleDesktop]` states the count
(«Jobs in Cyprus 842»); 60 cards `div[data-component=JobCardDesktop]` (schema.org JobPosting microdata: `title`,
`salaryCurrency`, `baseSalary`), each with a VIP or TOP tag when promoted (promoted cards repeat: deduped by id), the
salary as printed («€1.250», «€ 1.500 - 2.500», «Salary is negotiable»), the features («Full-time · From 1 year ·
On-site»), a relative date and the place («2 hours ago … Limassol — Agios Athanasios»), and the link
`data-marker="listing-advert_card-advert:<id>"` to `/adv/<id>_<slug>/`.

NEVER EMITTED: the poster's name (an `<img alt>` and a bold span beside a «verified» badge — a person or a company, the
card does not say which), the description (it carries phone numbers and e-mail addresses), the favourite button.

THE DATE: the card says «Today», «Yesterday», «N hour(s) ago», «N day(s) ago», «N week(s) ago», «N month(s) ago» or «N
year(s) ago». `posted_at` is counted back from `--read-at` (default: now) with a `posted_precision` of hour, day,
week, month or year — never a day the card does not give; any other phrase leaves both null and keeps `posted_ago`.

THE TERMS: «Terms and conditions» § 4.1 and § 5.3.1 (f) forbid automated access and scraping, and § 4 forbids using the
content to train or operate models; but the rules name `ClaudeBot` and `anthropic-ai` with `Allow: /` — the more
permissive text applies (Q52, the pilot's ruling on #2845). On by default; the card quotes both. § 5.3.1 (l) forbids
bypassing access measures: this script sends no request at all.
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
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place"), "sweep": ("list",)}

HOST = "www.bazaraki.com"
LIST = f"https://{HOST}/jobs-and-services/"
ADV = re.compile(r"https://www\.bazaraki\.com/adv/(\d{1,10})_[a-z0-9-]{0,120}/")
CARD = re.compile(r'<div data-component="JobCardDesktop"(.*?)</li>', re.S)
MARKER = re.compile(r'data-marker="listing-advert_card-advert:(\d{1,10})"[^>]*href="([^"]+)"')
TITLE = re.compile(r'<meta itemprop="title" content="([^"]*)">')
CURRENCY = re.compile(r'<meta itemprop="salaryCurrency" content="([A-Z]{3})">')
BASE_SALARY = re.compile(r'<meta itemprop="baseSalary" content="(\d{1,9})">')
TAG = re.compile(r'data-slot="tag"[^>]*>(VIP|TOP)<')
SALARY = re.compile(r'<span class="text-base-foreground truncate text-base leading-6 font-medium">([^<]*)<')
FEATURE = re.compile(r'<span class="text-sm leading-5 whitespace-nowrap text-base-muted-foreground">([^<]*)<')
WHEN_WHERE = re.compile(r'<p class="text-base-muted-foreground line-clamp-2 text-sm leading-5">([^<]*?)(?:<!-- -->)?&nbsp;'
                        r'<svg.*?</svg>&nbsp;(?:<!-- -->)?([^<]*)</p>', re.S)
STATED = re.compile(r'<h1 data-component="ListingTitleDesktop"[^>]*>.*?font-light">&nbsp;(?:<!-- -->)?([\d\s,.]{1,9})</span>', re.S)
PAGER = re.compile(r'data-marker="listing-pager-page:(\d{1,4})"[^>]*href="(https://www\.bazaraki\.com/jobs-and-services/'
                   r'(?:\?page=\d{1,4})?)"')
AGO = re.compile(r"^(\d{1,3}) (hour|day|week|month|year)s? ago$")

WORK_MODE = {"On-site": "on-site", "Remote": "remote", "Hybrid": "hybrid"}
JOB_TYPE = {"Full-time", "Part-time", "Temporary", "Freelance", "Internship", "Seasonal"}
EXPERIENCE = re.compile(r"^(Without experience|From \d{1,2} years?|Any)$")


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bazaraki] {msg}", file=sys.stderr)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")).strip() or None


def posted(phrase, read_at):
    """`(posted_at, precision)` counted back from `read_at`, or `(None, None)` for a phrase not known."""
    p = (phrase or "").strip()
    if p == "Today":
        return read_at.date().isoformat(), "day"
    if p == "Yesterday":
        return (read_at - dt.timedelta(days=1)).date().isoformat(), "day"
    m = AGO.match(p)
    if not m:
        return None, None
    n, unit = int(m.group(1)), m.group(2)
    if unit == "hour":
        return (read_at - dt.timedelta(hours=n)).strftime("%Y-%m-%dT%H:00Z"), "hour"
    if unit in ("day", "week"):
        return (read_at - dt.timedelta(days=n * (7 if unit == "week" else 1))).date().isoformat(), unit
    if unit == "month":
        y, mo = divmod(read_at.year * 12 + read_at.month - 1 - n, 12)
        return f"{y:04d}-{mo + 1:02d}", "month"
    return f"{read_at.year - n:04d}", "year"


def cards(page, read_at):
    out = []
    for m in CARD.finditer(page or ""):
        c = m.group(1)
        mk, t = MARKER.search(c), TITLE.search(c)
        url = htmlmod.unescape(mk.group(2)) if mk else None
        a = ADV.fullmatch(url or "")
        ident = mk.group(1) if mk else None
        if not (a and a.group(1) == ident):
            url = None
        cur, base, tag, sal = CURRENCY.search(c), BASE_SALARY.search(c), TAG.search(c), SALARY.search(c)
        feats = [f.strip() for f in FEATURE.findall(c)]
        ww = WHEN_WHERE.search(c)
        ago, where = (text(ww.group(1)), text(ww.group(2))) if ww else (None, None)
        at, precision = posted(ago, read_at)
        out.append({
            "source": "bazaraki", "country": "CY", "id": ident, "ledger_id": f"bazaraki:{ident}" if ident else None,
            "url": url, "title": text(htmlmod.unescape(t.group(1))) if t else None,
            "salary": text(sal.group(1)) if sal else None,
            "salary_amount": int(base.group(1)) if base else None,
            "salary_currency": cur.group(1) if cur and base else None,
            "promoted": tag.group(1) if tag else None,
            "job_type": next((f for f in feats if f in JOB_TYPE), None),
            "experience": next((f for f in feats if EXPERIENCE.match(f)), None),
            "work_mode": next((WORK_MODE[f] for f in feats if f in WORK_MODE), None),
            "posted_ago": ago, "posted_at": at, "posted_precision": precision,
            "place": where, "city": where.split(" — ")[0].strip() if where else None,
        })
    return out


def stated(page):
    m = STATED.search(page or "")
    return int(re.sub(r"\D", "", m.group(1))) if m and re.sub(r"\D", "", m.group(1)) else None


def pages_named(page):
    return {int(n): u for n, u in PAGER.findall(page or "")}


def read_at_of(s):
    if not s:
        return dt.datetime.now(dt.timezone.utc)
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        die(f"--read-at {s!r}: expected YYYY-MM-DDTHH:MMZ, the UTC minute the pages were read")


def cmd_list(a):
    if not a.from_files:
        die(f"[bazaraki] NOT READ — this host serves our client a challenge (HTTP 403, 2026-12-23), never defeated; "
            f"**not a server that is down, NOT an empty board and NOT a zero**, and running this again will not help. "
            f"BROWSER ROUTE: open {LIST} in the user's own browser; if it shows a check, the user passes it, nothing is "
            f"clicked for them. Save the page («Web page, HTML only») and run `bazaraki.py list --from <file>`; for more, "
            f"the `?page=N` addresses the page's own pager links. Report how many were read out of the count the page "
            f"states.", EXIT_BLOCKED)
    when = read_at_of(a.read_at)
    seen, rows, broken, said, named = set(), [], 0, None, {}
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found = cards(page, when)
        if not found:
            die(f"{f}: no job card (`JobCardDesktop`) — not the saved list page, or the page changed shape.", EXIT_PARTIAL)
        said = said if said is not None else stated(page)
        named.update(pages_named(page))
        for r in found:
            if r["id"] in seen:
                continue
            if r["id"]:
                seen.add(r["id"])
            if all(r[k] for k in RUN_CONTRACT["fields"]):
                rows.append(r)
            else:
                broken += 1
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    promoted = sum(1 for r in rows if r["promoted"])
    note(f"{len(rows)} job(s) read from {len(a.from_files)} saved page(s), {promoted} promoted (VIP/TOP, deduped), "
         f"against {said if said is not None else 'no'} stated by the page.")
    more = sorted(n for n in named if n > len(a.from_files))
    if more:
        note(f"the page's own pager links page {more[0]} ({named[more[0]]}); the last page it links is {more[-1]}.")
    if broken:
        note(f"{broken} card(s) did not read (no title, address, id or place).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Cyprus, Bazaraki: the Jobs section, from the pages the user's browser saved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.add_argument("--read-at", help="the UTC minute the pages were read, YYYY-MM-DDTHH:MMZ (default: now)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
