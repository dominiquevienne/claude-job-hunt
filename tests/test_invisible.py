"""`_invisible.visible` (#2824): characters that print as nothing leave an emitted title. No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import importlib.util
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

from _invisible import visible  # noqa: E402

# The form served by CaribbeanJobs.com for advert 243382 (#2821, 2026-12-23): U+200B between every pair of letters.
SPECIMEN = "\u200b".join("Accountant")


class Visible(unittest.TestCase):
    def test_the_specimen_reads_as_the_word_it_prints(self):
        self.assertEqual(len(SPECIMEN), 19)
        self.assertEqual(visible(SPECIMEN), "Accountant")

    def test_the_three_always_go_and_a_no_break_space_stays(self):
        self.assertEqual(visible("\ufeffHead\u2060 Butler\u00a0Lead\u200b"), "Head Butler\u00a0Lead")

    def test_joiners_go_between_latin_letters_only_unless_asked(self):
        persian = "\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645"   # a half-space that is spelling
        family = "\U0001F468\u200d\U0001F469\u200d\U0001F467"           # an emoji built with joiners
        self.assertEqual(visible(persian), persian)
        self.assertEqual(visible(family), family)
        self.assertEqual(visible("Ca\u200cshier\u200d Clerk"), "Cashier\u200d Clerk")
        self.assertEqual(visible("\u0410\u200c\u0411\u200d", joiners=True), "\u0410\u0411")
        self.assertIsNone(visible(None))

    def test_caribbeanjobs_emits_the_specimen_as_the_word(self):
        spec = importlib.util.spec_from_file_location("_t2824_cj", os.path.join(SCRIPTS, "caribbeanjobs.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.text("<b>" + SPECIMEN + "</b>"), "Accountant")


if __name__ == "__main__":
    unittest.main()
