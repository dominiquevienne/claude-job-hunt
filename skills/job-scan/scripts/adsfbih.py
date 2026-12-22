#!/usr/bin/env python3
"""eKonkurs (`ekonkurs.adsfbih.gov.ba`, Bosnia and Herzegovina) — the open civil-service competitions of the Federation of BiH, from the portal's own table.

  adsfbih.py list [--limit N]

THE PORTAL (#2708): the Civil Service Agency of the Federation of BiH runs the competitions of
the Federation's ministries, cantons and municipalities. The State agency (`ads.gov.ba`) does not
cover them. An official notice (Ilidža, 2026) names `https://ekonkurs.adsfbih.gov.ba` as the
channel for applications.

THE LIST: the home page's table is a DataTables source, `POST /BS/Home/LoadDataKonkursi`, server
side, 10 rows a page. The page sends it with its five column descriptors and its filter fields;
`otvoren=true` asks for the open competitions only. It answers `recordsTotal` and `data`: `Id`,
`Naziv` (title), `Organ` (hiring body), `DatumObjave` (published), `Datum` (deadline), `Status`.
A POST without the column descriptors answers `{"success": false, "greska": "Greška!"}`
(2026-12-22). **The POST carries no token**: the page sets none, so Q60 (owner, 2026-12-14: a
public POST may be replayed) applies. The walk goes page by page until `recordsTotal`.

THE RULES: `robots.txt` answers 404 on both hosts (2026-12-22): a certain absence of rules.
THE TERMS: the portal's only page of the kind, «Privatnost i kolačići» (`/BS/Home/Stranica/6`),
is a privacy policy about personal data and says nothing of automated access (`none-found`).

THE DATES: `/Date(ms)/` is a local midnight in Sarajevo, 22:00 or 23:00 UTC the day before.
Two hours added to the UTC instant give the local day in both summer and winter time.

THE RECORD: id, address `/BS/Home/Konkurs/<Id>` (never opened), title, employer, posted,
closes. No advert page is opened.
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
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "ekonkurs.adsfbih.gov.ba"
BASE = f"https://{HOST}"
LIST = f"{BASE}/BS/Home/LoadDataKonkursi"
PER_PAGE = 10
MAX_PAGES = 60
DATE = re.compile(r"/Date\((-?\d+)\)/")
OPEN = "Otvoren"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-22.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[adsfbih] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fields(start):
    """The form the page's own table sends, for the open competitions, from row `start`."""
    f = [("draw", str(start // PER_PAGE + 1))]
    for i, data in enumerate(("", "", "", "DatumObjave", "Datum")):
        f += [(f"columns[{i}][data]", data), (f"columns[{i}][name]", data),
              (f"columns[{i}][searchable]", "true"), (f"columns[{i}][orderable]", "true"),
              (f"columns[{i}][search][value]", ""), (f"columns[{i}][search][regex]", "false")]
    f += [("order[0][column]", "4"), ("order[0][dir]", "desc"), ("start", str(start)),
          ("length", str(PER_PAGE)), ("search[value]", ""), ("search[regex]", "false"),
          ("otvoren", "true")]
    f += [(k, "") for k in ("zavrsen", "interni", "javni", "DatumOd", "DatumDo", "procedura",
                            "online", "posta", "keyword")]
    return f


def post(url, form):
    if url != LIST:
        die(f"{url}: not the competitions table — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), data=urllib.parse.urlencode(form).encode(), method="POST",
                                 headers={"User-Agent": UA, "Accept": "application/json",
                                          "Accept-Language": "bs,hr;q=0.8",
                                          "X-Requested-With": "XMLHttpRequest",
                                          "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def day(raw):
    m = DATE.fullmatch((raw or "").strip()) if isinstance(raw, str) else None
    if not m:
        return None
    t = datetime.datetime.fromtimestamp(int(m.group(1)) / 1000, datetime.timezone.utc)
    return (t + datetime.timedelta(hours=2)).date().isoformat()


def text(s):
    return re.sub(r"\s+", " ", s).strip() or None if isinstance(s, str) else None


def record(row):
    rid = row.get("Id")
    title = text(row.get("Naziv"))
    if not isinstance(rid, int) or isinstance(rid, bool) or not title:
        return None
    return {
        "source": "adsfbih", "country": "BA", "ledger_id": f"adsfbih:{rid}", "id": str(rid),
        "url": f"{BASE}/BS/Home/Konkurs/{rid}",
        "title": title, "employer": text(row.get("Organ")),
        "posted": day(row.get("DatumObjave")), "closes": day(row.get("Datum")),
    }


def page(body):
    """`(rows, total)` of one answer, or `None` when it is not the table's answer."""
    try:
        got = json.loads(body or "")
        rows, total = got["data"], got["recordsTotal"]
    except (ValueError, KeyError, TypeError):
        return None
    if not isinstance(rows, list) or not isinstance(total, int):
        return None
    return rows, total


def cmd_list(a, send=post):
    out, seen, total, start, other = [], set(), None, 0, 0
    for _ in range(MAX_PAGES):
        code, body = send(LIST, fields(start))
        if code != 200:
            die(f"{LIST}: HTTP {code}")
        got = page(body)
        if got is None:
            die(f"{LIST}: HTTP 200 and not the table's answer — the form or the page changed "
                f"(answer begins {(body or '')[:80]!r}).")
        rows, total = got
        for row in rows:
            if not isinstance(row, dict):
                continue
            if row.get("Status") != OPEN:
                other += 1
                continue
            r = record(row)
            if r and r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        start += len(rows)
        if not rows or start >= total:
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} open competition(s) read of the {total} the table states"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if other:
        note(f"{other} row(s) not «{OPEN}» were set aside, though only open ones were asked for.")
    if total and not out:
        die(f"{LIST}: the table states {total} and no competition was read — the rows changed shape.")
    if start < total:
        note(f"the walk stopped at row {start} of {total}.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="eKonkurs ADS FBiH (Bosnia and Herzegovina): the open civil-service competitions of the Federation.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the open competitions")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
