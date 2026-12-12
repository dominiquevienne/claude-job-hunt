"""#2366, sixth PR: a zero the board counts is said with its witness; a zero no count backs stays a failure."""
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

import apec  # noqa: E402
import checked_run  # noqa: E402
import empleate  # noqa: E402
import gech  # noqa: E402
import jobandtalent  # noqa: E402
import oposiciones  # noqa: E402


def classed(fn, args, **stubs):
    """What the launcher makes of the adapter's own run, on a stubbed transport."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with mock.patch.multiple(fn.__module__, **stubs), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*args)
        except SystemExit as e:
            code = e.code or 0
    return checked_run.verdict(code, out.getvalue(), err.getvalue(), {}, True)[0], err.getvalue()


def ns(**kw):
    return argparse.Namespace(**kw)


class TheBoardCountsZero(unittest.TestCase):

    def test_apec_a_total_count_of_0(self):
        a = ns(size=20, page=0, pages=1)
        got, err = classed(apec.cmd_search, (a,), build=lambda *x: {}, call=lambda body: {"totalCount": 0, "resultats": []})
        self.assertIsNone(got, err)
        got, err = classed(apec.cmd_search, (a,), build=lambda *x: {}, call=lambda body: {"resultats": []})
        self.assertEqual(got, "structure_changed", err)

    def solr(self, n):
        return lambda *x, **k: {"response": {"numFound": n, "docs": []}}

    def test_empleate_solr_finds_0(self):
        got, err = classed(empleate.sweep, (ns(limit=None),), build_fq=lambda a: "q", solr=self.solr(0))
        self.assertIsNone(got, err)

    def test_oposiciones_solr_finds_0(self):
        a = ns(limit=None, incluir_cerradas=True, dias_restantes=None)
        got, err = classed(oposiciones.sweep, (a, "2026-12-12"), build_fq=lambda a: "q", solr=self.solr(0),
                           warn_province_traps=lambda a: None)
        self.assertIsNone(got, err)

    def jt(self, stated):
        return classed(jobandtalent.cmd_list, (ns(country=None, limit=None),), fronts=lambda: ["es", "fr"],
                       walk=lambda cc, rows, seen: (stated, 0, 0))

    def test_jobandtalent_every_front_states_0(self):
        got, err = self.jt(0)
        self.assertIsNone(got, err)

    def test_jobandtalent_a_front_without_a_count_is_no_witness(self):
        self.assertEqual(self.jt(None)[0], "structure_changed")


class NoCountNoWitness(unittest.TestCase):

    def test_gech_a_filtered_page_without_an_article(self):
        a = ns(type="cdi", taux_max=None, classe_min=None, departement=None, limit=None, no_rss_check=True)
        got, err = classed(gech.cmd_list, (a,), CONTRACT={"cdi": "1"},
                           get=lambda url: (200, '<form class="gech-offres-emploi-filters"></form>'))
        self.assertEqual(got, "structure_changed", err)
        self.assertNotIn("real zero", err)


if __name__ == "__main__":
    unittest.main()
