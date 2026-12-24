#!/usr/bin/env python3
"""Serbia, Lako Do Posla (`www.lakodoposla.com`) — the newest adverts (`/oglasi`), read from the page the user's own
browser saved (#2189).

  lakodoposla.py list                                        no request: says NOT READ and the BROWSER ROUTE (exit 9)
  lakodoposla.py list --from page.html [other.html …]

THE ROUTE: the site is a Next.js export whose list is filled by script — what our client receives for `/oglasi` holds no
advert (2026-12-10). A tab of the user's own browser shows it (the pilot's tab and the page the owner saved, 2026-12-24).
So `list` sends nothing and names `https://www.lakodoposla.com/oglasi`.

THE RULES: `*` refuses `/*?` — every address with a query. `/oglasi` has none and is allowed; **its pager (`?page=N`) is
refused**, so only page 1 is read, and the run says the rest is refused by the site's rules (bound 1) unless the user
sets `override_robots`. The category and city pages the page links (`/oglasi/kategorije/<x>`, `/oglasi/vrste/<x>`,
`/poslovi/<city>`) carry no query: each is an allowed, narrower page 1 to save and give to `--from`.

THE PAGE (the owner's saved copy, 2026-12-24, 170 370 B): «131 rezultata vaše pretrage»; 21 cards, each with the employer
(`/poslodavci/<id>`), the title link `/oglasi/<slug>-<id>` with its `<h3>`, the place (beside the location icon, «Beograd
+2» when it names more), and the dates beside the clock icon («24.12.2026 - 23.01.2027»: published, then closing). The
class names are generated and change: the parser keys on the addresses and the two icons, never on a class.

NEVER EMITTED: logos, the save (star) control.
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
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "city", "posted_at"), "sweep": ("list",)}

HOST = "www.lakodoposla.com"
LIST = f"https://{HOST}/oglasi"
TITLE = re.compile(r'<a class="[^"]*\bh5" href="(https://www\.lakodoposla\.com/oglasi/([a-z0-9-]{1,200})-(\d{1,9}))">'
                   r'<h3 class="h5">(.*?)</h3></a>', re.S)
EMPLOYER = re.compile(r'<a class="[^"]*" href="https://www\.lakodoposla\.com/poslodavci/\d{1,9}">([^<]*)</a>')
PLACE = re.compile(r'<img [^>]*location\.[^>]*><span>([^<]*)<strong>([^<]*)</strong></span>')
DATES = re.compile(r'<img [^>]*clock\.[^>]*><span>\s*(\d{2})\.(\d{2})\.(\d{4})\s*-\s*(\d{2})\.(\d{2})\.(\d{4})\s*</span>')
STATED = re.compile(r'<p>(\d{1,7}) rezultata vaše pretrage</p>')
PAGER = re.compile(r'href="(https://www\.lakodoposla\.com/oglasi\?page=(\d{1,4}))"')


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[lakodoposla] {msg}", file=sys.stderr)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")).strip() or None


def day(d, m, y):
    try:
        return dt.date(int(y), int(m), int(d)).isoformat()
    except ValueError:
        return None


def cards(page):
    page = page or ""
    titles = list(TITLE.finditer(page))
    out = []
    for k, t in enumerate(titles):
        pre = page[titles[k - 1].end() if k else 0:t.start()]
        post = page[t.end():titles[k + 1].start() if k + 1 < len(titles) else len(page)]
        emp = EMPLOYER.findall(pre)
        place, dates = PLACE.search(post), DATES.search(post)
        more = text(place.group(2)) if place else None
        posted = day(*dates.groups()[:3]) if dates else None
        closes = day(*dates.groups()[3:]) if dates else None
        out.append({
            "source": "lakodoposla", "country": "RS", "id": t.group(3), "ledger_id": f"lakodoposla:{t.group(3)}",
            "url": t.group(1), "title": text(t.group(4)), "employer": text(emp[-1]) if emp else None,
            "city": text(place.group(1)) if place else None,
            "more_places": int(more[1:]) if more and re.fullmatch(r"\+\d{1,3}", more) else 0,
            "posted_at": posted, "closes_at": closes if posted and closes and closes >= posted else None,
        })
    return out


def stated(page):
    m = STATED.search(page or "")
    return int(m.group(1)) if m else None


def cmd_list(a):
    if not a.from_files:
        die(f"[lakodoposla] NOT READ — this site's list is filled by script and what our client receives holds no "
            f"advert; **not a server that is down, NOT an empty board and NOT a zero**, and running this again will not "
            f"help. BROWSER ROUTE: open {LIST} in the user's own browser; if it shows a check, the user passes it, "
            f"nothing is clicked for them. Save the page («Web page, HTML only») and run `lakodoposla.py list --from "
            f"<file>`. Its pager (`?page=N`) is refused by the site's rules: page 1 only. A category or city page the "
            f"list links (`/oglasi/kategorije/…`, `/poslovi/…`) has no query and may be saved too.", EXIT_BLOCKED)
    seen, rows, broken, said, pages = set(), [], 0, None, set()
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found = cards(page)
        if not found:
            die(f"{f}: no advert card — not a saved list page, or the page changed shape.", EXIT_PARTIAL)
        said = said if said is not None else stated(page)
        pages.update(int(n) for _, n in PAGER.findall(page) if int(n) > 1)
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
    note(f"{len(rows)} of {said if said is not None else 'an unstated number'} read from {len(a.from_files)} saved "
         f"page(s).")
    if pages:
        note(f"pages 2+ (the pager links up to {max(pages)}) are refused by the site's rules (`Disallow: /*?`): NOT READ, "
             f"neither absent nor zero; only `override_robots` set by the user opens them.")
    if broken:
        note(f"{broken} card(s) did not read (no title, address, employer, place or date).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Serbia, Lako Do Posla: the newest adverts, from the page the user's browser saved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
