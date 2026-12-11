#!/usr/bin/env python3
"""One host, its rules, its pace and its run line: what six adapters of 2026-12-10 would have copied.

    S = Site("rekrute", "www.rekrute.com", "fr")
    code, page = S.get(url)      # the rules are asked on the exact address, then the pace, then the request

`get` never raises on an HTTP code: it returns it. It stops the run on a refused path (7), on rules that could
not be established (8), and on an address outside the host. A network failure is `(0, "")`, counted by the
caller as not read.

**The first silence, 403 or 429 stops the requests**: the host no longer answers or no longer wants us, and the rest of a
list is a burden to it. `get` then answers `(0, "")` to every address without sending anything, so the caller emits what it has
read, counts the rest as not read and ends on 6.

`scrub` takes an e-mail or a telephone out of a string and leaves a marker, which `declare` reads back: a
record says what left IT, never what the board carries in general.
"""
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import maybe_gunzip
from _ua import UA
from _withheld import withheld_a_contact

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STOPS = (403, 429)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().\-/]{6,}\d", seven=True)
_ENTRY = re.compile(r"(?s)<(?:\w+:)?(?:url|sitemap)>(.*?)</(?:\w+:)?(?:url|sitemap)>")
_LOC = re.compile(r"(?s)<(?:\w+:)?loc>\s*(?:<!\[CDATA\[)?\s*([^\s<\]]+)")
_MOD = re.compile(r"(?s)<(?:\w+:)?lastmod>\s*(?:<!\[CDATA\[)?\s*([^\s<\]]+)")


class Site:
    def __init__(self, name, host, lang="en", own=2.0):
        self.name, self.host, self.lang, self.own, self._pace = name, host, lang, own, None
        self.stopped = None         # why nothing more is sent, once the host was silent or refused

    def note(self, msg):
        print(f"[{self.name}] {msg}", file=sys.stderr)

    def die(self, msg, code=EXIT_BROKEN):
        print(f"ERROR: {msg}", file=sys.stderr)
        sys.exit(code)

    def gate(self, url):
        parts = urllib.parse.urlsplit(url)
        if parts.scheme != "https" or parts.netloc != self.host:
            self.die(f"{url}: not {self.host} — never sent", EXIT_REFUSED)
        a = robots_allowed(parts.netloc, full_path(parts))
        if a["allowed"] is None:
            self.die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
        if not a["allowed"]:
            self.die(f"{url}: {a['reason']}", EXIT_REFUSED)
        return a

    def _stop(self, url, why):
        self.stopped = why
        self.note(f"{url}: {why} — the run sends nothing more to {self.host}; what it has not read is counted as such.")

    def get(self, url, form=None, query=None):
        """`form`, or `query` sent as JSON: what the page itself sends by POST for its list; the rules and the stops are the same."""
        if self.stopped:
            return 0, ""
        self.gate(url)
        self._pace = self._pace or Pace(self.host, own=self.own)
        self._pace.wait()
        req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": self.lang, **({"Content-Type": "application/json"} if query is not None else {})},
                                     data=json.dumps(query).encode() if query is not None else None if form is None else urllib.parse.urlencode(form).encode())
        try:
            with _gated.urlopen(req, timeout=90) as r:
                return r.getcode(), decode_body(maybe_gunzip(r.read()), r.headers)[0]
        except urllib.error.HTTPError as e:
            if e.code in STOPS:
                self._stop(url, f"HTTP {e.code}")
            return e.code, ""
        except (urllib.error.URLError, OSError) as e:
            self._stop(url, f"{type(e).__name__}: {e}")
            return 0, ""


def entries(xml):
    """[(address, lastmod or None)] of a sitemap or a sitemap index, in document order."""
    out = []
    for block in _ENTRY.findall(xml or ""):
        loc, mod = _LOC.search(block), _MOD.search(block)
        if loc:
            out.append((htmlmod.unescape(loc.group(1)), mod.group(1) if mod else None))
    return out


def flat(markup):
    """The visible text of a fragment, on one line."""
    s = re.sub(r"(?s)<(script|style|svg|noscript)\b.*?</\1>", " ", markup or "")
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def scrub(s):
    """One line of free text without an e-mail or a telephone; a whole, real date is left alone."""
    if not s:
        return None
    s = MAIL_RE.sub("[e-mail withheld]", flat(str(s)))
    s = PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", s)
    return s.strip() or None


def declare(rec, never_emitted=()):
    """Write on the record what left it: the markers met, and the contacts the PAGE carried and the record has no key for."""
    took = sorted(set(_withheld.taken(rec)) | set(never_emitted))
    rec["withheld_fields"] = took
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    return rec


def contacts_in(text):
    """The names of the contacts a text holds, for `declare`: the text itself is not emitted."""
    took = []
    if MAIL_RE.search(text or ""):
        took.append("email")
    if any(not _withheld.is_date(m.group(0)) for m in PHONE_RE.finditer(text or "")):
        took.append("telephone")
    return took


def emit(rec):
    print(json.dumps(rec, ensure_ascii=False), flush=True)


def sample_line(read, total, full_flag="--full"):
    return (f"{read} of {total} advert(s) read" if read >= total
            else f"{read} of {total} advert(s) read — a SAMPLE, the newest first (`{full_flag}` reads them all)")
