#!/usr/bin/env python3
"""CSZ — Croatia's civil-service recruitment portal (`selekcija.gov.hr`), read through the GET its own list page sends, page after page, against the total the same call returns.

  cszhr.py list [--limit N] [--max-pages N]

THE PAGE (#2251): `/natjecaji/objavljeni-natjecaji` is an Angular shell (1 536 B to a plain
request). In a tab it sends one GET to
`/MPUCSZ_Backend_Prod/Rest/Natjecaji/ObjavljeniNatjecajiList/RecordsAndTotalCount` with three
parameters: `filters`, `sort` and `top=30`. A later page adds `skip`. The filter is the page's own,
read in its lazy chunk (`635.<hash>.js`, 2026-12-19): `StatusID` equal to «Prijave u tijeku»
(applications open) and `VrstaNatjecajaID` equal to «Javni natječaj» (public competition). The sort
is `VrijemeObjaveNatjecaja desc`. The call answers `{Records, TotalCount}`.

WHY HTTP: the owner's Q60 (2026-12-14) allows replaying a public request that the page sends
itself, with no key and no sign-in. The bundle's interceptors were read on 2026-12-19:
- `withCredentials` sends cookies, and an anonymous visitor has none;
- Angular's XSRF interceptor skips GET;
- no `Authorization` header and no header built from the bundle are sent.
One replay answered 200 with `TotalCount: 403` (16:44:26Z).

THE RULES: the address of `robots.txt` serves the app's shell, so no rule could be read
(`certain: False`, an open door under #283). No `Crawl-delay` was written, so the 2 s are ours.
THE TERMS: `/opci-uvjeti-koristenja`, read on 2026-12-11: no clause on automated reading
(`no-clause`).

THE WITNESS: the call's own `TotalCount`. The run compares the distinct rows read with that
total, and says which is larger.

THE RECORD: one competition per row. Fields:
- `id`: the competition number, `SifraNatjecaja`;
- `url`: the page's own address for it, `/natjecaji/objavljeni-natjecaji/<number with / → ->`,
  built as the page's helper builds it;
- title (the post), employer (the State body), unit, place, county, education level, contract,
  trainee or not, number of posts, posting day, last day to apply.
**The rows carry no contact, and no advert page is opened.**

A row whose last day (`RokZaPrijavuISO8601`) is before today is counted apart and not emitted.
Today is the date at UTC+1, Croatia's winter time; in summer (UTC+2) a row could be dropped
one hour early, just after midnight. A row with no last day is emitted with `closes: null`, and
counted.

PARTIAL (exit 6): the page cap reached before the total, or a later page that did not answer
with `Records`. A first page with no `Records` is a broken route (exit 2).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "selekcija.gov.hr"
BASE = f"https://{HOST}"
API = BASE + "/MPUCSZ_Backend_Prod/Rest/Natjecaji/ObjavljeniNatjecajiList/RecordsAndTotalCount"
ADVERT = BASE + "/natjecaji/objavljeni-natjecaji/"
# The page's own filter (lazy chunk 635, 2026-12-19): applications open, public competitions.
STATUS_OPEN = "8e1d813d-b815-4207-9d2c-5c4fceb146a2"         # «Prijave u tijeku»
KIND_PUBLIC = "f47ac10b-58cc-4372-a567-0e02b2c3d479"         # «Javni natječaj»
SORT = "VrijemeObjaveNatjecaja desc"
PAGE_SIZE = 30            # the page's own `itemsPerPage`
MAX_PAGES = 40
LOCAL = datetime.timezone(datetime.timedelta(hours=1))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of
# the run of 2026-12-19. **SCOPE: every open public competition the page lists, less those
# whose last day has passed.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}

MS_DATE = re.compile(r"/Date\((-?\d+)([+-]\d{4})?\)/")


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cszhr] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(skip):
    filters = [{"property": "StatusID", "operation": "Equals", "value": STATUS_OPEN},
               {"property": "VrstaNatjecajaID", "operation": "Equals", "value": KIND_PUBLIC}]
    q = {"filters": json.dumps(filters, separators=(",", ":")), "sort": SORT, "top": str(PAGE_SIZE)}
    if skip:
        q["skip"] = str(skip)
    return API + "?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)


def fetch(url):
    if not url.startswith(API + "?"):
        die(f"{url}: not the one list call this tool asks for — never sent", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), json.loads(decode_body(r.read(), r.headers)[0])
    except urllib.error.HTTPError as e:
        return e.code, None
    except ValueError:
        return 200, None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def ms_date(s):
    """`/Date(1797548400000+0100)/` → `2026-12-19`: the instant, read at the offset it carries."""
    m = MS_DATE.fullmatch(str(s or ""))
    if not m:
        return None
    off = m.group(2) or "+0000"
    sign = -1 if off[0] == "-" else 1
    tz = datetime.timezone(sign * datetime.timedelta(hours=int(off[1:3]), minutes=int(off[3:5])))
    return datetime.datetime.fromtimestamp(int(m.group(1)) / 1000, tz).date().isoformat()


def text(v):
    v = str(v).strip() if v is not None else ""
    return v or None


def record(row):
    sifra = row["SifraNatjecaja"]
    trainee = row.get("JeVjezbenik")
    return {
        "source": "cszhr", "country": "HR", "ledger_id": f"cszhr:{sifra}", "id": sifra,
        "url": ADVERT + sifra.replace("/", "-"),
        "title": text(row.get("RadnoMjestoNaziv")),
        "employer": text(row.get("DrzavnoTijeloNaziv")),
        "unit": text(row.get("UstrojstvenaJedinicaNaziv")),
        "place": text(row.get("MjestoRada")),
        "region": text(row.get("ZupanijaNaziv")),
        "education": text(row.get("StrucnaSprema")),
        "contract": text(row.get("VrstaRadnogOdnosa")),
        "trainee": trainee if isinstance(trainee, bool) else None,
        "positions": row.get("TrazeniBrojIzvrsitelja"),
        "posted": ms_date(row.get("DatumObjaveNatjecaja")),
        "closes": text(row.get("RokZaPrijavuISO8601")),
    }


def cmd_list(a, get=fetch, now=None):
    today = (now or datetime.datetime.now(LOCAL)).astimezone(LOCAL).date().isoformat()
    kept, seen, past, undated, repeats = [], set(), 0, 0, 0
    page, total, partial = 0, None, None
    while page < a.max_pages:
        code, data = get(page_url(page * PAGE_SIZE))
        page += 1
        if code != 200 or not isinstance(data, dict) or not isinstance(data.get("Records"), list):
            if page == 1:
                die(f"{API}: HTTP {code}, no `Records` — the call changed shape or refused.")
            partial = f"page {page} answered HTTP {code} with no `Records`"
            break
        if total is None and isinstance(data.get("TotalCount"), int):
            total = data["TotalCount"]
        new = 0
        for row in data["Records"]:
            if not isinstance(row, dict) or not row.get("SifraNatjecaja"):
                continue
            if row["SifraNatjecaja"] in seen:
                repeats += 1
                continue
            seen.add(row["SifraNatjecaja"])
            new += 1
            r = record(row)
            if r["closes"] and r["closes"] < today:
                past += 1
                continue
            if not r["closes"]:
                undated += 1
            kept.append(r)
        if not new or (isinstance(total, int) and len(seen) >= total):
            break
    else:
        if not (isinstance(total, int) and len(seen) >= total):
            partial = f"the walk stopped at --max-pages {a.max_pages}"
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the list call, {page} page(s) of {PAGE_SIZE}: {len(seen)} distinct competition(s) read, "
         f"**{len(kept)} emitted**" + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {past} past their last day ({today}, UTC+1), not emitted" if past else "")
         + (f"; {undated} with no last day, emitted with `closes: null`" if undated else "")
         + (f"; {repeats} repeat(s) met — the list moved under the walk" if repeats else "") + ".")
    if isinstance(total, int):
        if len(seen) == total:
            note(f"the call's own `TotalCount` is {total} — read in full.")
        elif len(seen) < total:
            note(f"the call's own `TotalCount` is {total} — **{total - len(seen)} fewer read**.")
        else:
            note(f"the call's own `TotalCount` is {total} — {len(seen) - total} MORE read than it states (the list grew under the walk).")
    else:
        note("the call returned no `TotalCount` — nothing to compare" + ("; a zero here has no witness." if not seen else "."))
    if total == 0 and not seen:
        note(stated_zero("the call's `TotalCount` is 0"))
    if partial:
        note(f"PARTIAL: {partial}.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="CSZ (Croatia) — the civil service's open public competitions, read through the list call its own page sends, against its own total; no advert page, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every open public competition, 30 a page, newest first")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
