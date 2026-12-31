"""#2905: Eluta (Canada), read in a tab from the pilot's reading of 2026-12-31, off by default (Q46).

The terms forbid copying and storing; `checked_run.py tab eluta` answers off until the user writes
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
    with open(os.path.join(BOARDS, "eluta.md"), encoding="utf-8") as fh:
        return fh.read()


class ElutaIsReadInATabOnlyWithTheUsersLine(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, _refusal, "board_value", _refusal.board_value)
        _refusal._said.clear()
        self.addCleanup(_refusal._said.clear)

    def key(self, value):
        _refusal.board_value = lambda board, key: (value, f"{'' if value else 'no '}boards.{board}.{key} in /w/config.yml")

    def test_it_routes_by_browser_with_the_count_stated_on_2026_12_31_and_no_script(self):
        d = _cards.declarations(card())
        self.assertEqual(d.get("route"), "browser · 3663 · 2026-12-31")
        self.assertEqual(d.get("script"), "none")
        self.assertEqual(d.get("countries"), "CA")
        self.assertTrue(d.get("terms-read", "").startswith("forbids-automation"))
        self.assertEqual(d.get("terms"), "forbids-automation · Acceptable Use Policy · 2026-12-31")

    def test_without_the_users_line_the_tab_is_off_with_the_clause_and_with_it_it_opens(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, "runs.jsonl")
            self.key(None)
            err = io.StringIO()
            self.assertEqual(checked_run.tab("eluta", log=log, err=err), 9, err.getvalue())
            self.assertIn("boards.eluta.terms_acknowledged: true", err.getvalue())
            self.key("true")
            err = io.StringIO()
            self.assertEqual(checked_run.tab("eluta", log=log, err=err), 0, err.getvalue())

    def test_the_card_never_uses_the_search_and_composes_no_ad_address(self):
        flat = re.sub(r"\s+", " ", card())
        self.assertIn("**The search box is never used** (`/search/` is refused)", flat)
        self.assertIn("a record keeps the list page as its `url` and the run says so; no ad address is composed", flat)
        self.assertIn("**N is one title's count, not the board's.**", flat)
        self.assertIn("**the address does not change**", flat)
        self.assertIn("**«Apply Now»** in the pane is `href=\"#\"` (a script) and is **never clicked**", flat)


if __name__ == "__main__":
    unittest.main()
