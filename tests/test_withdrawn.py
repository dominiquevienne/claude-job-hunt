"""#2273, Q96: a board the owner withdrew is offered nowhere, and its script refuses to run whatever config.yml says.

The owner, 2026-12-24: terms searched for and not found may ship; terms that exist and could not be read are
withdrawn until they are read. No request is made here: each script is run with sockets disabled.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
BOARDS = os.path.join(ROOT, "shared", "boards")
sys.path.insert(0, SCRIPTS)
import _cards  # noqa: E402
import _withdrawn  # noqa: E402
import board_health  # noqa: E402
import checked_run  # noqa: E402

TRANCHE_B = ("raadsojobs", "mabumbe", "sajjil", "jobwebrwanda", "computrabajo")
TRANCHE_C = ("philjobnet",)                      # #2273, 2026-12-26: terms unread twice

# A child that cannot open a socket: any request would raise before leaving the machine.
NO_NET = ("import socket, runpy, sys\n"
          "def _no(*a, **k): raise OSError('NETWORK USED')\n"
          "class _S(socket.socket):\n"
          "    def connect(self, *a, **k): _no()\n"
          "    def connect_ex(self, *a, **k): _no()\n"
          "socket.socket = _S; socket.create_connection = _no; socket.getaddrinfo = _no\n"
          "sys.argv = sys.argv[1:]\n"
          "runpy.run_path(sys.argv[0], run_name='__main__')\n")


def withdrawn_scripts():
    return _withdrawn.scripts(SCRIPTS)


class AWithdrawnScriptRefusesToRun(unittest.TestCase):
    def test_tranche_b_is_withdrawn(self):
        got = {w["board"] for w in withdrawn_scripts().values()}
        self.assertTrue(set(TRANCHE_B) <= got, sorted(set(TRANCHE_B) - got))

    def test_tranche_c_is_withdrawn(self):
        got = {w["board"] for w in withdrawn_scripts().values()}
        self.assertTrue(set(TRANCHE_C) <= got, sorted(set(TRANCHE_C) - got))

    def test_each_exits_9_with_its_line_even_when_the_user_acknowledged_and_overrode(self):
        with tempfile.TemporaryDirectory() as home:
            scripts = withdrawn_scripts()
            with open(os.path.join(home, "config.yml"), "w", encoding="utf-8") as fh:
                fh.write("boards:\n" + "".join(f"  {w['board']}:\n    enabled: true\n    terms_acknowledged: true\n"
                                               f"    override_robots: true\n" for w in scripts.values()))
            for script, w in scripts.items():
                with self.subTest(script):
                    p = subprocess.run([sys.executable, "-c", NO_NET, os.path.join(SCRIPTS, script), "list", "--all"],
                                       capture_output=True, text=True, cwd=SCRIPTS, env={**os.environ, "JOB_HUNT_HOME": home})
                    self.assertEqual(p.returncode, _withdrawn.EXIT_WITHDRAWN, p.stderr)
                    self.assertIn(f"{_withdrawn.LINE} — {w['board']}:", p.stderr)
                    self.assertNotIn("NETWORK USED", p.stderr)

    def test_the_literal_is_complete_and_the_stop_comes_first_in_main(self):
        for script, w in withdrawn_scripts().items():
            with self.subTest(script):
                self.assertEqual(set(_withdrawn.FIELDS) - set(w), set())
                with open(os.path.join(SCRIPTS, script), encoding="utf-8") as fh:
                    src = fh.read()
                m = re.search(r"(?m)^def main\([^)]*\):\n((?:[ \t]*#[^\n]*\n)*)([^\n]*)\n", src)
                self.assertIsNotNone(m, script)
                self.assertIn("_withdrawn.stop(WITHDRAWN)", m.group(2))

    def test_an_incomplete_literal_raises_rather_than_stopping_quietly(self):
        with self.assertRaises(ValueError):
            _withdrawn.stop({"board": "x"})


class AWithdrawnBoardIsOfferedNowhere(unittest.TestCase):
    def test_its_card_routes_nowhere_and_says_why(self):
        for script, w in withdrawn_scripts().items():
            with self.subTest(script):
                card = os.path.join(ROOT, w["card"])
                with open(card, encoding="utf-8") as fh:
                    src = fh.read()
                self.assertEqual(_cards.card_script(src), script)
                self.assertTrue(_cards.declarations(src).get("route", "").startswith("none"), card)
                self.assertIn("## Withdrawn — owner, Q96", src)

    def test_its_readme_row_says_it_is_withdrawn(self):
        with open(os.path.join(BOARDS, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        for w in withdrawn_scripts().values():
            name = os.path.basename(w["card"])
            with self.subTest(name):
                rows = re.findall(r"(?m)^\| [^|\n]+ \| `" + re.escape(name) + r"` \| ([^\n]*)$", readme)
                self.assertEqual(len(rows), 1)
                self.assertRegex(rows[0][:200], r"(?i)withdrawn since " + re.escape(w["since"]) + r" \((owner, )?Q96\)|Closed by the owner \(Q96")

    def test_job_scan_lists_none_of_them_as_a_board_to_run(self):
        with open(os.path.join(ROOT, "skills", "job-scan", "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        listing = re.search(r"Most adapters do not drive the\s+browser at all\.(.*?)Announcing requirements", skill, re.S)
        self.assertIsNotNone(listing)
        body = re.sub(r"\*\([^)]*withdrawn[^)]*\)\*", "", listing.group(1))
        for w in withdrawn_scripts().values():
            with self.subTest(w["board"]):
                self.assertNotIn(f"`{os.path.basename(w['card'])}`", body)


class TheReportsSayWithdrawnNotFailed(unittest.TestCase):
    def test_checked_run_records_withdrawn_and_board_health_lists_it_apart(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "runs.jsonl")
            with open(log, "w", encoding="utf-8") as fh:     # an episode open before the withdrawal
                fh.write(json.dumps({"at": "2026-12-20T08:00:00Z", "adapter": "mabumbe", "class": "access_refused",
                                     "verified": False}) + "\n")
            err = io.StringIO()
            rc = checked_run.run(os.path.join(SCRIPTS, "mabumbe.py"), ["list"], log=log, out=io.StringIO(), err=err)
            self.assertEqual(rc, 9, err.getvalue())
            self.assertIn("CONTRACT mabumbe: withdrawn (exit 9)", err.getvalue())
            runs = [json.loads(x) for x in open(log, encoding="utf-8")]
            self.assertIsNone(runs[-1]["class"])
            self.assertIn(_withdrawn.LINE, runs[-1]["withdrawn"][0])
            self.assertNotIn("mabumbe", board_health.failures(runs))
            import datetime
            text = board_health.render(*board_health.build(runs, [], datetime.date(2026, 12, 24)),
                                       datetime.date(2026, 12, 24), board_health.withdrawn(runs))
            self.assertIn("## Retirés par le propriétaire (Q96)", text)
            self.assertIn("**mabumbe** — withdrawn (Q96)", text)
            self.assertNotIn("access_refused", text)
            block = checked_run.withdrawn_block(checked_run.disclaimers(log, "2026-12-24", "withdrawn"))
            self.assertIn("**mabumbe**", block)


if __name__ == "__main__":
    unittest.main()
