"""#2804 tranche 1: response statistics from the ledger and the `evenements` file, all local.

The ledger and the events here are INVENTED (anonymised fixtures, never rows copied from a
real ledger). No request is made and nothing is written outside a temporary directory.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "job-stats", "scripts", "job_stats.py")

HEAD = """# Job pipeline — Test

## Ads

| ID | Role | Company | Location / mode | Posted | Match | Pay | Status | Note |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
"""
EVT = ("date_evenement,message_id,candidature_id,candidats_possibles,entreprise,poste,type,"
       "motif_refus,action_requise,echeance,thread_url,archive,confiance,traite_le")


def row(ident, status, note="—", match="80 %"):
    return f"| {ident} | Role | Firm | Town | 2026-11 | {match} | — | {status} | {note} |\n"


def ev(date, mid, cid, kind, possibles="", conf="haute"):
    return f"{date},{mid},{cid},{possibles},Firm,Role,{kind},,,,,,{conf},"


class Run:
    def stats(self, rows, events=None, *extra, start="2026-11-01", end="2026-11-30", today="2026-12-24"):
        with tempfile.TemporaryDirectory() as d:
            led = os.path.join(d, "job-pipeline.md")
            with open(led, "w", encoding="utf-8") as fh:
                fh.write(HEAD + "".join(rows) + "\n## Log\n")
            args = [sys.executable, SCRIPT, "--file", led, "--from", start, "--to", end, "--today", today,
                    "--format", "json", *extra]
            if events is not None:
                evp = os.path.join(d, "evenements.csv")
                with open(evp, "w", encoding="utf-8") as fh:
                    fh.write("\n".join([EVT, *events]) + "\n")
                args += ["--events", evp]
            p = subprocess.run(args, capture_output=True, text=True, env={**os.environ, "JOB_HUNT_HOME": d})
        return p.returncode, (json.loads(p.stdout) if p.returncode == 0 else None), p.stderr


class TheRatesCarryBothTerms(Run, unittest.TestCase):
    def test_rates_are_numerator_and_denominator_from_events_and_markers(self):
        rc, out, err = self.stats(
            [row("jobup:a", "applied 2026-11-03"), row("jobup:b", "applied 2026-11-05", "`IV:2026-11-20 phone`"),
             row("x:c", "applied 2026-11-10")],
            [ev("2026-11-04", "m1", "jobup:a", "accuse_reception"), ev("2026-11-18", "m2", "jobup:a", "refus"),
             ev("2026-11-12", "m3", "jobup:b", "demande_action")])
        self.assertEqual(rc, 0, err)
        self.assertEqual(out["cohort"]["sent"], 3)
        self.assertEqual(out["rates"]["acknowledged"], {"num": 1, "den": 3, "pct": 33.3, "from": ["events"]})
        self.assertEqual(out["rates"]["refused"]["num"], 1)
        self.assertEqual(out["rates"]["interview"]["num"], 1)
        self.assertEqual(out["rates"]["contacted"]["num"], 1)
        self.assertEqual(out["no_news"], {"num": 1, "den": 3, "pct": 33.3})
        self.assertEqual(out["delays"]["send_to_first_answer"], {"n": 2, "median_days": 4.0})
        self.assertEqual(out["delays"]["send_to_refusal"], {"n": 1, "median_days": 15})

    def test_a_refusal_without_a_send_date_is_counted_apart_and_never_dated(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-11-03"), row("jobup:z", "rejected 2026-11-20")], [])
        self.assertEqual(out["cohort"]["sent"], 1)
        self.assertEqual(out["send_date_lost"]["count"], 1)
        self.assertEqual(out["send_date_lost"]["rows"], [{"id": "jobup:z", "refused": "2026-11-20"}])
        self.assertIn("the refusal rate", out["send_date_lost"]["limits"])

    def test_recent_applications_are_shown_apart_and_left_out_of_the_rates(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-11-03"), row("jobup:r", "applied 2026-11-28")], [],
                                  today="2026-12-05")
        self.assertEqual((out["cohort"]["settled"], out["cohort"]["recent"]), (1, 1))
        self.assertEqual(out["cohort"]["recent_ids"], ["jobup:r"])
        self.assertEqual(out["rates"]["acknowledged"]["den"], 1)
        rc, out, err = self.stats([row("jobup:r", "applied 2026-11-28")], [], "--recent-days", "3", today="2026-12-05")
        self.assertEqual(out["cohort"]["recent"], 0)


class WhatCannotBeCountedIsNamed(Run, unittest.TestCase):
    def test_without_events_the_mailbox_measures_are_not_zero(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-11-03")])
        self.assertEqual(rc, 0, err)
        self.assertIsNone(out["rates"]["acknowledged"])
        self.assertIsNone(out["rates"]["refused"])
        self.assertEqual(out["rates"]["interview"]["den"], 1)     # IV: lives in the ledger
        self.assertTrue(any("no events file" in n for n in out["not_computable"]))
        self.assertTrue(any("sender column" in n for n in out["not_computable"]))

    def test_an_empty_cohort_gives_no_rate(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-10-03")], [])
        self.assertEqual(out["cohort"]["sent"], 0)
        self.assertEqual(out["rates"]["acknowledged"], {"num": 0, "den": 0, "pct": None, "from": ["events"]})

    def test_an_unattributed_event_is_counted_apart(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-11-03"), row("jobup:b", "applied 2026-11-04")],
                                  [ev("2026-11-09", "m1", "", "refus", "jobup:a|jobup:b")])
        self.assertEqual(out["events"]["unattributed"]["count"], 1)
        self.assertEqual(out["events"]["unattributed"]["rows"][0]["possible"], 2)
        self.assertEqual(out["rates"]["refused"]["num"], 0)

    def test_days_with_no_event_are_flagged(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-11-03")],
                                  [ev("2026-11-01", "m1", "jobup:a", "accuse_reception"),
                                   ev("2026-11-05", "m2", "jobup:a", "refus")], end="2026-11-06")
        self.assertEqual([(g["from"], g["days"]) for g in out["events"]["gaps"]],
                         [("2026-11-02", 3), ("2026-11-06", 1)])

    def test_an_events_file_that_is_not_the_tab_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            led, bad = os.path.join(d, "l.md"), os.path.join(d, "e.csv")
            for path, body in ((led, HEAD + row("jobup:a", "applied 2026-11-03")), (bad, "a,b\n1,2\n")):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(body)
            p = subprocess.run([sys.executable, SCRIPT, "--file", led, "--events", bad], capture_output=True, text=True)
        self.assertEqual(p.returncode, 5, p.stderr)

    def test_the_text_report_prints_both_terms_and_names_what_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            led = os.path.join(d, "l.md")
            with open(led, "w", encoding="utf-8") as fh:
                fh.write(HEAD + row("jobup:a", "applied 2026-11-03") + row("jobup:z", "rejected 2026-11-20"))
            p = subprocess.run([sys.executable, SCRIPT, "--file", led, "--from", "2026-11-01", "--to", "2026-11-30",
                                "--today", "2026-12-24"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("interview      0 / 1", p.stdout)
        self.assertIn("acknowledged   not computable", p.stdout)
        self.assertIn("have lost their send date", p.stdout)
        self.assertIn("no date inferred", p.stdout)

    def test_prose_is_not_an_answer(self):
        rc, out, err = self.stats([row("jobup:a", "applied 2026-11-03", "they called, IV 2026-11-20 maybe, OK 2026-11-21")])
        self.assertEqual(out["rates"]["interview"]["num"], 0)



class AWindowsConsoleDoesNotBreakIt(unittest.TestCase):
    """Windows CI, 2026-12-24 (#2881): under cp1252 the report's «→» raised UnicodeEncodeError and exited 1."""

    def run_under(self, *extra):
        with tempfile.TemporaryDirectory() as d:
            led = os.path.join(d, "l.md")
            with open(led, "w", encoding="utf-8") as fh:
                fh.write(HEAD + row("jobup:a", "applied 2026-11-03") + row("jobup:z", "rejected 2026-11-20"))
            return subprocess.run([sys.executable, SCRIPT, "--file", led, "--from", "2026-11-01", "--to", "2026-11-30",
                                   "--today", "2026-12-24", *extra], capture_output=True,
                                  env={**os.environ, "JOB_HUNT_HOME": d, "PYTHONIOENCODING": "cp1252"})

    def test_the_json_is_ascii_and_parses_whatever_the_code_page(self):
        p = self.run_under("--format", "json")
        self.assertEqual(p.returncode, 0, p.stderr.decode("cp1252", "replace"))
        self.assertTrue(all(b < 128 for b in p.stdout))
        self.assertIn("send \u2192 refusal delay", json.loads(p.stdout.decode("ascii"))["send_date_lost"]["limits"][2])

    def test_the_text_report_degrades_instead_of_crashing(self):
        p = self.run_under()
        self.assertEqual(p.returncode, 0, p.stderr.decode("cp1252", "replace"))
        self.assertIn(b"have lost their send date", p.stdout)
        self.assertIn(b"send ? refusal", p.stdout)

if __name__ == "__main__":
    unittest.main()
