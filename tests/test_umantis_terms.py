"""Abacus Umantis reserves its websites against text and data mining for AI: umantis.com and its subdomains, not an employer's own
domain (#2273). No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import _refusal  # noqa: E402


def load():
    spec = importlib.util.spec_from_file_location("_t_umantis_terms", os.path.join(SCRIPTS, "umantis.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class OnlyTheHostsTheNoticeNamesAreOff(unittest.TestCase):
    """Mutated (`-B`, detached copy): `bound()` true for every host -> the vanity-domain cases; false for every host -> the
    umantis cases; `allow=_allow` dropped from `fetch` -> the redirect case; the stop removed from `cmd_list` -> the list case."""

    def setUp(self):
        self.mod = load()
        self.asked = []
        self.key = None
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)
        for target, name, value in ((_refusal, "board_value", lambda b, k: (self.key, f"boards.{b}.{k} in /w/config.yml")),
                                    (self.mod, "robots_allowed", lambda host, path, **k: (self.asked.append(host) or
                                                                                          {"allowed": True, "certain": True, "host": host, "reason": "open"})),
                                    (self.mod, "robots_verdict", lambda host: self.asked.append(host) or {"sweep": True, "reason": "open"})):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)

    def call(self, fn, *a):
        err, code = io.StringIO(), None
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            try:
                fn(*a)
            except SystemExit as e:
                code = e.code
        return code, err.getvalue()

    def test_the_hosts_named_are_umantis_com_and_its_subdomains_only(self):
        for h in ("umantis.com", "recruitingapp-2713.umantis.com", "RECRUITINGAPP-1.UMANTIS.COM", "www.umantis.com:443"):
            self.assertTrue(self.mod.bound(h), h)
        for h in ("jobs.example.ch", "umantis.com.evil.example", "notumantis.com", "", None):
            self.assertFalse(self.mod.bound(h), h)

    def test_an_umantis_host_stops_before_its_rules_until_the_line_is_written(self):
        code, err = self.call(self.mod.gate, "https://recruitingapp-2713.umantis.com/Jobs/All")
        self.assertEqual((code, self.asked), (7, []))
        self.assertIn(_refusal.STOPPED, err)
        self.assertIn("Training von künstlicher Intelligenz", err)
        self.assertIn("allows the use of the contents to show search results", err, "the permission next to it is said too")
        self.key = "true"
        code, err = self.call(self.mod.gate, "https://recruitingapp-2713.umantis.com/Jobs/All")
        self.assertEqual((code, self.asked), (None, ["recruitingapp-2713.umantis.com"]))
        self.assertIn(_refusal.CROSSED, err)

    def test_an_employers_own_domain_is_read_as_any_board(self):
        code, err = self.call(self.mod.gate, "https://jobs.example.ch/Jobs/All")
        self.assertEqual((code, self.asked), (None, ["jobs.example.ch"]))
        self.assertNotIn(_refusal.STOPPED, err)

    def test_a_redirect_to_an_umantis_host_stops_there(self):
        seen = {}
        def opener(req, timeout=None, allow=None):
            seen["allow"] = allow
            raise self.mod.urllib.error.URLError("not sent")
        with mock.patch.object(self.mod._gated, "urlopen", opener):
            self.call(self.mod.fetch, "https://jobs.example.ch/Jobs/All")
        self.assertIs(seen.get("allow"), self.mod._allow)
        self.asked.clear()
        code, err = self.call(self.mod._allow, "recruitingapp-2713.umantis.com", "/Jobs/All")
        self.assertEqual((code, self.asked), (7, []))

    def test_the_list_command_stops_before_the_rules_of_an_umantis_host(self):
        code, err = self.call(self.mod.cmd_list, argparse.Namespace(host="recruitingapp-2713.umantis.com"))
        self.assertEqual((code, self.asked), (7, []))
        self.assertIn(_refusal.STOPPED, err)


if __name__ == "__main__":
    unittest.main()
