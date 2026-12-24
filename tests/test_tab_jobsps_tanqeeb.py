"""Q94 (owner, 2026-12-24): Jobs.ps and Tanqeeb read in the pilote's tab at the owner's request.

Jobs.ps: terms read, no clause on automation, ON. Tanqeeb: § 5 refuses automated collection, OFF until the user writes
`terms_acknowledged: true`; only paths without «?» (its rules refuse them). No request is made here.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import io
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
BOARDS = os.path.join(ROOT, "shared", "boards")
sys.path.insert(0, SCRIPTS)
import _cards  # noqa: E402
import _refusal  # noqa: E402
import checked_run  # noqa: E402


def card(name):
    with open(os.path.join(BOARDS, name + ".md"), encoding="utf-8") as fh:
        return fh.read()


class JobsPsAndTanqeebInATab(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)
        _refusal.board_value = lambda board, key: (None, f"no boards.{board}.{key} in /w/config.yml")

    def tab(self, name):
        with tempfile.TemporaryDirectory() as d:
            err = io.StringIO()
            return checked_run.tab(name, log=os.path.join(d, "r.jsonl"), err=err), err.getvalue()

    def test_jobs_ps_terms_were_read_and_it_is_on(self):
        d = _cards.declarations(card("jobs-ps"))
        self.assertEqual(d.get("terms-read"), "no-clause · https://www.jobs.ps/terms-of-use · 2026-12-24")
        self.assertEqual(d.get("route"), "browser · 20 · 2026-12-24")
        self.assertEqual(self.tab("jobs-ps")[0], 0)
        flat = re.sub(r"\s+", " ", card("jobs-ps"))
        self.assertIn("switched off by default the same day", flat)      # the reversal clause
        self.assertIn("`/rss` 403", flat)

    def test_tanqeeb_is_off_without_the_users_line_and_names_its_clause(self):
        d = _cards.declarations(card("tanqeeb"))
        self.assertTrue(d.get("terms-read", "").startswith("forbids-automation · https://palestine.tanqeeb.com/"))
        self.assertEqual(d.get("countries"), "PS")
        rc, err = self.tab("tanqeeb")
        self.assertEqual(rc, 9, err)
        self.assertIn("boards.tanqeeb.terms_acknowledged: true", err)

    def test_tanqeebs_procedure_reads_only_paths_without_a_query_and_keeps_no_person(self):
        src = card("tanqeeb")
        proc = src[src.index("## The procedure a session follows"):]
        for path in re.findall(r"`(/ar/[^`]*)`", proc):
            self.assertNotIn("?", path)
        self.assertIn("/ar/jobs/search/page/P", proc)
        self.assertIn("nothing more about a person is kept", re.sub(r"\s+", " ", proc))
        self.assertRegex(re.sub(r"\s+", " ", proc), r"lifts by itself is waited out")


if __name__ == "__main__":
    unittest.main()
