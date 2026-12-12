"""#2347: a tab on an address the rules refuse is logged as crossed under `override_robots`, and kept shut without it.

No request: `_robots.allowed` is stubbed with what it answers in each case."""
import _offline  # noqa: F401 — first: no test leaves the machine

import io
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))

import _robots  # noqa: E402
import checked_run  # noqa: E402

URL = "https://hiringcafe.com/?searchState=%7B%7D"
RULE = "/*?searchState=*"
CROSSED = {"allowed": True, "kind": "override", "overrode": RULE,
           "reason": f"{_robots.CROSSED_MARK} — hiringcafe.com disallows {RULE!r} to this agent (rules read 2026-12-11) "
                     "and this run is reading it anyway because you enabled boards.hiringcafe.override_robots."}
REFUSED = {"allowed": False, "rule": RULE}
OPEN = {"allowed": True, "rule": None}


class ATabHeldAgainstTheRules(unittest.TestCase):

    def tab(self, answer, url=URL):
        with tempfile.TemporaryDirectory() as d:
            log, err = os.path.join(d, "runs.jsonl"), io.StringIO()
            with mock.patch.object(_robots, "allowed", lambda host, path, board=None: dict(answer)) as _:
                code = checked_run.tab("hiringcafe", log=log, err=err, url=url)
            said = checked_run.disclaimers(log, "2000-01-01") if os.path.exists(log) else []
            shut = checked_run.disclaimers(log, "2000-01-01", "stopped") if os.path.exists(log) else []
            block = checked_run.disclaimer_block(said, "2000-01-01")
            return code, said, shut, block, err.getvalue()

    def test_crossed_under_the_key_reaches_the_disclaimers(self):
        code, said, shut, block, _ = self.tab(CROSSED)
        self.assertEqual((code, len(said), shut), (0, 1, []))
        self.assertEqual(said[0][0], "hiringcafe.browser")
        self.assertIn(_robots.CROSSED_MARK, block)

    def test_refused_without_the_key_opens_no_tab(self):
        code, said, shut, _, err = self.tab(REFUSED)
        self.assertEqual((code, said, len(shut)), (9, [], 1))
        self.assertIn("open no tab", err)

    def test_a_permitted_address_logs_nothing(self):
        code, said, shut, block, _ = self.tab(OPEN)
        self.assertEqual((code, said, shut), (0, [], []))
        self.assertIn("No written refusal was crossed", block)

    def test_without_an_address_the_rules_are_not_asked(self):
        def boom(*a, **k):
            raise AssertionError("robots.txt asked without --url")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(_robots, "allowed", boom):
            self.assertEqual(checked_run.tab("hiringcafe", log=os.path.join(d, "r.jsonl"), err=io.StringIO()), 0)

    def test_not_an_address(self):
        code, said, shut, _, _ = self.tab(OPEN, url="hiringcafe.com/x")
        self.assertEqual((code, len(shut)), (9, 1))


class HiringCafeSaysItsZero(unittest.TestCase):

    def run_search(self, total):
        import argparse
        import contextlib
        import hiringcafe
        out, err = io.StringIO(), io.StringIO()
        a = argparse.Namespace(**{k: None for k in (
            "keywords", "location", "country", "city_filter", "remote", "commitment", "seniority", "posted",
            "salary_min", "salary_currency", "limit")}, page=0, pages=1, delay=0)
        with mock.patch.object(hiringcafe, "build_state", lambda a: {}), \
             mock.patch.object(hiringcafe, "fetch_page_props", lambda params: {"ssrTotalCount": total, "ssrHits": []}), \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                hiringcafe.cmd_search(a)
                code = 0
            except SystemExit as e:
                code = e.code or 0
        return checked_run.verdict(code, out.getvalue(), err.getvalue(), {}, True)[0], err.getvalue()

    def test_a_total_of_0_is_the_boards_zero(self):
        got, err = self.run_search(0)
        self.assertIsNone(got, err)

    def test_no_total_is_no_witness(self):
        got, err = self.run_search(None)
        self.assertIsNotNone(got, err)


if __name__ == "__main__":
    unittest.main()
