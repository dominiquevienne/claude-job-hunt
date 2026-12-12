"""iCIMS's terms bind icims.com and its subdomains, not an employer's own domain (#2379). No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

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
    spec = importlib.util.spec_from_file_location("_t_icims_terms", os.path.join(SCRIPTS, "icims.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class OnlyTheHostsTheTermsNameAreOff(unittest.TestCase):
    """Mutated (`-B`, detached copy): `bound()` true for every host -> the employer cases; `bound()` false for every
    host -> the icims cases; `allow=_allow` dropped from `get` -> the redirect case; the sibling left out of
    `check_host` -> the sibling case."""

    def setUp(self):
        self.mod = load()
        self.asked = []                                   # hosts whose rules were asked
        self.key = None                                   # what config.yml says for boards.icims.terms_acknowledged
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)
        p = mock.patch.object(_refusal, "board_value", lambda b, k: (self.key, f"boards.{b}.{k} in /w/config.yml"))
        p.start()
        self.addCleanup(p.stop)
        rules = lambda host, path, **k: (self.asked.append(host) or {"allowed": True, "certain": True, "host": host, "reason": "open"})
        p = mock.patch.object(self.mod, "robots_allowed", rules)
        p.start()
        self.addCleanup(p.stop)

    def call(self, fn, *a):
        err, code = io.StringIO(), None
        with contextlib.redirect_stderr(err):
            try:
                fn(*a)
            except SystemExit as e:
                code = e.code
        return code, err.getvalue()

    def test_the_hosts_named_are_icims_com_and_its_subdomains_only(self):
        for h in ("icims.com", "careers.icims.com", "careers-sunrise.icims.com", "field-mvtransit.icims.com", "WWW.ICIMS.COM",
                  "apply-x.icims.com:443", "careers-x.icims.com."):
            self.assertTrue(self.mod.bound(h), h)
        for h in ("careers.montenidoaffiliates.com", "jobs.lutheranseniorlife.org", "icims.com.evil.example", "noticims.com",
                  "myicims.com", "", None):
            self.assertFalse(self.mod.bound(h), h)

    def test_an_icims_host_stops_before_its_rules_until_the_line_is_written(self):
        code, err = self.call(self.mod.gate, "https://careers-sunrise.icims.com/jobs/8179")
        self.assertEqual((code, self.asked), (7, []))
        self.assertIn(_refusal.STOPPED, err)
        self.assertIn("icims.com and its subdomains", err, "the warning says which hosts the terms name")
        self.assertIn(self.mod.REFUSED["says"], err)
        self.key = "true"
        code, err = self.call(self.mod.gate, "https://careers-sunrise.icims.com/jobs/8179")
        self.assertEqual((code, self.asked), (None, ["careers-sunrise.icims.com"]))
        self.assertIn(_refusal.CROSSED, err)

    def test_an_employers_own_domain_is_read_as_any_board_and_no_warning_is_said(self):
        code, err = self.call(self.mod.gate, "https://careers.montenidoaffiliates.com/jobs/9184?lang=en-us")
        self.assertEqual((code, self.asked), (None, ["careers.montenidoaffiliates.com"]))
        self.assertNotIn(self.mod.REFUSED["says"], err)
        self.assertNotIn(_refusal.STOPPED, err)

    def test_a_redirect_to_an_icims_host_stops_there(self):
        """The redirect guard is the one `get` hands to the gated opener; asked for an icims host, it stops first."""
        seen = {}
        def opener(req, timeout=None, allow=None):
            seen["allow"] = allow
            raise self.mod.urllib.error.URLError("not sent")
        with mock.patch.object(self.mod._gated, "urlopen", opener), mock.patch.object(self.mod, "pace_for", lambda h: mock.Mock()):
            self.call(self.mod.get, "https://careers.montenidoaffiliates.com/jobs/9184")
        self.assertIs(seen["allow"], self.mod._allow)
        self.asked.clear()
        code, err = self.call(self.mod._allow, "careers-montenidoaffiliates.icims.com", "/jobs/9184")
        self.assertEqual((code, self.asked), (7, []))
        self.assertIn(_refusal.STOPPED, err)
        code, _err = self.call(self.mod._allow, "jobs.lutheranseniorlife.org", "/jobs/1")
        self.assertEqual((code, self.asked), (None, ["jobs.lutheranseniorlife.org"]))

    def test_an_icims_sibling_stops_the_check_of_an_employers_domain(self):
        with mock.patch.object(self.mod, "robots_verdict", lambda h: self.asked.append(h) or {"sweep": True, "reason": "open"}):
            code, err = self.call(self.mod.check_host, "careers.montenidoaffiliates.com", "careers-montenidoaffiliates.icims.com")
        self.assertEqual((code, self.asked), (7, []))
        self.assertIn(_refusal.STOPPED, err)


if __name__ == "__main__":
    unittest.main()
