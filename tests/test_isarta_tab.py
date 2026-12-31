"""#2907: Isarta (Canada, Québec), read in a tab from the pilot's reading of 2026-12-31.

Terms no-clause: the only robot ban is conditioned on harm to the site. No request is made here and no tab is opened.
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
    with open(os.path.join(BOARDS, "isarta.md"), encoding="utf-8") as fh:
        return fh.read()


class IsartaIsReadInATab(unittest.TestCase):
    def test_it_routes_by_browser_with_the_cards_read_on_2026_12_31_and_no_script(self):
        d = _cards.declarations(card())
        self.assertEqual(d.get("route"), "browser · 100 · 2026-12-31")
        self.assertEqual(d.get("script"), "none")
        self.assertEqual(d.get("countries"), "CA")
        self.assertTrue(d.get("terms-read", "").startswith("no-clause"))
        self.assertTrue(d.get("witness", "").startswith("none stated"))

    def test_the_tab_may_be_opened_without_the_users_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            self.assertEqual(checked_run.tab("isarta", log=os.path.join(tmp, "runs.jsonl"), err=err), 0, err.getvalue())
            self.assertIn("may be opened", err.getvalue())

    def test_the_card_keeps_the_update_apart_and_composes_no_address(self):
        flat = re.sub(r"\s+", " ", card())
        self.assertIn("**«Actualisée :» is an update, not a publication**", flat)
        self.assertIn("**no parameter is changed or added by us**", flat)
        self.assertIn("Never the address it redirects to, and never an address whose `login=` the rules refuse", flat)


if __name__ == "__main__":
    unittest.main()
