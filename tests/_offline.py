"""No test leaves the machine, in the full suite or in one file run alone (#282, #2356).

Every `tests/test_*.py` writes `import _offline` as its first import. Until 2026-12-11 the cut lived in `test_core.py`, which
the full suite loads and a file run alone does not: one such file read the rules of four real hosts, and its tests passed.
It does not reach a child process: a test that starts a script owes its own stub.
"""

import socket
import unittest

# ---------------------------------------------------------------------------
# THE SUITE NEVER LEAVES THE MACHINE — #282, 2026-09-13
#
# On the shared tree the suite took 32 min of wall for 4 s of CPU: every
# adapter builds a `Pace` at import, `Pace` asked `_robots.verdict`, and the
# verdict fetched the host's `robots.txt` — 57 hosts, three timeouts of 15,
# 25 and 40 s each, two back-offs — so `import <adapter>` was a network
# request and the suite measured the world instead of the code. `Pace` now
# resolves lazily; this guard is what keeps the next one from shipping.
#
# Every name lookup and every connection to a host other than the loopback
# raises `NetworkCut` AND is recorded against the running test; a test that
# reached out is failed after it ran, even when the code it exercised
# swallowed the raise — `_robots` turns an unreachable rules file into an
# absence of rules (#283), silently. **The loud half is the record, not the
# raise.** Tests allowed to leave the machine are listed by id below, and
# the list is empty: an adapter is exercised on a stub of the envelope it
# documents (`itjobs.py` is the model), never on the host.
# ---------------------------------------------------------------------------

NETWORK_ALLOWED_TESTS = frozenset()          # test ids that may leave the machine — none today
NETWORK_ATTEMPTS = []                        # (test id, where) for every cut attempt
_LOOPBACK = {"127.0.0.1", "::1", "localhost", "0.0.0.0", ""}
_current_test = ["<no test running>"]


class NetworkCut(socket.gaierror):
    """Raised in place of any lookup or connection that would leave the machine."""


def _is_loopback(host):
    h = (host or "").strip("[]").lower() if isinstance(host, str) else host
    return h in _LOOPBACK or (isinstance(h, str) and h.startswith("127."))


def _cut(where):
    NETWORK_ATTEMPTS.append((_current_test[0], where))
    if _current_test[0] in NETWORK_ALLOWED_TESTS:
        return
    raise NetworkCut(f"the suite does not leave the machine (#282): {where} during {_current_test[0]}")


_real_getaddrinfo = socket.getaddrinfo
_real_connect = socket.socket.connect


def _guarded_getaddrinfo(host, port, *a, **k):
    if not _is_loopback(host):
        _cut(f"getaddrinfo({host!r}, {port!r})")
    return _real_getaddrinfo(host, port, *a, **k)


def _guarded_connect(self, address):
    host = address[0] if isinstance(address, tuple) else address
    if not _is_loopback(host):
        _cut(f"connect({address!r})")
    return _real_connect(self, address)


socket.getaddrinfo = _guarded_getaddrinfo
socket.socket.connect = _guarded_connect

_real_run = unittest.TestCase.run


def _run_and_check_the_network(self, result=None):
    """Name the running test for the cut, and fail it afterwards if it reached out."""
    _current_test[0] = self.id()
    before = len(NETWORK_ATTEMPTS)
    try:
        return _real_run(self, result)
    finally:
        mine = [w for t, w in NETWORK_ATTEMPTS[before:] if t == self.id()]
        _current_test[0] = "<no test running>"
        if mine and self.id() not in NETWORK_ALLOWED_TESTS and result is not None:
            msg = (f"{self.id()} tried to leave the machine {len(mine)} time(s) — first: {mine[0]}. "
                   f"**A test that reaches the network measures the world, not the code**: stub the envelope "
                   f"(#282), or name the test in NETWORK_ALLOWED_TESTS with the reason.")
            result.addFailure(self, (AssertionError, AssertionError(msg), None))


unittest.TestCase.run = _run_and_check_the_network
