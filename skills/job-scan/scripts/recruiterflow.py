#!/usr/bin/env python3
"""Recruiterflow: the openings of one employer or recruitment agency that uses it. Issue #2195.

  recruiterflow.py list --tenant ekkiden [--place Bern] [--max-age 60] [--limit N]
  recruiterflow.py ad https://recruiterflow.com/ekkiden/jobs/6896
  recruiterflow.py check https://recruiterflow.com/ekkiden/jobs/6896

THE RULES, read 2026-12-10: `Allow: /` for everyone, and for `Claude` and `Anthropic` by name. No terms of use were found, only
a privacy policy. 2 s between requests is ours.

THE ROUTE: `/<tenant>/jobs` carries every opening of the account in one page, in `window.jobsList`: 940 for the largest read, no
second page. An unknown tenant answers 404, so it never looks like an employer without openings. There is no directory.

`jobsList` holds the same openings three times, by department, by group and by place, and by place it repeats an opening once
per town: the job id is the key. `details` is the town in the first two, and the department in the third.

`posted` is the day the opening was last opened, so a reopened one looks new. No closing date is written: being in the list is
what says it is open. Some accounts leave openings there for years; the run counts them, `--max-age` sets them aside.

An agency recruits for its clients without naming them: `employer` is the name of the account, as its page states it.

**A withdrawn advert answers 200 with «This job does not exist»**: `check` reads the page, never the code alone.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import urllib.parse

import _adverts

HOST = "recruiterflow.com"
BASE = f"https://{HOST}"
TENANT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
AD = re.compile(r"/([A-Za-z0-9][A-Za-z0-9_-]*)/jobs/(\d+)/?")
GONE = "This job does not exist"

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("recruiterflow", HOST, own=2.0, lang="en")


def openings(page):
    """{id: opening} from the page's `jobsList`, how many entries had no id or title, or None when the block is not there."""
    m = re.search(r"window\.jobsList\s*=\s*", page)
    try:
        d = json.JSONDecoder().raw_decode(page[m.end():])[0] if m else None
    except ValueError:
        return None
    if not isinstance(d, dict) or not all(isinstance(d.get(k), list) for k in ("department", "group", "location")):
        return None
    found, broken = {}, 0
    for view in ("department", "group", "location"):
        for name, jobs in d[view]:
            for j in jobs:
                if not isinstance(j.get("job_id"), int) or not _adverts.text(j.get("job_name")):
                    broken += 1
                    continue
                o = found.setdefault(j["job_id"], {"job": j, "towns": [], "field": None, "where": None})
                if view == "location":
                    o["towns"].append(_adverts.text(name))
                else:
                    o["where"] = o["where"] or _adverts.text(j.get("details"))
                    o["field"] = o["field"] or (_adverts.text(name) if view == "department" else None)
    return found, broken


def account(page):
    """The name after «Careers at», or None: an account can write its own page title."""
    m = re.search(r"<title>\s*Careers at\s+([^<]+?)\s*</title>", page)
    return _adverts.text(m.group(1)) if m else None


def row(tenant, i, o, employer):
    j, posted = o["job"], _adverts.day(o["job"].get("last_opened"))
    kind = j.get("employment_type")
    return {"source": READER.source, "ledger_id": f"{READER.source}:{tenant.lower()}:{i}", "id": str(i), "url": f"{BASE}/{tenant}/jobs/{i}",
            "title": _adverts.text(j["job_name"]), "employer": employer, "place": o["where"] or ", ".join(dict.fromkeys(o["towns"])),
            "field": o["field"], "employment_type": [kind] if kind else None, "kind": _adverts.text(j.get("remote_type")),
            "training": "intern" in str(kind).lower(), "posted": posted.isoformat() if posted else None}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if not TENANT.fullmatch(a.tenant):
        READER.die(f"--tenant {a.tenant}: give the word before /jobs in the address, `ekkiden` in {BASE}/ekkiden/jobs.")
    url = f"{BASE}/{a.tenant}/jobs"
    code, page = get(url)
    if code == 404:
        READER.die(f"{url}: HTTP 404, no such account. This is not an employer without openings.")
    read = openings(page) if code == 200 else None
    if read is None:
        READER.die(f"{url}: HTTP {code}, no list of openings in the page -- a misreading, not an empty board.", _adverts.EXIT_PARTIAL)
    found, broken = read
    employer = account(page)
    n = dict.fromkeys(("emitted", "training", "elsewhere", "aged", "set_aside", "undated"), 0)
    for i, o in found.items():
        r = row(a.tenant, i, o, employer)
        if a.place and _adverts.fold(a.place) not in _adverts.fold(" ".join([r["place"]] + o["towns"])):
            n["elsewhere"] += 1
            continue
        age = (today - _adverts.day(r["posted"])).days if r["posted"] else None
        if a.max_age is not None and age is not None and age > a.max_age:
            n["set_aside"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            break
        _adverts.emit(r)
        n["emitted"] += 1
        n["undated"] += age is None
        n["aged"] += age is not None and age > _adverts.MAX_AGE
        n["training"] += _adverts.finish(dict(r))["training"]
    READER.note(f"**{n['emitted']} emitted** from {len(found)} distinct opening(s) of {employer or a.tenant}"
                + ("" if employer else " (the page does not name the account: `employer` is empty)") + ". "
                + (f"{n['elsewhere']} not in {a.place}. " if a.place else "")
                + (f"{n['set_aside']} last opened more than {a.max_age} days ago, set aside. " if a.max_age is not None else
                   f"{n['aged']} last opened more than {_adverts.MAX_AGE} days ago, still in the list (`--max-age` sets them aside). ")
                + f"{n['training']} internship(s) or training place(s) (`training`); {n['undated']} without a date; "
                f"{broken} entr(ies) not read. No closing date is written."
                + (f" Stopped by --limit {a.limit}." if a.limit and n["emitted"] >= a.limit else ""))
    if broken:
        sys.exit(_adverts.EXIT_PARTIAL)


def advert(url):
    """(tenant, id, the address asked) of an advert, or a stop."""
    parts = urllib.parse.urlsplit(url)
    m = AD.fullmatch(parts.path)
    if parts.scheme != "https" or parts.netloc != HOST or not m:
        READER.die(f"{url}: not an advert, expected {BASE}/<tenant>/jobs/<number>.")
    return m.group(1), m.group(2), f"{BASE}/{m.group(1)}/jobs/{m.group(2)}"


def state(code, page):
    """(`open`, `closed` or `unverified`, why, the JobPosting)."""
    if code == 404:
        return "closed", "HTTP 404: no advert has this number", None
    p = _adverts.posting(page) if code == 200 else None
    if p and _adverts.title_of(p):
        return "open", "the page carries its JobPosting", p
    if code == 200 and GONE in _adverts.text(page):
        return "closed", f"HTTP 200, and the page says «{GONE}»", None
    return "unverified", f"HTTP {code}, neither an advert nor the page of a withdrawn one", None


def cmd_ad(a, get=None):
    tenant, i, url = advert(a.url)
    what, why, p = state(*(get or READER.get)(url))
    if not p:
        READER.die(f"{url}: {what} -- {why}.", _adverts.EXIT_BROKEN if what == "closed" else _adverts.EXIT_PARTIAL)
    _adverts.emit({**_adverts.facts(p, None), "source": READER.source, "ledger_id": f"{READER.source}:{tenant.lower()}:{i}", "id": i,
                   "url": url, "title": _adverts.title_of(p)})


def cmd_check(a, get=None):
    _t, _i, url = advert(a.url)
    what, why, _p = state(*(get or READER.get)(url))
    print(json.dumps({"url": url, "state": what, "evidence": why}, ensure_ascii=False))
    if what == "unverified":
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Recruiterflow: the openings of one employer or recruitment agency.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every opening of one account")
    s.add_argument("--tenant", required=True, help="the word before /jobs in the careers address")
    s.add_argument("--place", help="keep the openings whose place contains this")
    s.add_argument("--max-age", type=int, help="set aside the openings last opened more than N days ago")
    s.add_argument("--limit", type=int, help="emit at most N openings (printed as a stop)")
    s.set_defaults(fn=cmd_list)
    for name, fn, what in (("ad", cmd_ad, "one advert"), ("check", cmd_check, "is an advert still open")):
        s = sub.add_parser(name, help=what)
        s.add_argument("url")
        s.set_defaults(fn=fn)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
