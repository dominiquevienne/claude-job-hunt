"""#2941: Mali Baara (Mali), read in a tab from the pilot's reading of 2026-12-31.

Terms none-found after search (owner, Q96), so on by default. No request is made here and no tab is opened.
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
import checked_run  # noqa: E402


def card():
    with open(os.path.join(BOARDS, "malibaara.md"), encoding="utf-8") as fh:
        return fh.read()


class MaliBaaraIsReadInATab(unittest.TestCase):
    def test_it_routes_by_browser_with_the_count_stated_on_2026_12_31_and_no_script(self):
        d = _cards.declarations(card())
        self.assertEqual(d.get("route"), "browser · 37 · 2026-12-31")
        self.assertEqual(d.get("script"), "none")
        self.assertEqual(d.get("countries"), "ML")
        self.assertTrue(d.get("terms-read", "").startswith("none-found"))

    def test_the_tab_may_be_opened_without_the_users_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            self.assertEqual(checked_run.tab("malibaara", log=os.path.join(tmp, "runs.jsonl"), err=err), 0, err.getvalue())
            self.assertIn("may be opened", err.getvalue())

    def test_the_card_sets_trainings_apart_and_reads_both_dates(self):
        flat = re.sub(r"\s+", " ", card())
        self.assertIn("**Trainings are not offers.**", flat)
        self.assertIn("«n offers, k trainings set aside, of N stated»", flat)
        self.assertIn("`closes` from «Date Limite»", flat)
        self.assertIn("«Affichage de N offres d'emploi» (the witness)", flat)


if __name__ == "__main__":
    unittest.main()
