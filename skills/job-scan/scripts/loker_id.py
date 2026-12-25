#!/usr/bin/env python3
"""Indonesia, Loker.id (`www.loker.id`) — the national job list (`/cari-lowongan-kerja`), read from the pages the
user's own browser saved (#2228).

  loker_id.py list                                             no request: says NOT READ and the BROWSER ROUTE (exit 9)
  loker_id.py list --from page1.html [page2.html …]

THE ROUTE: our client is answered 403 (`robots.txt` 2026-12-14, `/disclaimer` 2026-12-24). In a real tab the list showed
without a challenge on 2026-12-10 and 2026-12-24; on 2026-12-14 an interstitial («Un instant…») lifted by itself, without
a click, and under Q75 that does not stop us: the user waits for it and reads after it. A check that asks for a box or a
click stops the tab. So `list` sends nothing and names `https://www.loker.id/cari-lowongan-kerja`; the page's own pager
links `/cari-lowongan-kerja/page/N`, each saved and given to `--from`.

THE PAGE (the owner's saved copy, 2026-12-24, 173 129 B): «12.945 lowongan»; 21 cards `<article class="card" data-id>`,
each with the employer, a title link `https://www.loker.id/<field>/<sub-field>/<slug>.html` repeated by the card's overlay
link, the place («Jakarta Barat», «Remote»), badges — «Prioritas» (promoted), an optional work mode («Hybrid»), the
contract («Full Time», «Part Time», «Kontrak»), the level, the field — the pay when stated («Rp 5.7 - 7 Juta», «Rp 7
Juta»), «Baru» (new) on some, and `<time datetime="2026-12-24 16:31:52">5 jam yang lalu</time>`. The place's own suffix
repeats the contract («Jakarta Barat · Full Time»): the two must agree.

THE DATE: the `datetime` carries no zone. Kept as printed (`posted_local`), never converted: the zone is not on the page.

NEVER EMITTED: logos, the save and «not interested» controls (both lead to a sign-in), anything of an account.

THE TERMS: «Disclaimer», personal use — no reproducing, copying, distributing or commercial use of LokerID content; no
robot is named (read 2026-12-10). On, for one user's own search: the link and the facts, not the advert's text.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys

EXIT_BROKEN, EXIT_PARTIAL, EXIT_BLOCKED = 2, 6, 9

# #1398: what a `list --from` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "location", "contract"), "sweep": ("list",)}

HOST = "www.loker.id"
LIST = f"https://{HOST}/cari-lowongan-kerja"
CARD = re.compile(r'<article class="card\b[^>]*\bdata-id="(\d{1,12})"[^>]*>(.*?)</article>', re.S)
EMPLOYER = re.compile(r'<span class="text-sm text-secondary-600">(.*?)</span>', re.S)
TITLE = re.compile(r'<a class="w-fit"[^>]*href="([^"]+)"><h3[^>]*>(.*?)</h3></a>', re.S)
OVERLAY = re.compile(r'<a class="absolute inset-0[^"]*"[^>]*href="([^"]+)"')
ADDRESS = re.compile(r"https://www\.loker\.id/[a-z0-9-]{1,100}/[a-z0-9-]{1,100}/[a-z0-9-]{1,300}\.html")
PLACE = re.compile(r'<span translate="no" class="mt-0\.5">([^<]{1,200})<span class="md:hidden">\s*·\s*([^<]{1,60})</span>')
BADGE = re.compile(r'<span class="(?:badge badge-small[^"]*|inline-flex items-center gap-x-1\.5[^"]*)">([^<]{1,200})</span>')
PAY = re.compile(r'<span translate="no" class="font-semibold"><span>([^<]{1,100})</span>')
WHEN = re.compile(r'<time class="from-now[^"]*" datetime="(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d)">([^<]{1,60})</time>')
NEW = re.compile(r'<span class="rounded-full bg-green-50[^"]*">Baru</span>')
STATED = re.compile(r'aria-live="polite">([\d.]{1,9}) lowongan</p>')
CURRENT = re.compile(r'aria-current="page">(\d{1,4})</span>')
NEXT = re.compile(r'<a rel="next"[^>]*href="(https://www\.loker\.id/cari-lowongan-kerja/page/(\d{1,4}))"')
JUTA = re.compile(r"^Rp (\d{1,4}(?:\.\d{1,2})?)(?: - (\d{1,4}(?:\.\d{1,2})?))? Juta$")
PROMOTED = "Prioritas"
# #2228, the pilot's ruling of 2026-12-25: the list marks neither, so nothing is counted and no «0» is ever printed
NOT_MARKED = "expired and non-job notices: not marked by the source"


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[loker-id] {msg}", file=sys.stderr)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")).strip() or None


def pay(s):
    """`(min, max)` in IDR from the printed pay: «Rp 5.7 - 7 Juta» → 5 700 000–7 000 000 (the point is a decimal, a
    juta is a million); a single figure, «Rp 7 Juta», is both bounds. Any other form: `(None, None)`, the text kept."""
    m = JUTA.match(text(s) or "")
    if not m:
        return None, None
    lo = int(round(float(m.group(1)) * 1_000_000))
    return lo, int(round(float(m.group(2)) * 1_000_000)) if m.group(2) else lo


def cards(page):
    out = []
    for m in CARD.finditer(page or ""):
        ident, c = m.group(1), m.group(2)
        t, ov = TITLE.search(c), OVERLAY.search(c)
        url = htmlmod.unescape(t.group(1)) if t else None
        if not (url and ADDRESS.fullmatch(url) and ov and htmlmod.unescape(ov.group(1)) == url):
            url = None
        emp, where, p, w = EMPLOYER.search(c), PLACE.search(c), PAY.search(c), WHEN.search(c)
        badges = [text(b) for b in BADGE.findall(c)]
        promoted = bool(badges) and badges[0] == PROMOTED
        rest = badges[1:] if promoted else badges
        # the last three are contract, level, field; one before them is the work mode, when printed
        contract, level, field = (rest[-3:] if len(rest) >= 3 else (None, None, None))
        mode = rest[-4] if len(rest) == 4 else None
        if len(rest) > 4 or not where or text(where.group(2)) != contract:
            contract = None                         # the place's own suffix repeats the contract, or nothing is read
        location = text(where.group(1)) if where else None
        lo, hi = pay(p.group(1)) if p else (None, None)
        out.append({
            "source": "loker-id", "country": "ID", "id": ident, "ledger_id": f"loker-id:{ident}",
            "url": url, "title": text(t.group(2)) if t else None, "employer": text(emp.group(1)) if emp else None,
            "location": location, "remote": location == "Remote", "work_mode": mode,
            "contract": contract, "level": level, "field": field, "promoted": promoted,
            "salary": text(p.group(1)) if p else None, "salary_min": lo, "salary_max": hi,
            "salary_currency": "IDR" if lo is not None else None,
            "posted_local": f"{w.group(1)}T{w.group(2)}" if w else None, "posted_ago": text(w.group(3)) if w else None,
            "new": bool(NEW.search(c)),
        })
    return out


def stated(page):
    m = STATED.search(page or "")
    return int(m.group(1).replace(".", "")) if m else None


def next_page(page):
    """The page's own «Next» link, named only when it is the page after the current one."""
    cur, nxt = CURRENT.search(page or ""), NEXT.search(page or "")
    return nxt.group(1) if cur and nxt and int(nxt.group(2)) == int(cur.group(1)) + 1 else None


def cmd_list(a):
    if not a.from_files:
        die(f"[loker-id] NOT READ — this host answers our client 403; **not a server that is down, NOT an empty board "
            f"and NOT a zero**, and running this again will not help. BROWSER ROUTE: open {LIST} in the user's own "
            f"browser. An interstitial that lifts by itself is waited out (Q75); a check that asks for a box or a click "
            f"stops the reading — nothing is clicked for them. Save the page («Web page, HTML only») and run "
            f"`loker_id.py list --from <file>`; for more, the `/cari-lowongan-kerja/page/N` addresses the page's own "
            f"pager links. Report how many were read out of the count the page states.", EXIT_BLOCKED)
    seen, rows, broken, said, nxt = set(), [], 0, None, None
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found = cards(page)
        if not found:
            die(f"{f}: no job card (`article.card` with `data-id`) — not the saved list page, or the page changed "
                f"shape.", EXIT_PARTIAL)
        said = said if said is not None else stated(page)
        nxt = next_page(page)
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
         f"{said if said is not None else 'no count'} stated by the page; {NOT_MARKED}.")
    if nxt:
        note(f"the last page's own pager links the next one: {nxt}")
    if broken:
        note(f"{broken} card(s) did not read (no title, address, employer, place or contract).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Indonesia, Loker.id: the job list, from the pages the user's browser saved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
