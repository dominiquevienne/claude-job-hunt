"""Q94 (owner, 2026-12-24): four AfricaWork boards read in a tab, off by default, a self-lifting check waited out (Q75).

nigerjob, ghanajob, emploi-ma and emploiburkina share one template and one procedure (`ghanajob.md`'s six steps).
Each publisher refuses robots in writing, so `checked_run.py tab <board>` answers off until the user writes
`terms_acknowledged: true`. No request is made here and no tab is opened.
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

FOUR = {"nigerjob": ("/recherche-jobs-niger", 71), "ghanajob": ("/job-vacancies-search-ghana", 257),
        "emploi-ma": ("/recherche-jobs-maroc", 803), "emploiburkina": ("/recherche-jobs-burkina-faso", 93)}


def card(name):
    with open(os.path.join(BOARDS, name + ".md"), encoding="utf-8") as fh:
        return fh.read()


class FourAfricaWorkBoardsReadInATab(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)

    def key(self, value):
        _refusal.board_value = lambda board, key: (value, f"{'' if value else 'no '}boards.{board}.{key} in /w/config.yml")

    def test_each_routes_by_browser_with_the_count_read_on_2026_12_24_and_no_script(self):
        for name, (path, stated) in FOUR.items():
            with self.subTest(name):
                src = card(name)
                d = _cards.declarations(src)
                self.assertEqual(d.get("route"), f"browser · {stated} · 2026-12-24")
                self.assertEqual(d.get("script"), "none")
                self.assertTrue(d.get("terms-read", "").startswith("forbids-automation"))
                self.assertIn(path, src)

    def test_each_procedure_waits_out_a_check_that_lifts_by_itself_and_stops_at_one_that_asks_a_click(self):
        for name in FOUR:
            with self.subTest(name):
                flat = re.sub(r"\s+", " ", card(name))
                self.assertRegex(flat, r"lifts by itself[^.]*(waited out|wait it out)")
                self.assertRegex(flat, r"(asks for a click|asks for a click, a CAPTCHA)[^.]*stop")

    def test_without_the_users_line_the_tab_is_off_with_the_clause_and_with_it_it_opens(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "runs.jsonl")
            for name in FOUR:
                with self.subTest(name):
                    self.key(None)
                    err = io.StringIO()
                    self.assertEqual(checked_run.tab(name, log=log, err=err), 9, err.getvalue())
                    self.assertIn(f"boards.{name}.terms_acknowledged: true", err.getvalue())
                    self.key("true")
                    err = io.StringIO()
                    self.assertEqual(checked_run.tab(name, log=log, err=err), 0, err.getvalue())

    def test_nigerjob_reports_the_lists_count_and_never_the_cv_profiles(self):
        flat = re.sub(r"\s+", " ", card("nigerjob"))
        self.assertIn("«1348 postes ouverts» is the network's, not Niger's: never report it", flat)
        self.assertIn("Never read or emit the «Derniers profils sur la CVthèque»", flat)
        self.assertIn("/offre-emploi-niger/<slug>-<id>", flat)


if __name__ == "__main__":
    unittest.main()
