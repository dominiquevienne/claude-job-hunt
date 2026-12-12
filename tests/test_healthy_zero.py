"""A sweep that reads its list and finds nothing open is not a broken adapter (#2166). A silent zero still is."""
import _offline  # noqa: F401 — first: no test leaves the machine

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
        code, entry, err = self.run_child("[x] 8 closed. 0 open today among the 8 read.")
        self.assertEqual((code, entry["class"], entry["verified"], entry["records"]), (0, None, False, 0))
        self.assertIn("nothing open", err)
        self.assertNotIn("not a sweep", err)

    def test_a_silent_zero_is_still_a_changed_structure(self):
        code, entry, _err = self.run_child("[x] 0 emitted")
        self.assertEqual(entry["class"], "structure_changed")
        self.assertNotEqual(code, 0)

    def test_the_words_without_an_advert_read_are_still_a_failure(self):
        for said in ("[x] 0 open today", "[x] **0 open today** (the board's state, not a failure)",
                     "[x] 0 open today among the 0 read.", "[x] 10 open today among the 12 read."):
            with self.subTest(said):
                _c, entry, _e = self.run_child(said)
                self.assertEqual(entry["class"], "structure_changed")

    def test_the_sentence_of_the_shared_layer_is_the_one_read(self):
        import _open
        o = _open.Open("2026-12-10")
        o.keep("2026-01-01")
        _c, entry, _e = self.run_child(o.said())
        self.assertIsNone(entry["class"])

    def test_the_words_excuse_neither_a_failing_exit_nor_records_without_their_fields(self):
        _c, entry, _e = self.run_child("ERROR: 0 open today among the 3 read.", code=6)
        self.assertEqual(entry["class"], "structure_changed")
        _c, entry, _e = self.run_child("[x] 0 open today among the 3 read.", printed='{"url": "u"}')
        self.assertIsNotNone(entry["class"])



class AZeroWithItsWitness(unittest.TestCase):
    """#2346: three adapters that said a real zero in their own words were classed `structure_changed`.

    Each adapter runs here on a stubbed transport, and its own stderr goes to `verdict()`."""

    def said(self, module, command, args, **stubs):
        from argparse import Namespace
        from contextlib import redirect_stderr
        from unittest import mock
        err = io.StringIO()
        with mock.patch.multiple(module, **stubs), redirect_stderr(err):
            command(Namespace(**args))
        return err.getvalue()

    def assert_zero(self, stderr, witnessed):
        got = checked_run.verdict(0, "", stderr, {}, True)[0]
        self.assertEqual(got, None if witnessed else "structure_changed", stderr)

    def test_freework_read_adverts_and_its_filters_kept_none(self):
        import freework
        args = dict(search="x", contract=None, pages=5, remote=True, locality=None, posted_within_days=0,
                    with_description=False)
        rows = [{"remoteMode": "none"} for _ in range(11)]
        self.assert_zero(self.said(freework, freework.cmd_list, args, sweep=lambda *_: rows), True)
        self.assert_zero(self.said(freework, freework.cmd_list, args, sweep=lambda *_: []), False)

    def test_michaelpage_404_on_the_search_and_200_on_the_bare_list(self):
        import michaelpage
        args = dict(domain="www.michaelpage.ch", search="zzz", location=None, pages=1, with_description=False)
        answers = {"https://www.michaelpage.ch/jobs?search=zzz": (404, ""), "https://www.michaelpage.ch/jobs": (200, "")}
        self.assert_zero(self.said(michaelpage, michaelpage.cmd_list, args, fetch=answers.__getitem__), True)

    def test_jobroom_the_api_counts_zero_and_sends_no_advert(self):
        import jobroom
        args = dict(canton=["VD"], lat=None, lon=None, radius=None, keywords="zzz", company=None, online_since=None,
                    permanent=None, workload_min=None, workload_max=None, size=50, page=0, pages=1, sort="date_desc")
        self.assert_zero(self.said(jobroom, jobroom.cmd_search, args, call=lambda *_: ("0", [])), True)
        # A count the API did not send is no witness: an empty page alone is still a failure.
        self.assert_zero(self.said(jobroom, jobroom.cmd_search, args, call=lambda *_: (None, [])), False)

    def test_a_zero_without_its_witness_stays_a_failure(self):
        for said in ("[free-work] 0 of 11 postings kept (5 page(s) requested, 30/page)",
                     "[job-room] 0 ads match\n[job-room] 0 cards returned",
                     "[x] 0 kept among the 0 read: the search's own filters set every one aside, a real zero.",
                     "[x] the board itself states 0 for this search: a real zero, not a failure.",
                     "[x] a real zero, not a failure."):
            with self.subTest(said):
                self.assert_zero(said, False)

    def test_the_witness_excuses_no_record_without_its_fields(self):
        import _open
        got = checked_run.verdict(0, '{"url": "u"}', _open.kept_zero(3), {"fields": ("title",)}, True)[0]
        self.assertIsNotNone(got)


if __name__ == "__main__":
    unittest.main()
