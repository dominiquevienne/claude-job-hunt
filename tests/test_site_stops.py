"""`_site.Site.get` sends nothing more once the host was silent, or answered 403 or 429 (#2291). No request leaves."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib
import io
import json
import os
import sys
import unittest
import urllib.error

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import _site  # noqa: E402


class Answer(io.BytesIO):
    headers = {}

    def getcode(self):
        return 200


class TheFirstSilenceOrRefusalStopsTheRequests(unittest.TestCase):
    def setUp(self):
        self.sent, self.script = [], []
        self.was = _site._gated.urlopen, _site.robots_allowed, _site.Pace
        _site._gated.urlopen = self._urlopen
        _site.robots_allowed = lambda host, path, **k: {"allowed": True, "reason": ""}
        _site.Pace = lambda host, own=0.0: type("P", (), {"wait": lambda self: None})()

    def tearDown(self):
        _site._gated.urlopen, _site.robots_allowed, _site.Pace = self.was

    def _urlopen(self, req, timeout=None):
        self.sent.append(req.full_url)
        what = self.script[min(len(self.sent), len(self.script)) - 1]
        if isinstance(what, int):
            raise urllib.error.HTTPError(req.full_url, what, "x", {}, None)
        if isinstance(what, Exception):
            raise what
        return Answer(what.encode())

    def _ask(self, *script):
        self.script, self.sent = list(script), []
        s, err = _site.Site("x", "x.example"), io.StringIO()
        with contextlib.redirect_stderr(err):
            got = [s.get(f"https://x.example/{n}")[0] for n in range(4)]
        return got, len(self.sent), err.getvalue()

    def test_each_stop(self):
        for what, code in ((TimeoutError("slow"), 0), (urllib.error.URLError("reset"), 0), (403, 403), (429, 429)):
            got, sent, err = self._ask("ok", what, "ok")
            self.assertEqual((got, sent), ([200, code, 0, 0], 2), what)
            self.assertEqual(err.count("sends nothing more to x.example"), 1)

    def test_a_missing_page_or_a_server_error_stops_nothing(self):
        for code in (404, 410, 500):
            self.assertEqual(self._ask("ok", code, "ok")[:2], ([200, code, 200, 200], 4))

    def test_an_adapter_emits_what_it_read_and_ends_on_6(self):
        m = importlib.import_module("smartjobaz")
        m.S.stopped = None
        self.addCleanup(setattr, m.S, "stopped", None)
        url = "https://smartjob.az/vakansiyalar/"
        ad = '<script type="application/ld+json">' + json.dumps({"@type": "JobPosting", "title": "Aşpaz", "datePosted": "2999-01-01"}) + "</script>"
        self.script = ["<url><loc>https://smartjob.az/sitemaps/jobs/1</loc></url>",
                       "".join(f"<url><loc>{url}a-{n}</loc><lastmod>2026-12-0{9 - n}</lastmod></url>" for n in range(5)), ad, 429]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stop:
            m.cmd_list(argparse.Namespace(max_age=60, full=True, max_adverts=100))
        self.assertEqual((stop.exception.code, len(out.getvalue().splitlines()), self.sent[2:]), (6, 1, [url + "a-0", url + "a-1"]))
        self.assertIn("4 did not read", err.getvalue())


if __name__ == "__main__":
    unittest.main()
