"""The owner, 2026-12-24 (« d'accord »): a script route refused while the same board's tab route holds is not an
outage. HiringCafe CH: the script challenged since 15.09 (#1404), `hiringcafe.browser` verified on 2026-12-24."""
import _offline  # noqa: F401 — first: no test leaves the machine

import datetime
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import board_health  # noqa: E402

TODAY = datetime.date(2026, 12, 24)


def run(adapter, at, cls=None):
    return {"at": at, "adapter": adapter, "class": cls, "verified": cls is None}


REFUSED = [run("hiringcafe", "2026-12-01T06:00:00Z", "access_refused"),
           run("hiringcafe", "2026-12-20T06:00:00Z", "access_refused")]


def report(runs):
    return board_health.render(*board_health.build(runs, [], TODAY), TODAY,
                               browser_ok_ones=board_health.browser_ok(runs, TODAY))


class AScriptRefusedWhileItsTabHoldsIsNotAnOutage(unittest.TestCase):
    def test_a_tab_verified_within_seven_days_takes_it_out_of_the_outages(self):
        runs = REFUSED + [run("hiringcafe.browser", "2026-12-24T11:04:00Z")]
        transient, others, delayed = board_health.build(runs, [], TODAY)
        self.assertEqual([i["adapter"] for i in transient + others], [])
        text = report(runs)
        self.assertIn("## Script refusé, onglet vérifié — pas une panne (1)", text)
        self.assertIn("- **hiringcafe** — script refused, browser OK (last verified 2026-12-24)", text)
        self.assertIn("## Autres pannes ouvertes (0)", text)

    def test_seven_days_is_still_ok_and_eight_is_an_outage_again(self):
        self.assertIn("hiringcafe", board_health.browser_ok(REFUSED + [run("hiringcafe.browser", "2026-12-17T09:00:00Z")], TODAY))
        runs = REFUSED + [run("hiringcafe.browser", "2026-12-16T09:00:00Z")]
        self.assertEqual(board_health.browser_ok(runs, TODAY), {})
        text = report(runs)
        self.assertIn("## Autres pannes ouvertes (1)", text)
        self.assertIn("**hiringcafe** — `access_refused`", text)
        self.assertIn("pas une panne (0)", text)

    def test_a_tab_that_failed_or_another_class_keeps_the_outage(self):
        failed_tab = REFUSED + [run("hiringcafe.browser", "2026-12-24T11:04:00Z", "access_refused")]
        self.assertEqual(board_health.browser_ok(failed_tab, TODAY), {})
        broken = REFUSED + [run("hiringcafe", "2026-12-21T06:00:00Z", "structure_changed"),
                            run("hiringcafe.browser", "2026-12-24T11:04:00Z")]
        self.assertEqual(board_health.browser_ok(broken, TODAY), {})
        other_board = REFUSED + [run("jobup.browser", "2026-12-24T11:04:00Z")]
        self.assertEqual(board_health.browser_ok(other_board, TODAY), {})

    def test_the_command_writes_it_in_the_report(self):
        with tempfile.TemporaryDirectory() as ws:
            os.makedirs(os.path.join(ws, "board-health"))
            with open(os.path.join(ws, "board-health", "runs.jsonl"), "w", encoding="utf-8") as fh:
                for e in REFUSED + [run("hiringcafe.browser", "2026-12-24T11:04:00Z")]:
                    fh.write(json.dumps(e) + "\n")
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "board_health.py"), "--workspace", ws,
                                "report", "--today", "2026-12-24"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("script refused, browser OK (last verified 2026-12-24)", p.stdout)


if __name__ == "__main__":
    unittest.main()
