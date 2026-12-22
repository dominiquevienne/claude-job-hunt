#!/usr/bin/env python3
"""ABLJobs (`abljobs.com`, worldwide): an index of vacancies taken from employers' own careers pages, with a page
per country, town and field. A country's pages, read over HTTP. Issue #2697.

  abljobs.py list --country bahamas [--limit N]

THE RULES (`robots.txt`, 200, 2 658 B, 2026-12-22): `*` allows `/` and refuses `/login.php` and a few script
paths. A comment says «AI crawlers are WELCOME, deliberately». No crawl delay; 2 s is ours. Claude-User.

THE TERMS: `/` links no terms page, only «Privacy» (`/privacy.html`, «Last updated: 13 December 2026»), which
describes how visits are counted «to … keep out automated scrapers» and forbids nothing: `none-found`.

THE ROUTE: `/jobs/<country>/` states «<N> live listings» and shows the latest 50 («Newest openings»), each row
linking the employer's own job page with its title, employer, place and the date ABLJobs first saw it. The country
page links its town and field pages (`/jobs/<country>/<town>/`, `/jobs/<country>/field/<field>/`), each with its
own latest 50; the adapter reads the country page and every such page it links, once, and removes repeats by the
employer's address. «See all N» leads to `/login.php`, which the rules refuse, so the listings beyond the pages'
latest 50 are not reachable: the run says how many of N it reached. Only the country slugs in COUNTRIES are read,
never a composed one; no employer page is requested.

THE RECORD: the employer's job address (also the id), the title, the employer, the place, the first-seen date, and
the page it was read on.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "abljobs.com"
BASE = f"https://{HOST}"
# slug → ISO2. A slug enters this table only when a search result or a page has named it.
COUNTRIES = {"bahamas": "BS"}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STATED_RE = re.compile(r'<p class="updated[^"]*"><b>([\d,]+)</b> live listings')
BOARD_RE = re.compile(r'(?s)<section class="board">\s*<h2>Newest openings</h2>(.*?)</section>')
ROW_RE = re.compile(r'(?s)<li><span class="r">\d+</span><span class="nm"><a href="(https?://[^"]+)"[^>]*>(.*?)</a>'
                    r'<span class="job-co">(.*?)</span></span><span class="ct">([^<]*)</span></li>')
MAX_PAGES = 60
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[abljobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def sub_re(slug):
    return re.compile(rf'href="(/jobs/{re.escape(slug)}/(?:field/)?[a-z0-9-]+/)"')


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    ok = any(re.fullmatch(rf"/jobs/{re.escape(s)}/(?:(?:field/)?[a-z0-9-]+/)?", parts.path) for s in COUNTRIES)
    if parts.query or not ok:
        die(f"{url}: only a country page of the table and the pages it links are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def rows(page):
    """The «Newest openings» rows of a page, or None when the page has no such board."""
    m = BOARD_RE.search(re.sub(r"(?s)<script.*?</script>", "", page))
    return ROW_RE.findall(m.group(1)) if m else None


def record(row, iso2, read_on):
    url, title, co, seen = row
    title = text(title)
    if not title:
        return None
    parts = [p.strip() for p in text(co).split("·")]
    return {
        "source": "abljobs", "country": iso2, "ledger_id": f"abljobs:{url}", "id": url,
        "title": title, "employer": parts[0] or None if parts else None,
        "place": parts[1] if len(parts) > 1 and parts[1] else None,
        "first_seen": seen.strip() or None, "read_on": read_on, "url": url,
    }


def cmd_list(a):
    if a.country not in COUNTRIES:
        die(f"--country {a.country}: not in the table ({', '.join(sorted(COUNTRIES))}) — never composed", EXIT_REFUSED)
    iso2, home = COUNTRIES[a.country], f"{BASE}/jobs/{a.country}/"
    code, page = request(home)
    if code != 200:
        die(f"{home}: HTTP {code}", EXIT_PARTIAL)
    m = STATED_RE.search(page)
    if not m:
        die(f"{home}: no «N live listings» — the page has changed", EXIT_PARTIAL)
    stated = int(m.group(1).replace(",", ""))
    subs = sorted(set(sub_re(a.country).findall(page)) - {f"/jobs/{a.country}/"})
    seen, emitted, bad, pages, failed = set(), 0, 0, 0, []
    for url, body in [(home, page)] + [(BASE + s, None) for s in subs][:MAX_PAGES]:
        if body is None:
            code, body = request(url)
            if code != 200:
                failed.append(f"{url} ({code})")
                continue
        pages += 1
        got = rows(body)
        if got is None:
            failed.append(f"{url} (no «Newest openings»)")
            continue
        for row in got:
            r = record(row, iso2, urllib.parse.urlsplit(url).path)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    note(f"{a.country}: {emitted} emitted, {bad} rows that do not read, {len(seen)} distinct over {pages} page(s) "
         f"(the country page and the {len(subs)} it links); the country page states {stated}")
    note(f"{max(stated - len(seen), 0)} of {stated} not reachable: each page shows its latest 50, and «See all» leads "
         "to /login.php, which the rules refuse. No employer page is read.")
    if failed:
        note("pages that did not read: " + "; ".join(failed))
    if bad or failed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ABLJobs (worldwide) — a country's pages. Issue #2697.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="a country page and the town and field pages it links")
    s.add_argument("--country", required=True, help=f"one of: {', '.join(sorted(COUNTRIES))}")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
