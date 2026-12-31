"""#2927: Job2Mada (Madagascar), read in a tab from the pilot's reading of 2026-12-31, off by default (Q46).

The terms forbid «Scraping automatisé»; `checked_run.py tab job2mada` answers off until the user writes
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


def card():
    with open(os.path.join(BOARDS, "job2mada.md"), encoding="utf-8") as fh:
        return fh.read()


class Job2MadaIsReadInATabOnlyWithTheUsersLine(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)

    def key(self, value):
        _refusal.board_value = lambda board, key: (value, f"{'' if value else 'no '}boards.{board}.{key} in /w/config.yml")

    def test_it_routes_by_browser_with_the_count_displayed_on_2026_12_31_and_no_script(self):
        d = _cards.declarations(card())
        self.assertEqual(d.get("route"), "browser · 100 · 2026-12-31")
        self.assertEqual(d.get("script"), "none")
        self.assertEqual(d.get("countries"), "MG")
        self.assertTrue(d.get("terms-read", "").startswith("forbids-automation"))
        self.assertEqual(d.get("terms"), "forbids-automation · § 6 «Comportements strictement interdits» · 2026-12-31")

    def test_without_the_users_line_the_tab_is_off_with_the_clause_and_with_it_it_opens(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, "runs.jsonl")
            self.key(None)
            err = io.StringIO()
            self.assertEqual(checked_run.tab("job2mada", log=log, err=err), 9, err.getvalue())
            self.assertIn("boards.job2mada.terms_acknowledged: true", err.getvalue())
            self.assertIn("Scraping automatisé", err.getvalue())
            self.key("true")
            err = io.StringIO()
            self.assertEqual(checked_run.tab("job2mada", log=log, err=err), 0, err.getvalue())

    def test_the_displayed_count_is_never_the_total(self):
        flat = re.sub(r"\s+", " ", card())
        self.assertIn("**«100 offres affichées» is what the page displays,** possibly a cap", flat)
        self.assertIn("**«Offres à la Une» repeat** in the list below them: dedupe by id", flat)


if __name__ == "__main__":
    unittest.main()
