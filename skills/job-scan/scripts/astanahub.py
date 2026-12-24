#!/usr/bin/env python3
"""Kazakhstan, Astana Hub (`astanahub.com`, the State-backed technology park) — its vacancy board, read from the page the
user's own browser saved (#2722).

  astanahub.py list                                          no request: says NOT READ and the BROWSER ROUTE (exit 9)
  astanahub.py list --from page.html [page2.html …]

THE ROUTE: our client is answered by Cloudflare's block page (HTTP 403, «Sorry, you have been blocked», 2026-12-22), never
defeated. A tab of the user's own browser shows the list (the pilot's tab, 2026-12-24, and the page the owner saved from
it). So `list` sends nothing and names `https://astanahub.com/en/vacancy/`. The list loads more cards as the page is
scrolled (`#next-page-url`): **the user reads what they scrolled to**, and saves the page after scrolling.

THE PAGE (the owner's saved copy, 2026-12-24, 299 248 B): «312 Vacancies»; 10 cards `div.vacancy-item` with no `<a>` —
the address sits in the card's `onclick` (`window.location.href='https://astanahub.com/en/vacancy/<id>'`) and the id again
in `vacancyCardStatus(<id>, …)`; the employer, «Published Dec. 24, 2026», the title, the salary when given («from
150 000 ₸ to 400 000 ₸»), and pills: the place (the pill with the location icon), schedule and type.

NEVER EMITTED: the excerpt (the publisher's own HTML), logos, the like and share controls, the card's viewed/applied
state (it belongs to whoever is signed in).

THE TERMS: see the card (Q96).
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
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted_at", "city"), "sweep": ("list",)}

HOST = "astanahub.com"
LIST = f"https://{HOST}/en/vacancy/"
START = re.compile(r"<div onclick=\"dataLayer\.push\(\{event:'click_vacancy_card'")
HREF = re.compile(r"window\.location\.href='([^']+)'")
STATUS = re.compile(r"vacancyCardStatus\((\d{1,9}), '\w+'\)")
ADDRESS = re.compile(r"https://astanahub\.com/en/vacancy/(\d{1,9})")
EMPLOYER = re.compile(r'<span class="block min-w-0 max-w-\[196px\] whitespace-nowrap overflow-hidden text-text-strong '
                      r'font-medium text-sm">(.*?)</span>', re.S)
PUBLISHED = re.compile(r'<div class="text-text-weak ml-2 text-sm shrink-0 mob:ml-0">\s*Published\s+([^<]*?)\s*</div>')
TITLE = re.compile(r'<p class="vacancy-item__title[^"]*">(.*?)</p>', re.S)
MONEY = re.compile(r'<(?:span|p) class="text-text-brand font-medium text-sm my-1"[^>]*>([^<]*)<')
PILL = re.compile(r'<span class="vacancy-item__pill[^"]*">(.*?)</span>', re.S)
STATED = re.compile(r'<div class="text-text-weak text-sm mb-2">(\d{1,7}) <span class="lowercase">Vacancies</span></div>')
NEXT = re.compile(r'<div id="next-page-url" data-url="([^"]*)"')

# Django's «N» month format, as the page prints it («Dec. 24, 2026»).
MONTHS = {"Jan.": 1, "Feb.": 2, "March": 3, "April": 4, "May": 5, "June": 6, "July": 7, "Aug.": 8, "Sept.": 9,
          "Oct.": 10, "Nov.": 11, "Dec.": 12}
DATE = re.compile(r"^(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) (\d{1,2}), (\d{4})$")


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[astanahub] {msg}", file=sys.stderr)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")).strip() or None


def published(s):
    m = DATE.match((s or "").strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2))).isoformat()
    except ValueError:
        return None


def amount(s):
    digits = re.sub(r"\D", "", s or "")
    return int(digits) if digits else None


def salary(tokens):
    """`(min, max, text)` from the tokens «from», «150 000», «to», «400 000 ₸» — or all None."""
    words = [text(t) for t in tokens]
    lo = hi = None
    for i, w in enumerate(words[:-1]):
        if w == "from":
            lo = amount(words[i + 1])
        elif w == "to":
            hi = amount(words[i + 1])
    return lo, hi, " ".join(w for w in words if w) or None


def cards(page):
    page = page or ""
    starts = [m.start() for m in START.finditer(page)]
    out = []
    for k, s in enumerate(starts):
        c = page[s:starts[k + 1] if k + 1 < len(starts) else len(page)]
        href, st = HREF.search(c), STATUS.search(c)
        a = ADDRESS.fullmatch(href.group(1)) if href else None
        ident = a.group(1) if a and st and st.group(1) == a.group(1) else None
        emp, pub, t = EMPLOYER.search(c), PUBLISHED.search(c), TITLE.search(c)
        lo, hi, said = salary(MONEY.findall(c))
        pills = PILL.findall(c)
        city = next((text(p) for p in pills if "location.svg" in p), None)
        rest = []
        for p in pills:
            if "location.svg" not in p and text(p) and text(p) not in rest:
                rest.append(text(p))
        out.append({
            "source": "astanahub", "country": "KZ", "id": ident,
            "ledger_id": f"astanahub:{ident}" if ident else None,
            "url": f"https://{HOST}/en/vacancy/{ident}" if ident else None,
            "title": text(t.group(1)) if t else None, "employer": text(emp.group(1)) if emp else None,
            "posted_at": published(pub.group(1)) if pub else None, "posted_precision": "day" if pub else None,
            "salary": said, "salary_min": lo, "salary_max": hi, "salary_currency": "KZT" if said and "₸" in said else None,
            "city": city, "schedule": rest, "work_mode": "remote" if "Remote work" in rest else None,
        })
    return out


def stated(page):
    m = STATED.search(page or "")
    return int(m.group(1)) if m else None


def cmd_list(a):
    if not a.from_files:
        die(f"[astanahub] NOT READ — this host answers our client with a block page (HTTP 403, Cloudflare), never "
            f"defeated; **not a server that is down, NOT an empty board and NOT a zero**, and running this again will not "
            f"help. BROWSER ROUTE: open {LIST} in the user's own browser; if it shows a check, the user passes it, "
            f"nothing is clicked for them. The list loads more as it is scrolled: scroll as far as wanted, then save the "
            f"page («Web page, HTML only») and run `astanahub.py list --from <file>`. Report how many were read out of "
            f"the count the page states.", EXIT_BLOCKED)
    seen, rows, broken, said, more = set(), [], 0, None, False
    for f in a.from_files:
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                page = fh.read()
        except OSError as e:
            die(f"{f}: {e}")
        found = cards(page)
        if not found:
            die(f"{f}: no vacancy card — not the saved list page, or the page changed shape.", EXIT_PARTIAL)
        said = said if said is not None else stated(page)
        more = more or bool(NEXT.search(page))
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
    note(f"{len(rows)} vacancy(ies) read from {len(a.from_files)} saved page(s), against "
         f"{said if said is not None else 'no count'} stated by the page.")
    if more:
        note("the page had more to load as it is scrolled; what was not scrolled to is NOT READ, neither absent nor zero.")
    if broken:
        note(f"{broken} card(s) did not read (no title, address, employer, date or place).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Kazakhstan, Astana Hub: the vacancy board, from the page the user's browser saved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="no request; with --from, the saved list pages")
    s_.add_argument("--from", dest="from_files", nargs="+", metavar="FILE", help="list pages saved from the user's tab")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
