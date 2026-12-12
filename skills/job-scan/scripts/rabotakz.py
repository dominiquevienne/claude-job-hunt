#!/usr/bin/env python3
"""rabota.kz — an independent Kazakh job board (operated by TOO «E-solutions.kz», not the HeadHunter network), read page after page through the state its own list pages carry, against the figure the same state gives.

  rabotakz.py list [--limit N] [--max-pages N]

THE RULES: `User-agent: *`; refused: `/auth`, `/fav`, `/note`, `/my` (the account) and the
`?after=` / `&after=` cursor on `/cv/*` and `/job/*`. The list and its numbered pager
(`/job/list?page=N`, the links the page writes) are open. CVs (`/cv/`) are never touched.

THE PAGE: `/job/list?page=N` is rendered by the server with its Relay cache in
`window.ssrRelayCache`: the `JobListPaginationQuery` entry holds
`viewer.jobEsPagination = {count, items: [20]}`, sorted by `userTouchedAt` descending
(7 894 on 2026-12-08). The walk reads page 1, 2, … until a page brings nothing new or the
distinct rows reach the stated count; a page of repeats only does not stop it, and a
page that comes back EMPTY before the count is reached is re-read once, ten seconds later
— counted and printed; empty again, the walk stops and says where. The
order is the employers' last touch, so the list can move under the walk: repeats are
counted and said, and the reason the walk stopped is printed.

THE RECORD: id, address (`/job/list/<id>` — never opened), title (`position`), employer
(`company.displayedName`), city (`location.name`), pay (`salary.from`/`to`, KZT),
experience, employment, `posted` (`createdAt`), `updated` (`userTouchedAt`), `expires`
(`expiredAt`). **Never emitted**: the description (`description`, `descriptionRaw`), the
duties (`skills`), the employer's cabinet data. Title and employer are scrubbed of e-mail
addresses and telephone numbers — seven digits and more: a city number in Kazakhstan is
written locally with seven («272-34-56»). Requests go through `_gated` (#1607), one second
apart.

THE WITNESS: the state's own `count`, compared with the distinct rows read PLUS the index
entries that carry no record (`fromMongo: null`: an id and a score, nothing else) — 420 of
7 894 on 2026-12-08, counted and named by page, never emitted: the count includes them.

Measured for #1830, 2026-12-08 20:15–20:30 UTC.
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

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "rabota.kz"
BASE = "https://rabota.kz"
PAGE = BASE + "/job/list?page={n}"
CACHE = re.compile(r"<script[^>]*>\s*window\.ssrRelayCache=(.*?);?\s*</script>", re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# #1829: a Kazakh fixed number is written locally with seven digits after the area code
# («272-34-56»; ITU plan T020200006F0003, 298 localities) — `seven=True`; the 5- and 6-digit
# forms of a locality are scrubbed after a cue (`_withheld.PHONE_CUES`, Kyrgyz / Kazakh / Russian)
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d", seven=True)
MAX_PAGES = 600
PER_PAGE = 20  # the page's own `perPage`
RETRY_WAIT = 10  # seconds before the one re-read of a page that came back empty (2026-12-08: page 45)
sleep = time.sleep
EXPERIENCE = {"noExperience": "none", "between1And3": "1-3 years", "between3And6": "3-6 years", "moreThan6": "6+ years"}

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[rabotakz] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def pagination(body):
    """(count, items) of the page's `JobListPaginationQuery` — (None, None) if absent."""
    m = CACHE.search(body or "")
    if not m:
        return None, None
    try:
        cache = json.loads(m.group(1))
    except ValueError:
        return None, None
    for entry in cache if isinstance(cache, list) else []:
        if not (isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], str)):
            continue
        try:
            query = json.loads(entry[0]).get("queryID")
        except (ValueError, AttributeError):
            continue
        if query != "JobListPaginationQuery":
            continue
        try:
            p = entry[1]["data"]["viewer"]["jobEsPagination"]
        except (KeyError, TypeError):
            return None, None
        return p.get("count"), p.get("items")
    return None, None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def day(v):
    return v[:10] if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v) else None


def record(item):
    j = item.get("fromMongo") if isinstance(item, dict) else None
    if not isinstance(j, dict):
        return None
    jid = j.get("_id") or item.get("_id")
    if not jid:
        return None
    title, t1 = scrub((j.get("position") or "").strip() or None)
    company = j.get("company") if isinstance(j.get("company"), dict) else {}
    employer, t2 = scrub((company.get("displayedName") or company.get("name") or "").strip() or None)
    pay = j.get("salary") if isinstance(j.get("salary"), dict) else {}
    r = {
        "source": "rabotakz", "country": "KZ", "ledger_id": f"rabotakz:{jid}", "id": jid,
        "url": f"{BASE}/job/list/{jid}",
        "title": title,
        "employer": employer,
        "place": (j.get("location") or {}).get("name") if isinstance(j.get("location"), dict) else None,
        "pay_min": pay.get("from") if isinstance(pay.get("from"), (int, float)) else None,
        "pay_max": pay.get("to") if isinstance(pay.get("to"), (int, float)) else None,
        "currency": pay.get("currency") if (pay.get("from") or pay.get("to")) else None,
        "experience": EXPERIENCE.get(j.get("jobExperience"), j.get("jobExperience")),
        "employment": j.get("jobEmployment") or None,
        "posted": day(j.get("createdAt")),
        "updated": day(j.get("userTouchedAt")),
        "expires": day(j.get("expiredAt")),
    }
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    kept, seen, n, count, repeats, failed, stop, rereads, short = [], set(), 0, None, 0, None, None, [], []
    empty = []  # (page, index id) of the index entries whose record is null
    while n < a.max_pages:
        n += 1
        url = PAGE.format(n=n)
        code, body = get(url)
        c, items = pagination(body)
        if code == 200 and items == [] and kept and not (isinstance(count, int) and len(kept) >= count):
            # an empty page in the middle of the walk is not its end: one re-read after a delay, counted
            sleep(RETRY_WAIT)
            code, body = get(url)
            c, items = pagination(body)
            rereads.append(f"page {n}: {'still empty' if items == [] else f'{len(items)} row(s) on the re-read'}")
        if code != 200 or not isinstance(items, list):
            if not kept:
                die(f"{url}: HTTP {code} and no `jobEsPagination` in the page's state — the page changed shape or refused.")
            failed = f"{url}: HTTP {code}, no `jobEsPagination`"
            break
        if count is None and isinstance(c, int):
            count = c
        new = 0
        for item in items:
            r = record(item)
            if r is None:
                empty.append((n, item.get("_id") if isinstance(item, dict) else None))
                continue
            if r["id"] in seen:
                repeats += 1
                continue
            seen.add(r["id"])
            kept.append(r)
            new += 1
        if 0 < len(items) < PER_PAGE:
            short.append((n, len(items)))
        if not items:
            stop = f"page {n} came back with no row" + (f" twice, the second time after {RETRY_WAIT} s" if kept else "")
            break
        if isinstance(count, int) and len(kept) + len(empty) >= count:
            stop = "the count was reached"
            break
        # a page of repeats only is the list moving under the walk (last touched first): go on
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the list, {n} page(s) of 20: **{len(kept)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) — the list moved under the walk" if repeats else "")
         + (f"; stopped: {stop}" if stop else (f"; stopped at --max-pages {a.max_pages}" if n >= a.max_pages else "")) + ".")
    inner = [f"{p} ({k})" for p, k in short if p != n]
    if inner:
        note(f"**{len(inner)} page(s) before the last brought fewer than {PER_PAGE} rows** — page (rows): "
             + ", ".join(inner[:40]) + (" …" if len(inner) > 40 else "") + f"; {sum(PER_PAGE - k for p, k in short if p != n)} row(s) short in all.")
    if empty:
        pages = sorted({p for p, _ in empty})
        note(f"**{len(empty)} entry(ies) of the board's index carried no record** (`fromMongo: null` — an id and a "
             f"search score, no title, employer or date) — not emitted, counted; on {len(pages)} page(s), the first: "
             + ", ".join(map(str, pages[:20])) + (" …" if len(pages) > 20 else "") + ".")
    if rereads:
        note(f"{len(rereads)} empty page(s) re-read once after {RETRY_WAIT} s: " + "; ".join(rereads) + ".")
    walked = len(kept) + len(empty)
    if isinstance(count, int):
        if walked >= count:
            note(f"the page's own `count` is {count} — read in full: {len(kept)} emitted"
                 + (f" + {len(empty)} without a record" if empty else "") + (f" ({walked - count} more)" if walked > count else "") + ".")
        else:
            note(f"the page's own `count` is {count} — **{count - walked} fewer read**"
                 + (f" ({len(kept)} emitted + {len(empty)} without a record)" if empty else "") + " ("
                 + (f"the walk stopped at --max-pages {a.max_pages}" if n >= a.max_pages and not stop else f"stopped: {stop}" if stop else "the walk broke")
                 + (f"; {repeats} repeat(s) mean rows moved to pages already read" if repeats else "") + ").")
    else:
        note("the page's state gave no `count` — nothing to compare" + ("; a zero here has no witness." if not kept else "."))   # #2366
    if count == 0 and not walked:
        note(stated_zero("the page's state gives `count` 0"))   # #2366
    if failed:
        note(f"**the walk broke** — {failed}; the {len(kept)} read are printed.")
    if failed or (isinstance(count, int) and walked < count):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="rabota.kz (Kazakhstan, not the HeadHunter network) — every vacancy through the list pages' own state, against its count; no vacancy page, no description, no CV.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy, 20 a page, last touched first")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
