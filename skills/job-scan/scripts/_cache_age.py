"""Say it when a page an adapter read came from a cache more than a day old. #2102.

jobup answered 200 with well-formed advertisements taken from an edge cache up to 115 h
old (2026-12-10), and only its own adapter said so. Every adapter opens its URLs through
`_gated`, so the age is read there, once, on every answer.

WHAT IS SAID. One line on stderr when the run ends, if at least one answer was older than
`MAX_AGE`. It gives the age of every page read from that host, in reading order, because
the pages of one search do not share one age. The sentence holds page by page: a page N
hours old lacks whatever was published in the last N hours. Nothing is claimed about the
output as a whole, nor about an answer whose age the host does not give.

WHAT IT DOES NOT DO. The exit code is unchanged: this layer does not know which page is a
list. `jobup.py`, which knows, exits 5 and calls `clear()` so the fact is said once.

THE HOST IS NAMED, NEVER THE ADDRESS. An address can carry a key or a token, and this line
travels with stderr into the failure reports that users may publish.

A RELATIVE DATE COUNTS FROM THE PAGE, NOT FROM THE READING. «2 hours ago» on a page 88 h
old is three days and a half (naydizdes, #2197). `produced()` says when the last page read
was made, and `estimated_date()` counts from there.
"""

import atexit
import datetime
import json
import re
import sys
import urllib.parse
import urllib.request

from _provenance import cache_state

# A daily sweep learns nothing from a page older than its own interval (#1260).
MAX_AGE = 86400
SHOWN = 12
# Not pages: staffpoint's adapter reads one of its site's scripts, 25.5 h old beside a
# list that came from the origin (2026-12-10). An old script hides no advertisement.
ASSETS = ("javascript", "text/css", "image/", "font/")

_READS = []             # (host, age in seconds or None, served from a cache)


class Watch(urllib.request.BaseHandler):
    """Note the age of each answer that passes through an opener; change nothing."""

    def http_response(self, request, response):
        kind = (response.headers.get("Content-Type") or "").lower()
        if response.code == 200 and not any(a in kind for a in ASSETS):
            record(urllib.parse.urlsplit(request.full_url).hostname, response.headers)
        return response

    https_response = http_response


def record(host, headers):
    state = cache_state(headers)
    _READS.append((host or "?", state["age_s"], state["served_from"] == "edge"))


def produced(now=None):
    """When the last page read was made, or `None` when a cache gives no age. #2197.

    An answer from the origin was made now. So was a page no opener saw: a bench that
    replaces the reader hands its own page over."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if not _READS:
        return now
    _host, age, cached = _READS[-1]
    if age is None and cached:
        return None
    return now - datetime.timedelta(seconds=age or 0)


_AGO = re.compile(r"(?i)^\s*(?:(an?|\d+)\s+(minute|hour|day)s?\s+ago|(today|yesterday))\s*$")


def estimated_date(text, made):
    """The day an English relative date means on a page made at `made`, or `None`.

    Good to about a day, because «3 days ago» is itself rounded. «Last week» and longer
    are not turned into a day."""
    m = _AGO.match(text or "")
    if not m or made is None:
        return None
    if m.group(3):
        back = datetime.timedelta(days=m.group(3).lower() == "yesterday")
    else:
        n = 1 if m.group(1).lower() in ("a", "an") else int(m.group(1))
        back = datetime.timedelta(**{m.group(2).lower() + "s": n})
    return (made - back).date().isoformat()


# #2686: the age of EVERY page of a list, on every run, kept by `checked_run.py` in `runs.jsonl`.
# Without it a day's freshness could not be read back: on 2026-12-15 a sweep 20.8 h after the
# previous one came back almost fresh, and whether its pages were cached under the 24 h guard was
# no longer knowable. One line, machine-read, the host named and never the address.
PAGE_AGES = "[page ages]"
# #2686: what a stale list's run should do next, machine-read by `checked_run.py`. `browser · <where>`
# when a fresh route is measured, `none` when none is: then the report must say it cannot.
FRESH_ROUTE = "[fresh route]"


def page_ages_line(host, pages):
    """`pages` is `[(page, seconds or None, served from a cache)]`: one line, reading order."""
    return f"{PAGE_AGES} " + json.dumps(
        {"host": host, "pages": [{"page": p, "age_s": a, "cached": bool(h)} for p, a, h in pages]},
        ensure_ascii=False, sort_keys=True)


def read_page_ages(stderr):
    """Every `[page ages]` record a run printed, in order; a line that does not parse is skipped."""
    out = []
    for line in (stderr or "").splitlines():
        line = line.strip()
        if not line.startswith(PAGE_AGES):
            continue
        try:
            got = json.loads(line[len(PAGE_AGES):])
        except ValueError:
            continue
        if isinstance(got, dict) and isinstance(got.get("pages"), list):
            out.append(got)
    return out


def fresh_route_line(site, where):
    return f"{FRESH_ROUTE} {site}: " + (f"browser · {where}" if where else "none")


def read_fresh_route(stderr):
    """`(site, where or None)` from the last `[fresh route]` line, or `None` when there is none."""
    for line in reversed((stderr or "").splitlines()):
        line = line.strip()
        if line.startswith(FRESH_ROUTE):
            site, _sep, what = line[len(FRESH_ROUTE):].strip().partition(": ")
            if site and what:
                return site, (what[len("browser · "):] if what.startswith("browser · ") else None)
    return None


def clear():
    """Forget the reads: the caller has said their age itself."""
    _READS.clear()


def lines(reads):
    """One sentence per host that served a page older than `MAX_AGE`; pure."""
    out = []
    for host in dict.fromkeys(h for h, _a, _c in reads):
        ages = [(a, c) for h, a, c in reads if h == host]
        old = [a for a, _c in ages if a is not None and a > MAX_AGE]
        if not old:
            continue
        said = ["age not given" if a is None and c else
                "from the origin" if not a else f"{a / 3600.0:.1f} h" for a, c in ages]
        more = f", and {len(said) - SHOWN} more" if len(said) > SHOWN else ""
        out.append(
            f"[cache age] {host}: {len(old)} of {len(ages)} page(s) read came from a "
            f"cache more than {MAX_AGE // 3600} h old, the oldest {max(old) / 3600.0:.1f} h. "
            f"In reading order: {', '.join(said[:SHOWN])}{more}. A page that old lacks "
            f"whatever was published since, and a date it writes as «2 hours ago» counts "
            f"from when it was made.")
    return out


def _say():
    for line in lines(_READS):
        print(line, file=sys.stderr)


atexit.register(_say)
