"""#2366, fourth PR: a zero the board counts is said with its witness; a zero no count backs stays a failure."""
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
import rabotakz  # noqa: E402
import rabotaru  # noqa: E402
import superjob  # noqa: E402
import wenak  # noqa: E402


def classed(fn, ns, **stubs):
    """What the launcher makes of the adapter's own run, on a stubbed transport."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with mock.patch.multiple(fn.__module__, **stubs), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(argparse.Namespace(**ns))
        except SystemExit as e:
            code = e.code or 0
    return checked_run.verdict(code, out.getvalue(), err.getvalue(), {}, True)[0], err.getvalue()


class TheBoardCountsZero(unittest.TestCase):

    def kz(self, count):
        return classed(rabotakz.cmd_list, {"limit": None, "max_pages": 1},
                       get=lambda url: (200, ""), pagination=lambda body: (count, []))

    def test_rabotakz_a_count_of_0(self):
        got, err = self.kz(0)
        self.assertIsNone(got, err)

    def test_rabotakz_no_count_is_no_witness(self):
        got, err = self.kz(None)
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)

    def sj(self, title):
        page = f'<title>{title}</title><span class="f-test-text-company-item-salary"></span>'
        return classed(superjob.cmd_list, {"limit": None}, get=lambda url: (200, page))

    def test_superjob_a_title_stating_0_vacancies(self):
        got, err = self.sj("0 вакансий")
        self.assertIsNone(got, err)

    def test_superjob_no_figure_or_a_figure_above_0_is_no_witness(self):
        for title in ("Работа", "12 вакансий"):
            with self.subTest(title):
                self.assertEqual(self.sj(title)[0], "structure_changed")


class NoCountNoWitness(unittest.TestCase):

    def test_rabotaru(self):
        got, err = classed(rabotaru.cmd_list, {"limit": None, "max_pages": 1, "all": False},
                           get=lambda url: (200, '<div class="vacancy-preview-card"></div>'))
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)

    def test_wenak(self):
        got, err = classed(wenak.cmd_list, {"limit": None, "max_pages": 1},
                           get=lambda url: (200, '<ul class="job-listings"></ul>'))
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)


if __name__ == "__main__":
    unittest.main()
