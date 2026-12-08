#!/usr/bin/env python3
"""OLX Робота (`www.olx.ua`) — the jobs category of Ukraine's largest classifieds site, read on the offers API its own pages call, partitioned under its 1 000 cap.

  olx_ua.py list [--region SLUG] [--limit N]

THE API STATES THE TOTAL AND CAPS THE WALK AT 1 000

`/api/v1/offers/?category_id=6` (Робота) answers JSON, 50 offers a call by
`offset`, and states `visible_total_count` — 46 531 on 2026-12-07 23:10 UTC —
beside `total_elements: 1000`, the most any one query will page through. The
page `/uk/rabota/` says only «понад 1 000», a floor. So the walk partitions:
the same API returns facets on request, and the 24 **region** facets summed to
the stated total exactly (46 528 = 46 528 at 23:20). A region within the cap is
paged whole; a region above it (Київська область: 13 481) is split by its
**direct child categories** (read from the `category_without_exclusions`
facets by their URL depth), recursively. A leaf still above the cap is read to
the cap, and its shortfall is said. Offers filed directly in a split category
and in none of its children are not reached; the run says how many.

THE RULES (931 bytes) refuse six named `/api/v1/` sub-paths (`users/me`,
`offers/*/page-views`, `offers/*/suggested`, `targeting`, `offers/metadata`,
the OAuth token); `/api/v1/offers/` itself is open to `*`. One request a second.

THE WITNESS: the stated total against the distinct offers read, with the
shortfall named by its cause (capped leaves, offers above the children).

THE RECORD: the offer id, title, address, the category id, region and city,
the creation, refresh and expiry times, the salary (from/to/currency/period),
the job type and timing as labelled, and **the employer only where the poster
gave a company name** (`user.company_name`; empty on 53 of 65 Kyiv offers).
**Never emitted**: the poster's own name (`user.name`, a first name), the
`contact` block, the `description`, the `map` coordinates, the photos.
Requests go through `_gated` (#1607).

Measured for #1493 (opened under #1386), 2026-12-07 23:05–23:25 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.olx.ua"
API = "https://www.olx.ua/api/v1/offers/"
JOBS = 6
PER_CALL = 50
CAP = 1000
RETRY_WAITS = (5, 15)  # a 5xx is retried twice; one 500 at offset 900 cost a 23-minute run (2026-12-07 23:29 UTC), the same call answered 200 twice after


# A phone typed into the company-name field (2 of 9 816 employers on 2026-12-07 were digits only, one a
# 10-digit number): a run of digits and separators holding at least 9 digits is cut; no letter left → no employer.
PHONE_RUN = re.compile(r"(?<!\w)\+?\d[\d\s\-()]{7,}\d")  # never from inside a word: «T6 2003-2015» is a model and years


def employer_of(user):
    name = (user.get("company_name") or "").strip()
    name = PHONE_RUN.sub(lambda m: " " if len(re.sub(r"\D", "", m.group(0))) >= 9 else m.group(0), name)
    name = re.sub(r"\s+", " ", name).strip(" ,;:-")
    return name if re.search(r"[^\W\d_]", name) else None


class ServerError(Exception):
    pass

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the offers of the
# run of 2026-12-07. No `employer`: most posters give none.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "region", "created"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[olx_ua] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def api(params):
    """One call of the offers API; `params` is a dict, `facets` a list of field names."""
    q = dict(params)
    if q.get("facets"):
        # a facet limit above 100 is refused with HTTP 400 (measured 2026-12-07 23:30 UTC)
        q["facets"] = json.dumps([{"field": f, "fetchLabel": True, "fetchUrl": True, "limit": 100} for f in q["facets"]],
                                 separators=(",", ":"))
    url = API + "?" + urllib.parse.urlencode(q)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/json", "Accept-Language": "uk,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code >= 500:
            raise ServerError(f"HTTP {e.code}")
        die(f"{url}: HTTP {e.code}", EXIT_PARTIAL)
    except (urllib.error.URLError, OSError, ValueError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def _path(url, region_slug):
    p = (url or "").rstrip("/")
    if region_slug and p.endswith("/" + region_slug):
        p = p[: -len(region_slug) - 1]
    return p


def children(facets, parent_id, region_slug):
    """The direct child categories of `parent_id` among the category facets — one URL segment deeper."""
    by_id = {f["id"]: f for f in facets}
    if parent_id not in by_id:
        return []
    base = _path(by_id[parent_id]["url"], region_slug)
    out = []
    for f in facets:
        p = _path(f["url"], region_slug)
        if p.startswith(base + "/") and "/" not in p[len(base) + 1:]:
            out.append(f)
    return out


def record(o):
    params = {p.get("key"): p.get("value") for p in o.get("params") or [] if isinstance(p, dict)}
    sal = params.get("salary") if isinstance(params.get("salary"), dict) else None
    loc = o.get("location") or {}
    user = o.get("user") or {}
    ident = str(o["id"])

    def label(k):
        v = params.get(k)
        return v.get("label") if isinstance(v, dict) else None
    return {
        "source": "olx_ua", "country": "UA", "ledger_id": f"olx_ua:{ident}", "id": ident,
        "url": o.get("url"),
        "title": (o.get("title") or "").strip() or None,
        "employer": employer_of(user),
        "category_id": (o.get("category") or {}).get("id"),
        "region": (loc.get("region") or {}).get("name"),
        "city": (loc.get("city") or {}).get("name"),
        "created": (o.get("created_time") or "")[:10] or None,
        "refreshed": (o.get("last_refresh_time") or "")[:10] or None,
        "valid_to": (o.get("valid_to_time") or "")[:10] or None,
        "salary": {k: sal.get(k) for k in ("from", "to", "currency", "type")} if sal else None,
        "job_type": label("job_type"),
        "job_timing": label("job_timing"),
    }


class Walk:
    def __init__(self):
        self.rows, self.seen, self.calls = [], set(), 0
        self.capped, self.above_children, self.failed = [], 0, []

    def call(self, params):
        for wait in RETRY_WAITS + (None,):
            self.calls += 1
            try:
                return api(params)
            except ServerError:
                if wait is None:
                    raise
                time.sleep(wait)

    def page(self, base, count, label=""):
        offset = 0
        while offset < min(count, CAP):
            try:
                d = self.call(dict(base, offset=offset, limit=PER_CALL))
            except ServerError as e:
                self.failed.append((label, offset, str(e)))
                return
            data = d.get("data") or []
            new = 0
            for o in data:
                if o.get("id") is None or str(o["id"]) in self.seen:
                    continue
                self.seen.add(str(o["id"]))
                self.rows.append(record(o))
                new += 1
            if not data:
                break
            offset += PER_CALL

    def node(self, region, slug, cat, count, facets, label):
        base = {"category_id": cat}
        if region:
            base["region_id"] = region
        if count <= CAP:
            self.page(base, count, label)
            return
        kids = children(facets, cat, slug)
        if not kids:
            self.capped.append((label, count))
            self.page(base, count, label)
            return
        self.above_children += max(0, count - sum(k["count"] for k in kids))
        for k in kids:
            try:
                sub = self.call(dict(base, category_id=k["id"], offset=0, limit=1, facets=["category_without_exclusions"]))
            except ServerError as e:
                self.failed.append((f"{label} › {k.get('label')}", 0, str(e)))
                continue
            sub_facets = (sub.get("metadata") or {}).get("facets", {}).get("category_without_exclusions") or []
            n = (sub.get("metadata") or {}).get("visible_total_count", k["count"])
            self.node(region, slug, k["id"], n, sub_facets, f"{label} › {k.get('label')}")


def cmd_list(a):
    w = Walk()
    try:
        root = w.call({"category_id": JOBS, "offset": 0, "limit": 1, "facets": ["region"]})
    except ServerError as e:
        die(f"{API}?category_id={JOBS}: {e} three times — nothing read.")
    meta = root.get("metadata") or {}
    stated = meta.get("visible_total_count")
    regions = (meta.get("facets") or {}).get("region") or []
    if stated is None or not regions:
        die(f"{API}?category_id={JOBS}: no `visible_total_count` or no region facet — the API changed shape.", EXIT_PARTIAL)
    if a.region:
        regions = [r for r in regions if r["url"].rstrip("/").rsplit("/", 1)[-1] == a.region]
        if not regions:
            die(f"--region {a.region}: no region facet with that slug.")
    summed = sum(r["count"] for r in regions)
    for r in regions:
        slug = r["url"].rstrip("/").rsplit("/", 1)[-1]
        facets = []
        if r["count"] > CAP:
            try:
                d = w.call({"category_id": JOBS, "region_id": r["id"], "offset": 0, "limit": 1, "facets": ["category_without_exclusions"]})
            except ServerError as e:
                w.failed.append((r.get("label"), 0, str(e)))
                continue
            facets = (d.get("metadata") or {}).get("facets", {}).get("category_without_exclusions") or []
        w.node(r["id"], slug, JOBS, r["count"], facets, r.get("label"))
    if not w.rows:
        die(f"{API}: {len(regions)} region(s) walked and no offer read — the API changed shape.", EXIT_PARTIAL)
    for row in w.rows[:a.limit] if a.limit else w.rows:
        print(json.dumps(row, ensure_ascii=False))
    scope = f"region «{regions[0].get('label')}», {summed} stated" if a.region else f"the stated total {stated}, the {len(regions)} region facets summing to {summed}"
    note(f"{scope}; {w.calls} call(s); **{len(w.rows)} distinct offer(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    gap = summed - len(w.rows)
    parts = []
    if w.capped:
        parts.append("capped leaves " + ", ".join(f"«{l}» {n}" for l, n in w.capped) + f" (read to {CAP} each)")
    if w.above_children:
        parts.append(f"{w.above_children} filed above every child category")
    if w.failed:
        parts.append("unread after three tries " + ", ".join(f"«{l}» from offset {o} ({e})" for l, o, e in w.failed))
    note(f"{len(w.rows)} read against {summed} — " + ("equal." if gap == 0 else
         (f"{gap} short" if gap > 0 else f"{-gap} more") + (": " + "; ".join(parts) if parts else "; the list moves while it is walked") + "."))
    if w.failed:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="OLX Робота — the offers API, region by region and category by category under its 1 000 cap, against the total it states.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job offer, partitioned under the cap")
    s.add_argument("--region", help="one region's slug as OLX writes it (ko, lv, od …)")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
