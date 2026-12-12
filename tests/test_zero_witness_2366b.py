"""#2366, second PR: four adapters say their zero with the board's own witness; without one it stays a failure."""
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

import checked_run  # noqa: E402
import jobthai  # noqa: E402
import pinpoint  # noqa: E402
import recruitee  # noqa: E402
import taiwanjobs  # noqa: E402


def classed(fn, ns, **stubs):
    """What the launcher makes of the adapter's own run, on a stubbed transport."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with mock.patch.multiple(fn.__module__, **stubs), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(argparse.Namespace(**ns))
        except SystemExit as e:
            code = e.code or 0
    return checked_run.verdict(code, out.getvalue(), err.getvalue(), {}, True)[0], err.getvalue()


class TheEndpointAnswersAnEmptyList(unittest.TestCase):

    def test_pinpoint(self):
        got, err = classed(pinpoint.cmd_jobs, {"tenant": "t"}, api=lambda *_: ({"data": []}, "u"))
        self.assertIsNone(got, err)
        self.assertIsNotNone(classed(pinpoint.cmd_jobs, {"tenant": "t"}, api=lambda *_: ({}, "u"))[0])

    def test_recruitee(self):
        got, err = classed(recruitee.cmd_jobs, {"tenant": "t"}, api=lambda *_: ({"offers": []}, "u"))
        self.assertIsNone(got, err)
        self.assertIsNotNone(classed(recruitee.cmd_jobs, {"tenant": "t"}, api=lambda *_: ({}, "u"))[0])


class TheBoardCountsZero(unittest.TestCase):

    def taiwan(self, data):
        page = '<input id="x_hidQStamp" value="s">'
        fetch = lambda url, data_=None, _d=data: (200, page) if url == taiwanjobs.PAGE else (200, json.dumps(_d))
        return classed(taiwanjobs.cmd_list, {"max_windows": 1, "limit": None}, fetch=fetch)

    def test_taiwanjobs_a_total_of_0(self):
        got, err = self.taiwan({"rows": [], "totalRowsAll": 0})
        self.assertIsNone(got, err)

    def test_taiwanjobs_no_total_is_no_witness(self):
        got, err = self.taiwan({"rows": []})
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)

    def jobthai(self, data):
        state = {"props": {"apolloState": {"ROOT_QUERY": {"searchJobs({})": {"data": data}}}}}
        page = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(state)}</script>'
        return classed(jobthai.cmd_list, {"limit": None}, get=lambda url: (200, page))

    def test_jobthai_a_total_of_0(self):
        got, err = self.jobthai({"total": 0, "data": []})
        self.assertIsNone(got, err)

    def test_jobthai_no_total_or_a_total_above_0_is_no_witness(self):
        for data in ({"data": []}, {"total": 4, "data": []}):
            with self.subTest(data):
                self.assertEqual(self.jobthai(data)[0], "structure_changed")


if __name__ == "__main__":
    unittest.main()
