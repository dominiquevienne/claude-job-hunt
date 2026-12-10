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
"""

import atexit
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
            f"whatever was published since; the rows it gave are not wrong for that.")
    return out


def _say():
    for line in lines(_READS):
        print(line, file=sys.stderr)


atexit.register(_say)
