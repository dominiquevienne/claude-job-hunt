"""A node that serves Cloudflare's challenge to our client says so, and never reads as an empty board.

Measured 2026-12-24 08:05Z: www.emploi.cf and www.ethiopiawork.com both answered their list with
HTTP 403 «Just a moment...». No test here makes a request: `fetch` is replaced.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import africatalents  # noqa: E402
import checked_run  # noqa: E402
from _contract import classify  # noqa: E402

# The shape of the page, not its bytes: no raw response is kept.
CHALLENGE = ("<!DOCTYPE html><html><head><title>Just a moment...</title></head><body>"
             "<script src=\"/cdn-cgi/challenge-platform/h/b/orchestrate/chl_page/v1\"></script></body></html>")


def run(code, body, host="cf"):
    saved = africatalents.fetch
    africatalents.fetch = lambda url: (code, body)
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            with self_raises() as box:
                africatalents.cmd_jobs(argparse.Namespace(host=host, limit=None))
    finally:
        africatalents.fetch = saved
    return box.code, err.getvalue()


@contextlib.contextmanager
def self_raises():
    class Box:
        code = None
    box = Box()
    try:
        yield box
    except SystemExit as e:
        box.code = e.code
    else:
        raise AssertionError("cmd_jobs went to its end on a refused first page")


class AChallengeIsSaidAsOne(unittest.TestCase):
    def test_both_nodes_name_the_challenge_and_it_classes_as_access_refused(self):
        for host in ("cf", "et"):
            code, err = run(403, CHALLENGE, host)
            self.assertEqual(code, africatalents.EXIT_BROKEN, err)
            self.assertIn("Cloudflare challenge page served to our client", err)
            self.assertIn("neither absent nor zero", err)
            self.assertNotIn("states None", err)
            self.assertEqual(classify(**checked_run.observed(code, err)), "access_refused", err)

    def test_a_bare_403_is_not_called_a_challenge(self):
        code, err = run(403, "<html><head><title>403 Forbidden</title></head></html>")
        self.assertEqual(code, africatalents.EXIT_BROKEN, err)
        self.assertIn("HTTP 403", err)
        self.assertNotIn("challenge", err)
        self.assertEqual(classify(**checked_run.observed(code, err)), "access_refused", err)


if __name__ == "__main__":
    unittest.main()
