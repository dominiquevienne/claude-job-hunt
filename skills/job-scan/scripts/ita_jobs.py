#!/usr/bin/env python3
"""Armenia, ITA Jobs (`jobs.ita.am`, the IT Association of Armenia's free job site, every function) — the cards each of
its own boards shows (#2841).

  ita_jobs.py list [--board NAME ...] [--limit N]

THE BOARDS are the ones the site names in its `/llms.txt`: `/vacancies` (every function, «1,956 open» on 2026-12-23),
`/vacancies/remote`, `/vacancies/junior` and one per function (`it`, `software`, `qa`, `data`, `product`,
`analysis`, `design`, `support`, `operations`, `marketing`, `sales`, `finance`, `hr`). Each page states its open
count in its title and shows **12 cards** — «Showing 12 of 40+ openings in HR — work in Armenia first, then newest».
The rest loads through `/api/` or `/vacancies/browse?*`, which `robots.txt` refuses: never asked. So a run is a
declared selection — each board's stated count beside what was read — and exits 0.

THE RECORD (the card only — no job page is opened): id (`/jobs/<id>`), address, title, employer, place and mode as
printed («Armenia · On-site», «Remote · Armenia»), country AM when the place names Armenia, salary as printed,
seniority and function tags, and the card's age as printed («added 4 days ago»). The site's own request that
automated clients report themselves at `/bot-report` is not answered by this tool: that is the user's choice.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "jobs.ita.am"
BOARDS = ("all", "remote", "junior", "it", "software", "qa", "data", "product", "analysis", "design", "support",
          "operations", "marketing", "sales", "finance", "hr")
_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ita-jobs] {msg}", file=sys.stderr)


def board_url(name):
    return f"https://{HOST}/vacancies" + ("" if name == "all" else f"/{name}")


def is_board(url):
    return url in {board_url(b) for b in BOARDS}


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_board(url):
        die(f"{url}: not one of the boards the site names — never sent", EXIT_REFUSED)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def stated(body):
    m = re.search(r"<title>[^<]*?\((\d[\d,]{0,7}) open\)", body or "")
    return int(m.group(1).replace(",", "")) if m else None


CARD = re.compile(r'<h2 class="[^"]*"><a class="card-link-target[^"]*" href="/jobs/([0-9a-f-]{8,40})">(.*?)</a></h2>', re.S)


def cards(body):
    """`[(id, record or None)]` in page order."""
    out = []
    starts = list(CARD.finditer(body or ""))
    for i, m in enumerate(starts):
        blk = body[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(body)]
        ident, title = m.group(1), text(m.group(2))
        # the employer line: a `/companies/` link when the site has a page for it, plain text otherwise
        employer = text((re.search(r'<p class="mt-0\.5[^"]*">(.*?)</p>', blk, re.S) or [0, ""])[1])
        if not (title and employer):
            out.append((ident, None))
            continue
        place = text((re.search(r'<p class="text-ink-soft">([^<]*)</p>', blk) or [0, ""])[1])
        tags = [text(t) for t in re.findall(r'<span class="inline-flex items-center gap-1 rounded-full[^"]*">(.*?)</span>', blk, re.S)]
        out.append((ident, {
            "source": "ita-jobs", "ledger_id": f"ita-jobs:{ident}", "id": ident, "url": f"https://{HOST}/jobs/{ident}",
            "title": title, "employer": employer, "place": place,
            "country": "AM" if place and "Armenia" in place else None,
            "salary": text((re.search(r'<p class="text-ink-faint">([^<]*)</p>', blk) or [0, ""])[1]),
            "tags": [t for t in tags if t],
            "age": text((re.search(r'<p class="text-sm text-ink-faint first-letter:uppercase">([^<]*)</p>', blk) or [0, ""])[1]),
        }))
    return out


def cmd_list(a, get=fetch):
    names = a.board or list(BOARDS)
    bad = [n for n in names if n not in BOARDS]
    if bad:
        die(f"--board: unknown {', '.join(bad)} (one of: {', '.join(BOARDS)}).", EXIT_REFUSED)
    out, seen, broken, said = [], set(), 0, []
    for name in names:
        url = board_url(name)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        n = stated(body)
        got = cards(body)
        if n is None and not got:
            die(f"{url}: HTTP 200, no «(N open)» title and no card — the page changed.")
        if n and not got:
            die(f"{url}: HTTP 200, the title states {n} open and no card was read — the markup changed.")
        said.append(f"{name} {len(got)}/{n if n is not None else '?'}")
        for ident, r in got:
            if ident in seen:
                continue
            seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} distinct card(s) read on {len(names)} board(s) — shown/stated per board: {', '.join(said)}. "
         "Each board shows its first 12 (Armenia first, then newest); the rest loads through `/api/`, which the "
         "site's rules refuse" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title or employer).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Armenia, ITA Jobs: the cards its own boards show.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the 12 cards each board shows, deduplicated")
    s_.add_argument("--board", action="append", help=f"one of {', '.join(BOARDS)}; repeatable; default all")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
