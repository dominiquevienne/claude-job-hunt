"""#2872: `ats` ran with a command it does not have, and the log said «own_defect» with no word on why.

`SKILL.md` wrote every sweep as `<script>.py search …`; `ats.py` sweeps with `list` and has no
`search`, so argparse exits 2. No test here makes a request: argparse refuses before any network.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import io
import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import checked_run  # noqa: E402

ATS = os.path.join(SCRIPTS, "ats.py")


def run(args):
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "runs.jsonl")
        out, err = io.StringIO(), io.StringIO()
        rc = checked_run.run(ATS, args, log=log, out=out, err=err)
        with open(log, encoding="utf-8") as fh:
            entry = json.loads(fh.read().splitlines()[-1])
    return rc, err.getvalue(), entry


class TheSweepTemplateNamesNoCommand(unittest.TestCase):
    def test_skill_md_does_not_write_search_for_every_adapter(self):
        with open(os.path.join(ROOT, "skills", "job-scan", "SKILL.md"), encoding="utf-8") as fh:
            text = fh.read()
        calls = re.findall(r'checked_run\.py" run "\$S/<script>\.py" (\S+)', text)
        self.assertTrue(calls, "the template line is gone: this test no longer sees it")
        self.assertNotIn("search", calls)


class ACommandTheAdapterLacksIsNamed(unittest.TestCase):
    def test_ats_search_names_list_as_the_sweep(self):
        rc, err, entry = run(["search", "--provider", "greenhouse", "--tenant", "x"])
        self.assertEqual(entry["child_exit"], 2, err)
        self.assertEqual(entry["class"], "own_defect", err)
        self.assertIn("USAGE ats: `search` is not a command of this adapter; its sweep is `list`", err)
        self.assertIn("its sweep is `list`", entry["usage"])

    def test_a_missing_argument_on_a_real_command_is_not_called_a_wrong_command(self):
        rc, err, entry = run(["list", "--tenant", "x"])
        self.assertEqual(entry["child_exit"], 2, err)
        self.assertNotIn("USAGE", err)
        self.assertNotIn("usage", entry)

    def test_a_value_refused_by_a_choice_is_not_called_a_wrong_command(self):
        rc, err, entry = run(["list", "--provider", "personio", "--tenant", "x"])
        self.assertIn("invalid choice: 'personio'", err)
        self.assertNotIn("USAGE", err)



class AFailedRunKeepsItsLastWord(unittest.TestCase):
    def test_the_log_names_the_missing_argument(self):
        rc, err, entry = run(["list", "--tenant", "x"])
        self.assertIn("the following arguments are required: --provider", entry["stderr_last"])

    def test_a_long_line_is_cut_and_a_silent_child_records_nothing(self):
        self.assertEqual(len(checked_run.last_words("x" * 1000)), 240)
        self.assertTrue(checked_run.last_words("x" * 1000).endswith("…"))
        self.assertEqual(checked_run.last_words("first\nlast\n\n"), "last")
        self.assertIsNone(checked_run.last_words(" \n"))


if __name__ == "__main__":
    unittest.main()
