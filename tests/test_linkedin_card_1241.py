"""The LinkedIn card says what the pass of 2026-12-18 settled (#1241).

Measured in the owner's signed-in session, no request from this repository:
a description is read with no click, by `currentJobId` (13/13, 5/5 wide, 5/5
narrow) and by `/jobs/view/<ID>/` (both widths); a window the owner hid still
reported itself visible; `/jobs/search-results/` opened directly answers
`/404/`; one logout at ~5 s between two ads, none on 5 reads at ~18 s. The
card's constraint table is what a run follows, so it must not carry the old
readings as rules.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import io
import os
import re
import unittest

CARD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shared", "boards", "linkedin.md")


def table(text):
    i = text.index("## The constraint table")
    j = text.index("\n## ", i + 5)
    return text[i:j]


class TheLinkedInCardFollowsThePassOfTheEighteenth(unittest.TestCase):

    def setUp(self):
        with io.open(CARD, encoding="utf-8") as fh:
            self.text = fh.read()
        self.table = table(self.text)

    def test_the_click_is_no_longer_the_rule_and_stays_the_cards_fallback(self):
        self.assertIn("**No click is needed to read a description**", self.table)
        self.assertNotIn("only loads on a **real** mouse click", self.table)
        self.assertIn("The real click stays the **fallback** of the card layout only", self.table)

    def test_jobs_view_no_longer_renders_nothing(self):
        self.assertIn("`/jobs/view/<ID>/` carries it too", self.table)
        self.assertNotRegex(self.table, r"/jobs/view/<id>/` standalone rendered nothing either")

    def test_document_hidden_is_requalified_not_a_signal(self):
        self.assertIn("`document.hidden` **does not say whether the user sees the window**", self.table)
        self.assertNotIn("The automated tab is **usually** `document.hidden === true`", self.table)

    def test_search_results_is_never_the_entry(self):
        self.assertIn("`/jobs/search-results/?…` **opened directly** answers `/404/`", self.table)

    def test_the_cadence_is_a_dated_fact_of_one_and_claims_no_cause(self):
        i = self.text.index("## Pace")
        pace = self.text[i:self.text.index("\n## ", i + 5)]
        self.assertIn("denominator 1", pace)
        self.assertIn("no cause is claimed", pace)
        self.assertIn("**Leave about 20 s between two ads**", pace)
        self.assertRegex(pace, r"(?s)about \*\*5 s\*\*.*?\*\*18 s\*\*")


if __name__ == "__main__":
    unittest.main()
