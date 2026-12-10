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
"""

import socket
import sys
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
    https = (urllib.request.HTTPSHandler(context=context) if context is not None
             else urllib.request.HTTPSHandler())
    return urllib.request.build_opener(GatedRedirect(allow), NameSent(), _cache_age.Watch(),
                                       https, *handlers)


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
