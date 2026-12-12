"""#2366, fifth PR: a zero the board counts is said with its witness; a zero no count backs stays a failure."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))

import anofm  # noqa: E402
import bossaz  # noqa: E402
import checked_run  # noqa: E402
import cvvp  # noqa: E402
import mojedelo  # noqa: E402
import tootukassa  # noqa: E402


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

    def check(self, run, witnessed, absent):
        got, err = run(witnessed)
        self.assertIsNone(got, err)
        got, err = run(absent)
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)

    def test_anofm_a_total_of_0(self):
        run = lambda total: classed(anofm.cmd_list, {"limit": None, "max_pages": 1},
                                    post=lambda url, payload: (200, {"rows": [], **({} if total is None else {"total": total})}))
        self.check(run, 0, None)

    def test_bossaz_a_total_count_of_0(self):
        run = lambda total: classed(bossaz.cmd_list, {"limit": None}, get=lambda url: (200, ""),
                                    connection=lambda body: {"nodes": [], **({} if total is None else {"totalCount": total})})
        self.check(run, 0, None)

    def test_cvvp_an_empty_list_from_the_view(self):
        run = lambda data: classed(cvvp.cmd_list, {"limit": None, "max_pages": 1}, get=lambda url: (200, data))
        self.check(run, [], [{"no": "id"}])

    def test_mojedelo_a_total_of_0(self):
        run = lambda total: classed(mojedelo.cmd_list, {"limit": None, "max_pages": 1}, routing=lambda body: {"h": "1"},
                                    get=lambda url, headers=None: (200, json.dumps({"data": {"items": [], **({} if total is None else {"total": total})}})))
        self.check(run, 0, None)

    def test_tootukassa_states_no_total(self):
        index = "<loc>https://www.tootukassa.ee/web/joboffers/sitemap.xml?page=1</loc>"
        got, err = classed(tootukassa.cmd_list, {"limit": None}, get=lambda url: (200, index if url == tootukassa.INDEX else "<urlset/>"))
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)


if __name__ == "__main__":
    unittest.main()
