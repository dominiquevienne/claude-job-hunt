#!/usr/bin/env python3
"""Le Forem (`www.leforem.be`, Belgium): Wallonia's public employment service, through the open data it
publishes — on an address `odwb.be` REFUSES IN WRITING, so read only under the user's own
`boards.leforem.override_robots: true`.

  leforem.py list [--limit N] [--max-age 60]

WHAT IT PUBLISHES: `www.leforem.be/open-data.html` says Le Forem puts all the job offers it distributes in
Open Data on odwb.be, free to reuse. The dataset's page gives the licence, **CC BY-SA 4.0**, and names the
JSON export this adapter reads. **The licence asks that the source be credited: every record carries
`attribution`, and the run line repeats it.**

THE RULES (#1877, read 2026-12-10): `www.odwb.be/robots.txt` writes `Disallow: /api/` for `*`, and the
export is under `/api/`. (Le Forem's own search, `/recherche-offres/`, is refused too and is never
asked.) Without the key this adapter requests nothing and exits 7, naming the rule and the key to write.
With it, `_robots.allowed()` prints what is crossed, and `checked_run.py disclaimers` carries it into the
scan report.

**RUN ONCE BY THIS PROJECT, FOR ITS SHAPE ONLY.** The owner allowed one single read (2026-12-10, Q45):
08:08:52Z, 2 000 rows, the names, types and fill of the fields noted, the body deleted. The adapter
itself has never run against the live address.

THE ROUTE — one request, one JSON array, newest first on the rows read. `--limit N` is the export's own
documented `limit`: the first N rows, not N emitted adverts. The export states no total.

THE RECORD — `url` is the advert on leforem.be, as the data gives it, for the user to open. Le Forem also
distributes partners' offers (Jobat, StepStone, agencies, VDAB): `aggregated_from` names the partner,
None for an offer filed on Le Forem itself. Nothing is de-duplicated. `country` comes from the work
place's NUTS codes when they name one country. An advert past `datefindiffusion` is counted, never
emitted. The data holds no contact; a phone or an e-mail written in a title or an employer's name is
withheld and declared, and the partner's own reference is not emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _withheld import withheld_a_contact

BOARD = "leforem"
HOST = "www.odwb.be"
EXPORT = f"https://{HOST}/api/explore/v2.1/catalog/datasets/offres-d-emploi-forem/exports/json"
ATTRIBUTION = "Le Forem, via ODWB (odwb.be), CC BY-SA 4.0"
OWN = "Via site Forem"
ADVERT = re.compile(r"https://www\.leforem\.be/recherche-offres/offre-detail/\d+")
NUTS = {"EL": "GR", "UK": "GB"}   # the two country codes where NUTS is not ISO-2

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Belgium: 8 or 9 national digits after a 0, +32 or 0032
PHONE_RE = _withheld.phone(r"(?:(?:\+|00)32[\s().\-/]*(?:\(0\))?|0)[1-9](?:[\s().\-/]{0,2}\d){7,8}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "postal_codes", "region", "occupation", "sectors",
        "contract", "work_time", "positions", "education", "languages", "driving_licence", "experience", "posted", "closes",
        "aggregated_from", "attribution", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


def gate(url):
    """The rules first, under this board's name: the user's key, and only it, turns the written «no»."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",), board=BOARD)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: refused in writing — {parts.netloc} writes `Disallow: {a.get('rule')}` for every client, and the export Le Forem "
            f"publishes there is under it. **This adapter requested nothing.** The one exit is yours to take, in your own name: "
            f"`boards.{BOARD}.override_robots: true` in config.yml. See shared/setup.md 5h and shared/robots-policy.md; the address "
            f"that would get blocked is yours.", EXIT_REFUSED)
    if not re.fullmatch(re.escape(EXPORT) + r"(?:\?limit=\d+)?", url):
        die(f"{url}: not the export the dataset's page names — never sent", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=300) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}", EXIT_PARTIAL)


def text(v):
    return re.sub(r"\s+", " ", v).strip() or None if isinstance(v, str) else None


def several(v):
    """A list field as its distinct values in order, or None."""
    return list(dict.fromkeys(t for t in map(text, v if isinstance(v, list) else [v]) if t)) or None


def scrub(s):
    """`(text, what left it)`: telephones and e-mails."""
    took = []
    if not s:
        return None, took
    out = MAIL_RE.sub("[e-mail withheld]", s)
    if out != s:
        took.append("e-mail")
    res = PHONE_RE.sub("[telephone withheld]", out)
    if res != out:
        took.append("telephone")
    return res, took


def day(v):
    try:
        return datetime.date.fromisoformat(v[:10]) if isinstance(v, str) else None
    except ValueError:
        return None


def country(codes):
    named = {c for c in codes or [] if re.fullmatch(r"[A-Z]{2}", c)}
    return NUTS.get(min(named), min(named)) if len(named) == 1 else None


def record(x):
    """The advert, or None without an id, a title or an address on leforem.be."""
    ident, (title, t1), (employer, t2) = text(x.get("numerooffreforem")), scrub(text(x.get("titreoffre"))), scrub(text(x.get("nomemployeur")))
    if not ident or not title or not ADVERT.fullmatch(x.get("url") or ""):
        return None
    posted, closes, source = day(x.get("datedebutdiffusion")), day(x.get("datefindiffusion")), text(x.get("source"))
    rec = {"source": BOARD, "country": country(x.get("lieuxtravailregionnuts")), "ledger_id": f"{BOARD}:{ident}", "id": ident, "url": x["url"],
           "title": title, "employer": employer, "place": "; ".join(several(x.get("lieuxtravaillocalite")) or []) or None,
           "postal_codes": several(x.get("lieuxtravailcodepostal")), "region": several(x.get("lieuxtravailregion")), "occupation": text(x.get("metier")),
           "sectors": several(x.get("secteurs")), "contract": text(x.get("typecontrat")), "work_time": text(x.get("regimetravail")),
           "positions": x.get("nombrepostes") if isinstance(x.get("nombrepostes"), int) else None, "education": several(x.get("niveauxetudes")),
           "languages": several(x.get("langues")), "driving_licence": several(x.get("permisdeconduire")), "experience": text(x.get("experiencerequise")),
           "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
           "aggregated_from": source if source != OWN else None, "attribution": ATTRIBUTION}
    took = ["title:" + t for t in t1] + ["employer:" + t for t in t2]
    if took:
        rec["withheld_fields"] = took
        if withheld_a_contact(took):
            rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    code, body = get(EXPORT + (f"?limit={a.limit}" if a.limit else ""))
    if code in (401, 403, 429):
        die(f"{EXPORT}: HTTP {code} — the host answers the run directly. Stopped: no retry, no other route.", EXIT_REFUSED)
    try:
        rows = json.loads(body) if code == 200 else None
    except ValueError:
        rows = None
    recs = [record(x) if isinstance(x, dict) else None for x in rows] if isinstance(rows, list) else []
    if not any(recs):
        die(f"{EXPORT}: HTTP {code}, {len(body)} characters, {len(recs)} row(s), none with an id, a title and an address — **not the shape "
            f"read on 2026-12-10**; a misreading, not an empty board. Report it with `board-request`.", EXIT_PARTIAL)
    n = dict.fromkeys(("emitted", "closed", "old", "repeats", "noplace", "nocountry", "own"), 0)
    seen, froms = set(), collections.Counter()
    for r in filter(None, recs):
        if r["id"] in seen:
            n["repeats"] += 1
            continue
        seen.add(r["id"])
        if r["closes"] and r["closes"] < today.isoformat():
            n["closed"] += 1
            continue
        if not r["closes"] and r["posted"] and r["posted"] < cut:
            n["old"] += 1
            continue
        n["noplace"] += r["place"] is None
        n["nocountry"] += r["country"] is None
        if r["aggregated_from"]:
            froms[r["aggregated_from"]] += 1
        else:
            n["own"] += 1
        print(json.dumps({k: r[k] for k in KEEP if k in r}, ensure_ascii=False))
        n["emitted"] += 1
    broken = recs.count(None)
    note(f"**{n['emitted']} emitted** of {len(recs)} row(s) received"
         + (f", the export's first {a.limit} asked by --limit" if a.limit else ", the whole export") + "; it states no total. "
         f"Set aside: {n['closed']} closed by their own end date, {n['old']} without one and published before {cut} ({a.max_age} days), "
         f"{broken} without an id, a title or an address, {n['repeats']} repeat(s). Among the emitted: {n['noplace']} without a town, "
         f"{n['nocountry']} without one established country; {n['own']} filed on Le Forem itself, the others from partners: "
         + (", ".join(f"{k} {v}" for k, v in froms.most_common(8)) or "none") + (f", {len(froms) - 8} other(s)" if len(froms) > 8 else "")
         + f". Source: {ATTRIBUTION}.")
    if broken:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Le Forem (Belgium): its open-data export, an address refused in writing, read only under the user's own boards.leforem.override_robots.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the export Le Forem publishes on odwb.be, in one request")
    s_.add_argument("--limit", type=int, help="ask the export for its first N rows (its own documented parameter)")
    s_.add_argument("--max-age", type=int, default=60, help="days since publication, for an advert without an end date (default 60)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
