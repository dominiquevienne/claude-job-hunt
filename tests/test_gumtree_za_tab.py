"""#2914: Gumtree South Africa's «Jobs» section, read in a tab from the pilot's reading of 2026-12-31.

On by default under the owner's Q52: the terms refuse «data mining robots», but `robots.txt` writes a group that names
`Claude-User` and opens `/jobs`. No request is made here and no tab is opened.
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
    with open(os.path.join(BOARDS, "gumtree-za.md"), encoding="utf-8") as fh:
        return fh.read()


class GumtreeZaIsReadInATab(unittest.TestCase):
    def test_it_routes_by_browser_with_the_count_stated_on_2026_12_31_and_no_script(self):
        d = _cards.declarations(card())
        self.assertEqual(d.get("route"), "browser · 6153 · 2026-12-31")
        self.assertEqual(d.get("script"), "none")
        self.assertEqual(d.get("countries"), "ZA")
        self.assertTrue(d.get("terms-read", "").startswith("permitted-in-writing"))

    def test_the_tab_may_be_opened_without_the_users_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            self.assertEqual(checked_run.tab("gumtree-za", log=os.path.join(tmp, "runs.jsonl"), err=err), 0, err.getvalue())
            self.assertIn("may be opened", err.getvalue())

    def test_the_card_keeps_the_reversal_the_seekers_and_the_featured_trap(self):
        flat = re.sub(r"\s+", " ", card())
        self.assertIn("If the group naming `Claude-User` disappears, or closes `/jobs`, the terms apply again", flat)
        self.assertIn("«Job Seekers» category, which this route never reads", flat)
        self.assertIn("de-duplicate by id", flat)
        self.assertIn("«Showing 1 to 25 of N results» (the witness)", flat)


if __name__ == "__main__":
    unittest.main()
