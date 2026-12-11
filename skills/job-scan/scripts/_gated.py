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

**And the name is chosen here too (#1965, the owner's Q41 of 2026-12-10: the most
permissive of our two names, and the request goes out under THAT name).** `allowed()`
answers yes when the rules open a path to `ClaudeBot` alone, while every adapter sends
`Claude-User`: the request then went out under the name the rules refuse. `NameSent`
puts the open name on the request, redirects included, before it leaves.

**A 403 OR A 429 STOPS THE REQUESTS TO THAT HOST, AND SO DOES A SILENCE (#2327).** A host that refuses, or no longer answers, is not
asked for the rest of a list. From then on, in this process, a request to the same host is not sent: the caller receives the same kind
of failure it has just handled -- the same HTTP code, or a `URLError` -- and counts the page as not read, as it did before. Other hosts
are not touched, nor is a 404, a 410 or a 5xx.

**A delay that runs out, or a connection cut on the way, is not a refusal**: the same request is sent once more, 10 seconds later (or
after the host's own `Crawl-delay` when that is longer). A second one in a row stops the host. A connection refused, a name that is not
found and a certificate that is not valid stop it at once. A script's own retry after a stop is not sent: it asks `stopped(host)` before it waits.

The host is the one of the address asked, never the proxy the request goes through.

**The run says it is partial.** When the process ends, one line per host still stopped, `PARTIAL RUN`, gives the page and how many requests
were not sent; `checked_run.py` never calls such a run held or empty, and the scan report repeats the line.

`stopped(host)` says why a host is stopped; a script whose first 403 is an ordinary answer of a public interface, and not a refusal, calls
`go_on(host)` with its reason in a comment.
"""

import atexit
import io
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _cache_age
import _robots
from _robots import full_path
from _ua import BOT_TOKEN, TOKEN, ua_for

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
PARTIAL = "PARTIAL RUN"     # `checked_run.py` looks for it
RETRY_WAIT = 10.0
_STOPPED = {}       # host -> the HTTP code, or the text of the network failure
_WHERE = {}         # host -> [the page it stopped on, how many requests were not sent after it]
_sleep = time.sleep


def stopped(host):
    """Why nothing more is sent to `host` in this process, or None."""
    return _STOPPED.get(host)


def go_on(host):
    """Ask `host` again after a stop. The caller writes why beside the call."""
    _STOPPED.pop(host, None)
    _WHERE.pop(host, None)


def _page(url):
    """The address without what could be a key: of the query, only short numbers keep their value."""
    p = urllib.parse.urlsplit(url)
    q = "&".join(f"{k}={v if re.fullmatch('[0-9]{1,5}', v) else '…'}" for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True))
    return f"{p.scheme}://{p.netloc.rpartition('@')[2]}{p.path}" + (f"?{q}" if q else "")


def _host(req):
    """The host asked. `req.host` is the proxy's once a proxy has taken the request."""
    return urllib.parse.urlsplit(req.full_url).netloc


def _stop(req, why):
    _STOPPED[_host(req)] = why
    _WHERE[_host(req)] = [_page(req.full_url), 0]


def partial():
    """One sentence per host still stopped."""
    return [f"{PARTIAL} — {host}: {f'HTTP {why}' if isinstance(why, int) else why} on {_WHERE[host][0]}. {_WHERE[host][1]} later request(s) to this host "
            f"were not sent: what was not read is NOT READ, neither absent nor zero." for host, why in _STOPPED.items()]


def relay(stderr):
    """Repeat the `PARTIAL RUN` lines of a child process on this one's stderr. A script that sends its requests through a child keeps the
    child's stderr for itself: without this, a list cut at page 3 ends like a list read whole (#2327)."""
    for line in (stderr or "").splitlines():
        if line.startswith(PARTIAL):
            print(line, file=sys.stderr)


@atexit.register
def _say_partial():
    for line in partial():
        print(line, file=sys.stderr)


def _passing(e):
    """A delay that ran out or a connection cut on the way, as opposed to one refused, never found or not to be trusted."""
    e = getattr(e, "reason", e) if isinstance(e, urllib.error.URLError) else e
    if isinstance(e, ssl.SSLError):
        return isinstance(e, (ssl.SSLEOFError, ssl.SSLZeroReturnError, socket.timeout)) or "EOF occurred" in str(e) or "UNEXPECTED_EOF" in str(e)
    return isinstance(e, (TimeoutError, socket.timeout, ConnectionResetError, ConnectionAbortedError, BrokenPipeError))


def _wait(host):
    """10 seconds, or the host's own `Crawl-delay`, read from what this process already holds: nothing is asked for it."""
    body = (_robots._CACHE.get((host, _robots._FETCH)) or {}).get("body")
    return max(RETRY_WAIT, (_robots.delay_for(body) if isinstance(body, str) else None) or 0.0)


class StopAtRefusal(urllib.request.BaseHandler):
    """Send nothing to a host that refused or fell silent; note the first refusal."""

    handler_order = 90      # before the error processor, which raises on a 403

    def https_request(self, req):
        why = _STOPPED.get(_host(req))
        if why:
            _WHERE[_host(req)][1] += 1
        if isinstance(why, int):
            raise urllib.error.HTTPError(req.full_url, why, "not sent: this host refused an earlier request of this run", {}, io.BytesIO(b""))
        if why:
            raise urllib.error.URLError(f"not sent: this host did not answer an earlier request of this run ({why})")
        return req

    def https_response(self, req, response):
        if response.status in STOPS:
            _stop(req, response.status)
        return response

    http_request, http_response = https_request, https_response


def _watched(base, name):
    """`base` with its opening method asking once more after a failure that may pass, and noting a failure before it goes on to the caller."""
    def opened(self, req):
        for last in (False, True):
            try:
                return getattr(base, name)(self, req)
            except (urllib.error.URLError, OSError) as e:
                if last or not _passing(e):
                    _stop(req, f"no answer, asked twice ({e})" if last else f"no answer ({e})")
                    raise
            wait = _wait(_host(req))
            print(f"[slow] {_host(req)}: no answer in the time allowed, or the connection was cut; asked once more in {wait:.0f} s.", file=sys.stderr)
            _sleep(wait)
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


class NameSent(urllib.request.BaseHandler):
    """Carry the one of our two names that the rules open this path to (#1965).

    The name already on the request stays whenever the rules open the path to it, and
    also when they open it to neither: a user's `override_robots` crosses a refusal, it
    does not change who we are. Only a User-Agent of ours is touched.

    **It asks the rules the guard has already read, and reads none itself.** A host no
    guard asked about in this run (an API under the user's own key) keeps its name and
    receives no extra request."""

    def http_request(self, req):
        ua = req.get_header("User-agent") or ""
        carried = next((n for n in (TOKEN, BOT_TOKEN) if ua == ua_for(n)), None)
        t = urllib.parse.urlsplit(req.full_url)
        if carried is None or not _robots.rules_read(t.netloc):
            return req
        other = BOT_TOKEN if carried == TOKEN else TOKEN
        opens = lambda name: _robots._allowed_by_rules(  # noqa: E731
            t.netloc, full_path(t), agents=(name.lower(),))["allowed"]
        if opens(carried) is False and opens(other) is True:
            req.add_header("User-agent", ua_for(other))
        return req

    https_request = http_request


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
    return urllib.request.build_opener(GatedRedirect(allow), NameSent(), _cache_age.Watch(), StopAtRefusal(),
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
