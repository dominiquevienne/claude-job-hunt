#!/usr/bin/env python3
"""Educarriere (`emploi.educarriere.ci`, Côte d'Ivoire): the adverts its front page writes, then each advert's
own JobPosting. Issue #2609.

  educarriere.py list [--limit N]

THE RULES: `robots.txt` is HTTP 404 — no rules, certainly (measured 2026-12-20). The request goes out under
Claude-User.

THE TERMS: the only «conditions d'utilisation» link is `href="#"` in the sign-up form; no terms are published
(read 2026-12-20).

THE ROUTE: `/` states the count («906 offres en ligne», `id="ec-hero-count"`) and writes the latest adverts
(`/offre-<n>-<slug>.html`, 26 on 2026-12-20). Its «Toutes les Offres» (`/emploi/page/all`) answers 82 bytes
of script that send the browser back to `/index.php/`, and no pager is written, so a run reads the adverts `/`
writes and says «N of the 906 stated». No address is composed. Each advert page carries a JSON-LD
`JobPosting`: `identifier.value`, `title`, `hiringOrganization.name`, `jobLocation`, `employmentType`,
`datePosted`, `validThrough`. The description is never read into the record.

An advert past its `validThrough` is set aside and counted. An advert with no readable JobPosting makes the
run partial. `--limit N` stops reading once N records are emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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

HOST = "emploi.educarriere.ci"
BASE = f"https://{HOST}"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
ADVERT_RE = re.compile(r'href="(?:https://emploi\.educarriere\.ci)?/(offre-(\d+)-[A-Za-z0-9-]+\.html)"')
STATED_RE = re.compile(r'id="ec-hero-count"[^>]*>\s*([\d\s.,  ]+?)\s*<')
LD_RE = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[educarriere] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=1.5)).wait()   # no rules at all; 1.5 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def front_page(markup):
    """`/` → (the adverts it writes, in order, once each, as (path, id)), the stated count or None)."""
    seen, out = set(), []
    for path, rid in ADVERT_RE.findall(markup or ""):
        if rid not in seen:
            seen.add(rid)
            out.append((path, rid))
    m = STATED_RE.search(markup or "")
    digits = re.sub(r"\D", "", m.group(1)) if m else ""
    return out, int(digits) if digits else None


def job_posting(markup):
    """An advert page → its JSON-LD JobPosting dict, or None."""
    for block in LD_RE.findall(markup or ""):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for x in d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []:
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def day(stamp):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", stamp or "")
    return m.group(1) if m else None


def place_of(loc):
    locs = loc if isinstance(loc, list) else [loc] if isinstance(loc, dict) else []
    names, countries = [], []
    for l in locs:
        addr = (l or {}).get("address") or {}
        if isinstance(addr, dict):
            if addr.get("addressLocality"):
                names.append(addr["addressLocality"].strip())
            c = addr.get("addressCountry")
            c = c.get("name") if isinstance(c, dict) else c
            if c:
                countries.append(str(c).strip())
    return ", ".join(dict.fromkeys(names)) or None, (countries[0] if countries else None)


def record(path, jp):
    """A JobPosting → the record, or None when it cannot be named. The advert's own fields; no description."""
    ident = jp.get("identifier")
    rid = ident.get("value") if isinstance(ident, dict) else ident
    title = (jp.get("title") or "").strip()
    if not rid or not title:
        return None
    place, country = place_of(jp.get("jobLocation"))
    et = jp.get("employmentType")
    return {
        "source": "educarriere", "country": (country or "CI").upper(),
        "ledger_id": f"educarriere:{rid}", "id": str(rid), "title": htmlmod.unescape(title),
        "employer": htmlmod.unescape(((jp.get("hiringOrganization") or {}).get("name") or "").strip()) or None,
        "place": place, "sector": jp.get("industry") or None,
        "contract": ", ".join(dict.fromkeys(et)) if isinstance(et, list) else et,
        "posted": day(jp.get("datePosted")), "closes": day(jp.get("validThrough")),
        "url": f"{BASE}/{path}",
    }


def cmd_list(a):
    today = datetime.date.today().isoformat()
    code, root = request(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}", EXIT_PARTIAL)
    adverts, stated = front_page(root)
    if not adverts:
        die(f"{BASE}/: 200 but no advert is written — the page changed; not an empty board", EXIT_PARTIAL)
    emitted = closed = bad = read = 0
    for path, _rid in adverts:
        if a.limit and emitted >= a.limit:
            break
        url = f"{BASE}/{path}"
        code, body = request(url)
        read += 1
        jp = job_posting(body) if code == 200 else None
        r = record(path, jp) if jp else None
        if r is None:
            bad += 1
            note(f"{url}: HTTP {code}, no readable JobPosting")
            continue
        if r["closes"] and r["closes"] < today:
            closed += 1
            continue
        print(json.dumps(r, ensure_ascii=False), flush=True)
        emitted += 1
    note(f"{emitted} emitted from {read} of the {len(adverts)} adverts `/` writes, of the {stated} stated; "
         f"{closed} past their closing date, {bad} that do not read")
    note("the adverts the front page writes only: no list or pager address answers, and none is composed.")
    note("no description is read into a record.")
    if bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Educarriere (Côte d'Ivoire) — the adverts `/` writes, each one's JobPosting. Issue #2609.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="`/`, then each advert it writes (1 request each)")
    s.add_argument("--limit", type=int, help="stop once N records are emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
