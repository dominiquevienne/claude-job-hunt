"""A sweep that reads its list and finds nothing open is not a broken adapter (#2166). A silent zero still is."""
import io
import os
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import checked_run  # noqa: E402


class AZeroThatIsSaidIsNotAFailure(unittest.TestCase):

    def run_child(self, says, code=0, printed=""):
        with tempfile.TemporaryDirectory() as d:
            script = os.path.join(d, "fakeboard.py")
            with open(script, "w", encoding="utf-8") as fh:
                fh.write(textwrap.dedent(f"""\
                    import sys
                    RUN_CONTRACT = {{"fields": ("title",), "sweep": ("list",)}}
                    sys.stdout.write({printed!r})
                    sys.stderr.write({says!r})
                    sys.exit({code})
                    """))
            log, err = os.path.join(d, "runs.jsonl"), io.StringIO()
            got = checked_run.run(script, ["list"], log=log, out=io.StringIO(), err=err)
            (entry,) = checked_run.entries(log)
            return got, entry, err.getvalue()

    def test_a_said_zero_is_neither_a_failure_nor_a_verified_run(self):
        code, entry, err = self.run_child("[x] **0 open today** (the board's state, not a failure): 8 closed")
        self.assertEqual((code, entry["class"], entry["verified"], entry["records"]), (0, None, False, 0))
        self.assertIn("nothing open", err)
        self.assertNotIn("not a sweep", err)

    def test_a_silent_zero_is_still_a_changed_structure(self):
        code, entry, _err = self.run_child("[x] 0 emitted")
        self.assertEqual(entry["class"], "structure_changed")
        self.assertNotEqual(code, 0)

    def test_the_words_excuse_neither_a_failing_exit_nor_records_without_their_fields(self):
        _c, entry, _e = self.run_child("ERROR: 0 open today", code=6)
        self.assertEqual(entry["class"], "structure_changed")
        _c, entry, _e = self.run_child("[x] 0 open today", printed='{"url": "u"}')
        self.assertIsNotNone(entry["class"])


if __name__ == "__main__":
    unittest.main()
