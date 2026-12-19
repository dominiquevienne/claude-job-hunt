"""#2472 — `checked_run.py browser --list-only`: a recipe that reads the list and never an advert page.

108.jobs shows a view counter on each advert page, and Bossjob's view call counts too: their recipes
read the list only. Held to the advert contract (title, url, BODY), every such sweep came out
`partial_degradation` on an empty body, a false degradation. In list-only mode the contract is held
on the first CARD, and the run says that no advert page was read.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _contract  # noqa: E402
import checked_run  # noqa: E402

CARD = "108-jobs"


class ListOnly(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.log = os.path.join(self.tmp, "board-health", "runs.jsonl")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _b(self, **kw):
        err = io.StringIO()
        args = dict(listed=168, title="Planner", url="https://108.jobs/job_detail/6b23873ce1582401e4b2e6f5",
                    witness=174, list_only=True)
        args.update(kw)
        rc = checked_run.browser(CARD, log=self.log, err=err, **args)
        log = checked_run.entries(self.log)
        return rc, (log[-1] if log else None), err.getvalue()

    def test_a_list_with_its_first_card_read_holds_and_says_no_advert_page_was_read(self):
        rc, e, err = self._b()
        self.assertEqual((rc, e["class"], e["verified"], e["list_only"]), (0, None, True, True))
        self.assertIn(f"CONTRACT {CARD}.browser: held", err)
        self.assertIn("list only, no advert page read", err)
        self.assertNotIn("body", err)

    def test_a_list_with_no_card_does_not_hold(self):
        rc, e, err = self._b(listed=0, title="", url="")
        self.assertEqual((e["class"], rc, e["verified"]), ("structure_changed", _contract.code("structure_changed"), False))
        self.assertIn("list only, no advert page read", err)

    def test_a_first_card_without_its_address_or_its_title_does_not_hold(self):
        for kw in (dict(url=""), dict(title="")):
            with self.subTest(**kw):
                rc, e, _ = self._b(**kw)
                self.assertEqual((e["class"], rc), ("partial_degradation", _contract.code("partial_degradation")))

    def test_without_list_only_a_run_without_a_body_is_still_class_15(self):
        rc, e, err = self._b(list_only=False)
        self.assertEqual((e["class"], rc), ("partial_degradation", 15))
        self.assertNotIn("list_only", e)
        self.assertIn("body 0 characters", err)

    def test_a_body_passed_with_list_only_is_our_defect_and_logs_nothing(self):
        rc, e, err = self._b(text_chars=80)
        self.assertEqual((rc, e), (_contract.code("own_defect"), None))
        self.assertIn("own_defect", err)

    def test_the_command_line_takes_list_only(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = checked_run.main(["--log", self.log, "browser", CARD, "--listed", "3", "--title", "Planner",
                                   "--url", "https://108.jobs/job_detail/x", "--list-only"])
        self.assertEqual(rc, 0)
        self.assertIn("list only, no advert page read", err.getvalue())


class TheRecipesUseIt(unittest.TestCase):
    """The two list-only recipes call the check in that mode, and pass no body."""

    def _step(self, card):
        with open(os.path.join(ROOT, "shared", "boards", card + ".md"), encoding="utf-8") as fh:
            src = fh.read()
        lines = [x for x in re.findall(r"`checked_run\.py browser " + re.escape(card) + r" ([^`]*)`", src)
                 if "--antibot" not in x]                     # the challenge's own line is not a sweep
        self.assertTrue(lines, f"{card}.md names no `checked_run.py browser {card} …` step")
        return lines

    def test_108_jobs_and_bossjob_check_their_list_in_list_only_mode_without_a_body(self):
        for card in ("108-jobs", "bossjob-ph"):
            with self.subTest(card=card):
                for line in self._step(card):
                    self.assertIn("--list-only", line)
                    self.assertNotIn("--text-chars", line)


if __name__ == "__main__":
    unittest.main()
