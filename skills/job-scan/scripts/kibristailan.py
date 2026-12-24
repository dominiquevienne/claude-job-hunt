#!/usr/bin/env python3
"""Northern Cyprus, Kıbrısta İlan (`www.kibristailan.com`) — the jobs category of a classifieds site
(`/29220/is-ilanlari`), read from the pages the user's own browser saved (#723).

  kibristailan.py list                                    no request: says NOT READ and the BROWSER ROUTE (exit 9)
  kibristailan.py list --from page1.html [page2.html …]

THE ROUTE: our client is served Cloudflare's challenge (403 «Just a moment...», 2026-09-18, 2026-12-10); a tab kept
showing «Vérification de sécurité en cours» past 20 s (2026-12-24). The user passes the check by hand in their own
browser (Q40); nothing is clicked for them. `list` sends nothing and names the address; the page's own pager links
`/29220/is-ilanlari/N`, each saved and given to `--from`.

THE PAGE (the owner's saved copy, 2026-12-24, 59 170 B): «İş İlanları kategorisinde 262 ilan bulundu»; 16 table rows
`tr.satir_link` with `data-href`, the title link `https://www.kibristailan.com/<slug>-<id>`, «Fiyat» (pay: often
«Görüşülür», negotiable, or «0» or empty), the date («23 Aralık 2026») and the place (city, then district).

NEVER EMITTED: the job seekers' own posts («İş arıyorum …», 2 of the 16) — they describe people, not offers; they are
counted and named as skipped. Nor the thumbnails.

THE TERMS: «Site Kullanım Koşulları», no clause on automation (the pilot's tab reading, 2026-12-24) — on; the card
quotes § 19.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys

EXIT_BROKEN, EXIT_PARTIAL, EXIT_BLOCKED = 2, 6, 9

# #1398: what a `list --from` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted_on", "city"), "sweep": ("list",)}

HOST = "www.kibristailan.com"
LIST = f"https://{HOST}/29220/is-ilanlari"
ROW = re.compile(r'<tr class="satir_link c_pointer[^"]*" data-href="([^"]{1,600})">(.*?)</tr>', re.S)
TITLE = re.compile(r'<span class="baslik"><a href="([^"]{1,600})">(.*?)</a>', re.S)
ADDRESS = re.compile(r"https://www\.kibristailan\.com/((?:[a-z0-9-]|%[0-9A-Fa-f]{2}){1,400})-(\d{1,9})")
PAY = re.compile(r'<td class="fiyat visible-sm visible-md visible-lg">(.*?)</td>', re.S)
DATE = re.compile(r'<td class="visible-md visible-lg">\s*(\d{1,2}) (\w{4,7}) (\d{4})\s*</td>')
PLACE = re.compile(r'<td class="visible-sm visible-md visible-lg">\s*<div class="il_ilce">(.*?)</div>', re.S)
STATED = re.compile(r'kategorisinde\s{1,20}<span class="sayi">([\d.]{1,9})</span>\s{1,20}ilan bulundu')
PAGER = re.compile(r'<li class="active"><a>(\d{1,4})</a></li><li><a href="(https://www\.kibristailan\.com/29220/'
                   r'is-ilanlari/(\d{1,4}))">')
SEEKER = re.compile(r"^iş arıyorum\b", re.I)
MONTHS = {"Ocak": 1, "Şubat": 2, "Mart": 3, "Nisan": 4, "Mayıs": 5, "Haziran": 6, "Temmuz": 7, "Ağustos": 8,
          "Eylül": 9, "Ekim": 10, "Kasım": 11, "Aralık": 12}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kibristailan] {msg}", file=sys.stderr)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")).strip() or None


def date_of(m):
    if not m or m.group(2) not in MONTHS:
        return None
    d, y = int(m.group(1)), int(m.group(3))
    return f"{y:04d}-{MONTHS[m.group(2)]:02d}-{d:02d}" if 1 <= d <= 31 else None


def rows(page):
    """`(offers, seekers)`: the job offers read, and how many rows were a job seeker's own post."""
    out, seekers = [], 0
    for href, r in ROW.findall(page or ""):
        t = TITLE.search(r)
        title = text(t.group(2)) if t else None
        if title and SEEKER.match(title):
            seekers += 1
            continue
        url = htmlmod.unescape(t.group(1)).strip() if t else None
        a, b = ADDRESS.fullmatch(url or ""), re.search(r"-(\d{1,9})$", htmlmod.unescape(href).strip())
        ident = a.group(2) if a and b and b.group(1) == a.group(2) else None
        pay = text(PAY.search(r).group(1)) if PAY.search(r) else None
        p = PLACE.search(r)
        spans = [x for x in (text(s) for s in re.findall(r"<span>(.*?)</span>", p.group(1), re.S)) if x] if p else []
        out.append({
            "source": "kibristailan", "country": "CYN", "id": ident,
            "ledger_id": f"kibristailan:{ident}" if ident else None, "url": url if ident else None, "title": title,
            "pay": pay if pay not in (None, "0") else None, "pay_negotiable": pay == "Görüşülür",
            "posted_on": date_of(DATE.search(r)), "city": spans[0] if spans else None,
            "district": spans[1] if len(spans) > 1 else None,
        })
    return out, seekers


def stated(page):
    m = STATED.search(page or "")
    return int(m.group(1).replace(".", "")) if m else None


def cmd_list(a):
    if not a.from_files:
        die(f"[kibristailan] NOT READ — this host serves our client a Cloudflare challenge (HTTP 403), never "
            f"defeated; **not a server that is down, NOT an empty board and NOT a zero**, and running this again will "
            f"not help. BROWSER ROUTE: open {LIST} in the user's own browser; the user passes its check by hand, "
            f"nothing is clicked for them. Save the page («Web page, HTML only») and run `kibristailan.py list --from "
            f"<file>`; for more, the `/29220/is-ilanlari/N` addresses the page's own pager links. Report how many were "
            f"read out of the count the page states.", EXIT_BLOCKED)
    seen, out, broken, skipped, said, nxt = set(), [], 0, 0, None, None
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found, seekers = rows(page)
        if not found and not seekers:
            die(f"{f}: no listing row (`satir_link`) — not the saved jobs page, or the page changed shape.",
                EXIT_PARTIAL)
        skipped += seekers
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
                out.append(r)
            else:
                broken += 1
    for r in out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} job offer(s) read from {len(a.from_files)} saved page(s), against "
         f"{said if said is not None else 'no count'} listing(s) stated by the page; {skipped} job seeker post(s) "
         f"(«İş arıyorum») skipped, never emitted — the stated count includes them.")
    if nxt:
        note(f"the last page's own pager links the next one: {nxt}")
    if broken:
        note(f"{broken} row(s) did not read (no title, address, date or city).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Northern Cyprus, Kıbrısta İlan: the jobs category, from saved pages.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
