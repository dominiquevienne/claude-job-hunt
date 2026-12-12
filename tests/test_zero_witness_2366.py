"""#2366: three adapters whose zero the launcher could not read. Each says it now with its witness; without one it stays a failure."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))

import checked_run  # noqa: E402
import itjobbank  # noqa: E402
import motravay  # noqa: E402
import raadsojobs  # noqa: E402

TODAY = datetime.date(2026, 12, 12)


def said(fn, ns, **stubs):
    """The adapter's own stderr, on a stubbed transport, and its exit code."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with mock.patch.multiple(fn.__module__, **stubs), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(argparse.Namespace(**ns))
        except SystemExit as e:
            code = e.code or 0
    return out.getvalue(), err.getvalue(), code


def classed(out, err, code):
    return checked_run.verdict(code, out, err, {}, True)[0]


class TheBoardStatesItsZero(unittest.TestCase):

    def itjobbank(self, hitcount):
        sitemap = '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>'
        page = {itjobbank.LIST: (200, f'"facets":{{}},"hitcount":{hitcount},"libraryid":null'),
                itjobbank.SITEMAP: (200, sitemap)}
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                itjobbank.cmd_list(argparse.Namespace(max_age=60, limit=None), get=page.__getitem__, today=TODAY)
            except SystemExit as e:
                code = e.code or 0
        return out.getvalue(), err.getvalue(), code

    def test_itjobbank_a_list_that_states_0_and_a_sitemap_without_advert(self):
        got = self.itjobbank(0)
        self.assertIsNone(classed(*got), got[1])
        self.assertNotIn("among the 0 read", got[1])

    def test_itjobbank_no_advert_while_the_list_states_160_is_a_failure(self):
        self.assertIsNotNone(classed(*self.itjobbank(160)))

    def motravay(self, page):
        return said(motravay.cmd_jobs, {"limit": None, "details": False, "max_age": 60},
                    get=lambda u: (200, page), robots_verdict=lambda host: {"sweep": True, "reason": ""})

    def test_motravay_a_page_that_states_0_results_and_shows_no_card(self):
        got = self.motravay("<main><p>0 results</p></main>")
        self.assertIsNone(classed(*got), got[1])

    def test_motravay_no_card_and_no_count_is_not_a_zero(self):
        self.assertIsNotNone(classed(*self.motravay("<main><p>results</p></main>")))

    def raadso(self, page):
        return said(raadsojobs.cmd_list, {"limit": None}, get=lambda u: (200, page) if u == raadsojobs.LIST else (200, "[]"))

    def test_raadsojobs_a_list_showing_0_jobs(self):
        got = self.raadso('<p><span>Showing</span> 0 <span class="x">jobs</span></p>')
        self.assertIsNone(classed(*got), got[1])

    def test_raadsojobs_no_job_linked_while_the_list_states_some_is_a_failure(self):
        got = self.raadso('<p><span>Showing</span> 3 <span class="x">jobs</span></p>')
        self.assertEqual(classed(*got), "structure_changed", got[1])


if __name__ == "__main__":
    unittest.main()
