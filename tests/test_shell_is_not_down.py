"""#2103: `jobs.bcv.ch` answered 200 on every sweep and was filed as a server that is down.

The whole chain runs here, without the network: the adapter's own `list_html`, its exit code and its words, then
`checked_run.verdict` on them. Three hosts that list nothing, three different answers.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import os
import sys
import unittest
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import checked_run  # noqa: E402

SHELL = "<html><body><div id='app'></div></body></html>"


class AShellIsNotAServerThatIsDown(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("_sf2103", os.path.join(SCRIPTS, "successfactors.py"))
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)
        self.m.gate_path = lambda url: None

    def run_list(self, host):
        """(exit code, stdout, stderr, the class the runner gives)."""
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.m.list_html(argparse.Namespace(host=host, pages=1, keywords=None, with_description=False), "test")
            except SystemExit as e:
                code = e.code
        classe, _n, _e, verified = checked_run.verdict(code, out.getvalue(), err.getvalue(), self.m.RUN_CONTRACT, True)
        self.assertEqual(verified, code == 0, "only a list that was read counts as a verified run")
        return code, out.getvalue(), err.getvalue(), classe

    def test_a_known_shell_is_not_read_and_no_failure_class_is_given(self):
        self.m.get = lambda url: (200, SHELL)
        for host in ("jobs.bcv.ch", "Jobs.BCV.ch"):
            with self.subTest(host=host):
                code, out, err, classe = self.run_list(host)
                self.assertEqual((code, out, classe), (9, "", None), err)
                self.assertIn("NOT READ", err)
                self.assertIn("BROWSER ROUTE: open https://" + host + "/search/?q= in the user's own browser", err)
                self.assertIn("out of the total the page states", err, "one page is a part of the list")

    def test_an_unknown_shell_offers_no_browser_route(self):
        self.m.get = lambda url: (200, SHELL)
        self.assertNotIn("BROWSER ROUTE", self.run_list("t.example")[2])

    def test_the_line_names_a_section_the_card_really_has(self):
        path, title = self.m.BROWSER_SECTION.split(", «")
        with open(os.path.join(os.path.dirname(HERE), path), encoding="utf-8") as fh:
            self.assertIn("### " + title.rstrip("»"), fh.read())

    def test_an_unknown_shell_is_ours_to_read_and_not_a_server_that_is_down(self):
        self.m.get = lambda url: (200, SHELL)
        code, _out, err, classe = self.run_list("t.example")
        self.assertEqual((code, classe), (6, "structure_changed"), err)

    def test_a_host_that_does_not_answer_is_still_down_even_a_known_shell(self):
        def silent(req, timeout=None):
            raise urllib.error.URLError("Connection refused")

        def broken(req, timeout=None):
            raise urllib.error.HTTPError("https://t.example/", 503, "Service Unavailable", {}, None)
        for opener in (silent, broken):
            for host in ("jobs.bcv.ch", "t.example"):
                with self.subTest(opener=opener.__name__, host=host):
                    self.m._gated = argparse.Namespace(urlopen=opener)
                    _code, _out, err, classe = self.run_list(host)
                    self.assertEqual(classe, "server_down", err)

    def test_a_known_shell_that_serves_its_list_again_is_read(self):
        self.m.get = lambda url: (200, '<a href="/job/Responsable/30662-fr_FR">Responsable</a>')
        code, out, err, classe = self.run_list("jobs.bcv.ch")
        self.assertEqual((code, classe), (0, None), err)
        self.assertIn("30662", out)


if __name__ == "__main__":
    unittest.main()
