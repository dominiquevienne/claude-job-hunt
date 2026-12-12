"""#2366, third PR: a zero said with its witness is not a failure; a zero the board did not state stays one."""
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
import dme_lk  # noqa: E402
import govsi  # noqa: E402
import pacificislandjobs  # noqa: E402
import psc_zw  # noqa: E402
import topjobs  # noqa: E402


def classed(fn, ns, kw=None, **stubs):
    """What the launcher makes of the adapter's own run, on a stubbed transport."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    patched = mock.patch.multiple(fn.__module__, **stubs) if stubs else contextlib.nullcontext()
    with patched, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(argparse.Namespace(**ns), **(kw or {}))
        except SystemExit as e:
            code = e.code or 0
    return checked_run.verdict(code, out.getvalue(), err.getvalue(), {}, True)[0], err.getvalue()


class AZeroWithItsWitness(unittest.TestCase):

    def test_pacificislandjobs_an_empty_list_from_the_api(self):
        got, err = classed(pacificislandjobs.cmd_list, {"limit": None}, fetch=lambda: [])
        self.assertIsNone(got, err)

    def test_pacificislandjobs_items_without_an_id_are_no_witness(self):
        self.assertEqual(classed(pacificislandjobs.cmd_list, {"limit": None}, fetch=lambda: [{}])[0], "structure_changed")

    def psc(self, page):
        return classed(psc_zw.cmd_list, {"limit": None, "max_age": 60}, kw={"get": lambda url: (200, page)})

    def test_psc_zw_the_list_states_0(self):
        self.assertIsNone(self.psc("<p>Showing 0 - 0 of 0</p>")[0])

    def test_psc_zw_the_page_says_no_vacancies(self):
        self.assertIsNone(self.psc("<p>No vacancies at the moment.</p>")[0])

    def govsi(self, statuses):
        rows = "".join(f'<tr><td class="td-title" data-key="Naziv"><div class="cell"><a href="/zbirke/delovna-mesta/v{i}/">V{i}</a></div></td>'
                       f'<td class="x" data-key="Status"><div class="cell">{s}</div></td></tr>' for i, s in enumerate(statuses))
        return classed(govsi.cmd_list, {"limit": None, "max_pages": 1}, get=lambda url: (200, f"<table>{rows}</table>"))

    def test_govsi_every_row_read_carries_another_status(self):
        got, err = self.govsi(["Zaključeno", "Zaključeno"])
        self.assertIsNone(got, err)

    def test_govsi_no_row_read_is_no_witness(self):
        got, err = self.govsi([])
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)


class AZeroWithoutAWitness(unittest.TestCase):

    def test_dme_lk_an_empty_table_states_no_total(self):
        got, err = classed(dme_lk.cmd_list, {"limit": None}, post=lambda url, form: (200, "<table></table>"))
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)

    def test_topjobs_a_job_link_without_a_row(self):
        got, err = classed(topjobs.cmd_list, {"limit": None}, get=lambda url: (200, '<a class="job-link"></a>'))
        self.assertEqual(got, "structure_changed", err)
        self.assertIn("no witness", err)
        self.assertNotIn("not a failure", err)


if __name__ == "__main__":
    unittest.main()
