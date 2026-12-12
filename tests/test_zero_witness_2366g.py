"""#2366, last PR: a zero the board counts is said with its witness; a zero no count backs stays a failure."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))

import checked_run  # noqa: E402
import gsz  # noqa: E402
import jobindex  # noqa: E402
import joblab  # noqa: E402


def classed(fn, ns, **stubs):
    """What the launcher makes of the adapter's own run, on a stubbed transport."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with mock.patch.multiple(fn.__module__, **stubs), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(argparse.Namespace(**ns))
        except SystemExit as e:
            code = e.code or 0
    return checked_run.verdict(code, out.getvalue(), err.getvalue(), {}, True)[0], err.getvalue()


class ZeroCases(unittest.TestCase):

    def gsz(self, page):
        return classed(gsz.cmd_list, {"all": False, "max_pages": 1, "limit": None}, get=lambda url: (200, page))

    def test_gsz_a_stated_0(self):
        got, err = self.gsz('<select id="paginate_by_select"></select> Количество заявленных вакансий: 0')
        self.assertIsNone(got, err)

    def test_gsz_no_figure_is_no_witness(self):
        got, err = self.gsz('<select id="paginate_by_select"></select>')
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)

    def joblab(self, page):
        return classed(joblab.cmd_list, {"limit": None}, get=lambda url: (200, page))

    def test_joblab_a_stated_0(self):
        got, err = self.joblab('<p class="prof"></p><p>0 вакансий</p>')
        self.assertIsNone(got, err)

    def test_joblab_no_figure_or_a_figure_above_0_is_no_witness(self):
        for page in ('<p class="prof"></p>', '<p class="prof"></p><p>12 вакансий</p>'):
            with self.subTest(page):
                self.assertEqual(self.joblab(page)[0], "structure_changed")

    def jobindex(self, hitcount):
        return classed(jobindex.cmd_search, {"q": "zzz", "area": None, "max_age": 60}, get=lambda url: (200, ""),
                       search_response=lambda body: {"results": [], "hitcount": hitcount})

    def test_jobindex_a_hitcount_of_0(self):
        got, err = self.jobindex(0)
        self.assertIsNone(got, err)

    def test_jobindex_no_hitcount_is_a_failure(self):
        self.assertIsNotNone(self.jobindex(None)[0])


if __name__ == "__main__":
    unittest.main()
