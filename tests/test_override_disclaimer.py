"""A written refusal crossed under the user's own key is said in the scan REPORT — owner, 2026-12-10 (Q39).

«Le plugin doit offrir à l'utilisateur la possibilité de passer outre mais doit lui afficher un
disclaimer.» The chain under test is the common one, for every board: `_robots.allowed()` names the
site, the rule, the date the rules were read and whose address may be blocked; `checked_run.py` keeps
that line in the runs log; its `disclaimers` command prints it; `job-scan` pastes it. Nothing here
touches the network: the rules are given, and the adapters are small scripts in a temporary folder.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _override  # noqa: E402
import _robots  # noqa: E402
import checked_run  # noqa: E402

READ_AT = "2026-12-09T05:00:00Z"
KEY_ON = "boards.refusing.override_robots: true in /w/config.yml"


class _Rules(unittest.TestCase):
    """`host` refuses `/api/` and `/private/` to everybody, in a file read at `READ_AT`."""

    BODY = "User-agent: *\nDisallow: /api/\nDisallow: /private/\n"

    def setUp(self):
        self.saved = (_robots._fetch, _override.enabled, sys.argv[:])
        self.addCleanup(self._restore)
        self.key = True
        _robots._fetch = lambda host: {"state": "read", "body": self.BODY, "final": host, "status": 200,
                                       "bytes": len(self.BODY), "attempts": 1, "read_at": READ_AT}
        _override.enabled = lambda board: (self.key, KEY_ON if self.key else f"no {KEY_ON}")
        sys.argv = ["refusing.py"]
        self._clear()

    def _clear(self):
        _robots._BANNERED.clear()
        for k in [k for k in _robots._CACHE if "refusing.example" in str(k)]:
            del _robots._CACHE[k]
        for k in [k for k in _robots._ALIAS if "refusing.example" in str(k)]:
            del _robots._ALIAS[k]

    def _restore(self):
        _robots._fetch, _override.enabled, sys.argv[:] = self.saved
        self._clear()

    def ask(self, *paths):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            got = [_robots.allowed("refusing.example", p) for p in paths]
        return got, err.getvalue()


class TheBannerNamesTheRuleItsDateAndWhoseAddress(_Rules):
    def test_site_rule_date_key_and_address_are_all_in_one_line(self):
        (a,), err = self.ask("/api/jobs")
        self.assertIs(a["allowed"], True)
        self.assertEqual(err.count("\n"), 1, "one line: `checked_run.py` reads the banner by line")
        for needed in ("refusing.example", "'/api/'", f"rules read {READ_AT}", KEY_ON,
                       "the address that gets blocked is yours"):
            self.assertIn(needed, err)

    def test_a_host_closed_whole_is_dated_too(self):
        self.BODY = "User-agent: *\nDisallow: /\n"
        (a,), err = self.ask("/v1/jobs")
        self.assertEqual((a["allowed"], a["overrode"]), (True, "/"))
        self.assertIn(f"rules read {READ_AT}", err)

    def test_two_rules_of_one_host_are_two_sentences_and_one_rule_is_one(self):
        _got, err = self.ask("/api/a", "/api/b", "/private/c")
        self.assertEqual(err.count(_robots.CROSSED_MARK), 2, err)
        self.assertIn("'/private/'", err)

    def test_without_the_key_nothing_is_crossed_and_the_key_is_named(self):
        self.key = False
        (a,), err = self.ask("/api/jobs")
        self.assertIs(a["allowed"], False)
        self.assertEqual(err, "")
        self.assertIn("boards.refusing.override_robots", a["override_available"])

    def test_an_unknown_date_is_said_unknown(self):
        real = _robots._fetch
        _robots._fetch = lambda host: {k: v for k, v in real(host).items() if k != "read_at"}
        _got, err = self.ask("/api/jobs")
        self.assertIn("the date the rules were read is unknown", err)


class TheRunKeepsItAndTheReportPrintsIt(unittest.TestCase):
    LINE = f"[fake] {_robots.CROSSED_MARK} — x.example disallows '/api/' to this agent (rules read {READ_AT})"
    HEAD = 'import sys, json\nRUN_CONTRACT = {"fields": ("title", "url")}\n'
    REC = 'print(json.dumps({"title": "Dev", "url": "https://x/1"}))\n'

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.log = os.path.join(self.tmp, "board-health", "runs.jsonl")

    def run_child(self, body, name="fake", day=10):
        import datetime
        path = os.path.join(self.tmp, name + ".py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.HEAD + body)
        err = io.StringIO()
        rc = checked_run.run(path, ["search"], log=self.log, out=io.StringIO(), err=err,
                             now=datetime.datetime(2026, 12, day, 6, 0, tzinfo=datetime.timezone.utc))
        return rc, err.getvalue()

    def say(self, line=None):
        return f"print({(line or self.LINE)!r}, file=sys.stderr)\n"

    def report(self, since="2026-12-10T00:00:00Z"):
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, "checked_run.py"), "--log", self.log,
                               "disclaimers", "--since", since], capture_output=True, encoding="utf-8",
                              env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def test_the_sentence_of_the_run_is_in_the_report_word_for_word(self):
        rc, err = self.run_child(self.say().replace("—", "\\u2014") + self.REC)
        self.assertEqual(rc, 0, err)
        self.assertIn("DISCLAIMER fake: this run crossed 1 written refusal(s)", err)
        self.assertTrue(err.splitlines()[-1].startswith("CONTRACT fake: held"), "CONTRACT stays last")
        r = self.report()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("**fake**, run of 2026-12-10T06:00:00Z", r.stdout)
        self.assertIn(self.LINE, r.stdout)
        self.assertIn("blocks you", r.stdout)

    def test_a_run_that_crossed_then_failed_is_in_the_report(self):
        rc, _err = self.run_child(self.say().replace("—", "\\u2014") + "sys.exit(2)\n")
        self.assertNotEqual(rc, 0)
        self.assertIn(self.LINE, self.report().stdout)

    def test_a_run_that_crossed_nothing_says_nothing_and_the_report_says_none(self):
        _rc, err = self.run_child(self.REC)
        self.assertNotIn("DISCLAIMER", err)
        self.assertNotIn("crossed", checked_run.entries(self.log)[-1])
        self.assertIn("No written refusal was crossed", self.report().stdout)

    def test_an_earlier_scan_is_not_this_one_and_a_repeat_is_said_once(self):
        body = self.say().replace("—", "\\u2014") + self.REC
        self.run_child(body, name="old", day=9)
        self.run_child(body)
        self.run_child(body)
        out = self.report().stdout
        self.assertNotIn("**old**", out)
        self.assertEqual(out.count(self.LINE), 1, out)

    def test_no_log_is_unknown_and_never_none(self):
        r = self.report()
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("UNKNOWN", r.stderr)

    def test_an_announcement_without_a_date_says_where_the_date_is(self):
        block = checked_run.disclaimer_block([("ats", f"[bypass] {_robots.CROSSED_MARK} for h/p", "d")], "s")
        self.assertIn("its card has it", block)
        self.assertNotIn("its card has it", checked_run.disclaimer_block([("fake", self.LINE, "d")], "s"))


class NoBoardCanCrossInSilence(unittest.TestCase):
    """The chain holds only if every script that reads the key announces what it crosses."""

    def test_every_script_that_reads_the_key_itself_prints_the_mark(self):
        readers = {}
        for path in glob.glob(os.path.join(SCRIPTS, "*.py")):
            with open(path, encoding="utf-8") as fh:
                src = fh.read()
            if re.search(r"(?m)^\s*(?:import _override$|from _override import enabled)", src) and "enabled" in src:
                readers[os.path.basename(path)] = _robots.CROSSED_MARK in src
        readers.pop("_override.py", None)
        self.assertGreaterEqual(set(readers), {"_robots.py", "ats.py", "hiringcafe.py"})
        self.assertEqual([n for n, marked in sorted(readers.items()) if not marked], [])

    def test_the_scan_report_step_calls_the_command(self):
        with open(os.path.join(ROOT, "skills", "job-scan", "SKILL.md"), encoding="utf-8") as fh:
            text = fh.read()
        report = text[text.index("Then report: how many ads"):text.index("## 7 ")]
        self.assertIn('checked_run.py" disclaimers --since', report)
        self.assertIn("Paste its output whole", report)


if __name__ == "__main__":
    unittest.main()
