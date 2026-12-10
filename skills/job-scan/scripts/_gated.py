"""Gated redirects: the guard is taken again on EVERY redirect target (#1605, #1607).

A redirect is a NEW request. `urllib`'s default `HTTPRedirectHandler` follows a 30x
without asking anyone, so a guard taken on the URL we were asked for says nothing about
the URL the packet is then sent to. On 2026-12-07 `bin/fetch-body.py` read
`https://www.zhaopin.com/jobs/?jl=530` this way, refused by `Disallow: /*?*`, and an
audit found 321 adapters built the same way.

Here the guard runs on each target, **on the target's own host** -- a redirect may
change host, and it is then that host's rules that decide -- and a refusal or an
unknown stops the chain BEFORE the request is built, with the exit codes every adapter
already uses: 7 refused by the rules, 8 the rules could not be read.

`RedirectRefused` is a `SystemExit`: it crosses an adapter's
`except (URLError, OSError)` untouched, so an adapter that never heard of it still ends
on the right code with the reason on stderr. A caller that wants to RECORD the refusal
(`bin/fetch-body.py`) catches it by name.

Use:

    from _gated import urlopen          # urlopen's signature: (req, timeout=, context=)
    from _gated import gated_opener     # an opener, for modules that keep one

**THE FIRST SILENCE, 403 OR 429 STOPS THE REQUESTS TO THAT HOST (#2327).** A host that refuses, or no longer answers, is not asked
for the rest of a list. From then on, in this process, a request to the same host is not sent: the caller receives the same kind of
failure it has just handled -- the same HTTP code, or a `URLError` -- and counts the page as not read, as it did before. Other hosts
are not touched, nor is a 404, a 410 or a 5xx. `stopped(host)` says why; a script whose first 403 is an ordinary answer of a public
interface, and not a refusal, calls `go_on(host)` with its reason in a comment.
"""

import io
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

import _cache_age
import _robots
from _robots import full_path

EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


class RedirectRefused(SystemExit):
    """A redirect whose target the rules refuse, or cannot decide."""

    def __init__(self, decision, target, status, source):
        super().__init__(EXIT_UNKNOWN if decision.get("allowed") is None
                         else EXIT_REFUSED)
        self.decision, self.target = decision, target
        self.status, self.source = status, source

    def message(self):
        word = "INDETERMINATE" if self.code == EXIT_UNKNOWN else "REFUSED"
        host = urllib.parse.urlsplit(self.target).netloc
        return (f"{word}: {self.source} answered HTTP {self.status} towards "
                f"{self.target}, and the rules of {host} say: "
                f"{self.decision.get('reason')} **The redirect was not followed: "
                f"no request went to the target.**")


STOPS = (403, 429)
_STOPPED = {}       # host -> the HTTP code, or the text of the network failure


def stopped(host):
    """Why nothing more is sent to `host` in this process, or None."""
    return _STOPPED.get(host)


def go_on(host):
    """Ask `host` again after a stop. The caller writes why beside the call."""
    _STOPPED.pop(host, None)


def _stop(host, why):
    _STOPPED[host] = why
    said = f"HTTP {why}" if isinstance(why, int) else why
    print(f"[stop] {host}: {said}. Nothing more is sent to this host in this run; what was not read is not read.", file=sys.stderr)


class StopAtRefusal(urllib.request.BaseHandler):
    """Send nothing to a host that refused or fell silent; note the first refusal."""

    handler_order = 90      # before the error processor, which raises on a 403

    def https_request(self, req):
        why = _STOPPED.get(req.host)
        if isinstance(why, int):
            raise urllib.error.HTTPError(req.full_url, why, "not sent: this host refused an earlier request of this run", {}, io.BytesIO(b""))
        if why:
            raise urllib.error.URLError(f"not sent: this host did not answer an earlier request of this run ({why})")
        return req

    def https_response(self, req, response):
        if response.status in STOPS:
            _stop(req.host, response.status)
        return response

    http_request, http_response = https_request, https_response


def _watched(base, name):
    """`base` with its opening method noting a network failure before it goes on to the caller."""
    def opened(self, req):
        try:
            return getattr(base, name)(self, req)
        except (urllib.error.URLError, OSError) as e:
            _stop(req.host, f"no answer ({e})")
            raise
    return type("Watched" + base.__name__, (base,), {name: opened})


_HTTPS, _HTTP = _watched(urllib.request.HTTPSHandler, "https_open"), _watched(urllib.request.HTTPHandler, "http_open")


def stop_handlers():
    """For the opener of a script that follows no redirect at all and so does not use `gated_opener`."""
    return StopAtRefusal(), _HTTP(), _HTTPS()


class GatedRedirect(urllib.request.HTTPRedirectHandler):
    """Ask the rules on each target before following it; follow 308 on every Python.

    `allow` is the guard, `_robots.allowed` unless a caller hands its own -- read at
    CALL time, so a bench that replaces the caller's guard reaches this one too."""

    def __init__(self, allow=None):
        super().__init__()
        self.allow = allow

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        t = urllib.parse.urlsplit(target)
        g = (self.allow or _robots.allowed)(t.netloc, full_path(t))
        if not g["allowed"]:
            e = RedirectRefused(g, target, code, req.full_url)
            print(e.message(), file=sys.stderr)
            raise e
        # Python 3.9 does not list 308 among the codes it follows; the guard above
        # has already run on the real code, so the base class is told 307, which
        # keeps the method and the body exactly as 308 requires.
        return super().redirect_request(req, fp, 307 if code == 308 else code,
                                        msg, headers, newurl)

    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_302(req, fp, code, msg, headers)


def gated_opener(context=None, *handlers, allow=None):
    """An opener whose redirects are gated; `context` is the TLS context, if any.

    A handler passed here that is itself a redirect handler is REFUSED: two of them
    in one opener race on `http_error_30x`, and the ungated one may win."""
    for h in handlers:
        k = h if isinstance(h, type) else type(h)
        if issubclass(k, urllib.request.HTTPRedirectHandler):
            raise TypeError(f"{k.__name__} is a redirect handler; the gated one "
                            f"already follows 30x, 308 included")
    https = _HTTPS(context=context) if context is not None else _HTTPS()
    return urllib.request.build_opener(GatedRedirect(allow), _cache_age.Watch(), StopAtRefusal(),
                                       _HTTP(), https, *handlers)


# `urllib.request.urlopen` as it was when this module loaded. No script ever assigns it
# (a test asserts so); only a test bench does, to keep a run off the network.
_STDLIB_URLOPEN = urllib.request.urlopen


def urlopen(url, data=None, timeout=socket._GLOBAL_DEFAULT_TIMEOUT, *, context=None,
            allow=None):
    """`urllib.request.urlopen`'s signature, with gated redirects.

    **One seam, for benches only.** Seventy-one tests replace the process-wide
    `urllib.request.urlopen` with a stub to keep an adapter off the network. When that
    global is NOT the standard library's, the call goes to it -- with exactly the
    arguments the caller gave, so a stub sees what it saw before #1607 -- instead of
    to the network. No script assigns that global (`EveryOutgoingClientGoesThroughThe
    GatedOpener` asserts it), so in a run the gated opener is the only path; the gated
    path itself is proven by benches on a local server."""
    if urllib.request.urlopen is not _STDLIB_URLOPEN:
        kw = {}
        if data is not None:
            kw["data"] = data
        if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
            kw["timeout"] = timeout
        if context is not None:
            kw["context"] = context
        return urllib.request.urlopen(url, **kw)
    return gated_opener(context, allow=allow).open(url, data, timeout)
