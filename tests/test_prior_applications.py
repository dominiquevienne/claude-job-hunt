"""#2781: a duplicate of a post already applied to is advised on from EVERY recipient's answer.

Owner, 2026-12-23: «conseiller de postuler si aucune réponse positive n'a été émise par le premier
(ou un des suivants) destinataires». The ledgers here are invented; no request is made.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import ledger  # noqa: E402

COLS = ("ID", "Role", "Company", "Location / mode", "Posted", "Match", "Pay", "Status", "Note")


def r(ident, company, status, note="—"):
    return dict(zip(COLS, (ident, "Lead PHP", company, "Geneva · hybrid", "2026-12", "80 %", "—", status, note)))


def advise(rows, recipient="Cabinet B"):
    return ledger.prior_advice(rows, recipient)


class TheAdviceReadsEveryRecipient(unittest.TestCase):
    def test_no_answer_advises_applying_and_names_the_risk(self):
        out = advise([r("x:1", "Cabinet A", "applied 2026-12-18")])
        self.assertEqual(out["advice"], "apply")
        self.assertIn("client's name", out["why"])
        self.assertEqual(out["applications"][0]["sent"], "2026-12-18")
        self.assertEqual(out["applications"][0]["answer"], "none")

    def test_a_refusal_alone_advises_applying(self):
        out = advise([r("x:1", "Cabinet A", "rejected 2026-12-20")])
        self.assertEqual(out["advice"], "apply")
        self.assertEqual(out["applications"][0]["answer"], "refused")

    def test_a_positive_answer_from_the_first_recipient_is_named(self):
        out = advise([r("x:1", "Cabinet A", "applied 2026-12-18", "`OK:2026-12-21 interview invitation`")])
        self.assertEqual(out["advice"], "do-not-advise")
        self.assertEqual(out["positive_from"], ["Cabinet A"])
        self.assertEqual(out["applications"][0]["answered"], "2026-12-21")

    def test_a_positive_answer_from_a_later_recipient_counts_too(self):
        out = advise([r("x:1", "Cabinet A", "rejected 2026-12-10"),
                      r("x:2", "Cabinet C", "applied 2026-12-12", "`IV:2026-12-19 phone`")])
        self.assertEqual(out["advice"], "do-not-advise")
        self.assertEqual(out["positive_from"], ["Cabinet C"])
        self.assertEqual(len(out["applications"]), 2)

    def test_the_same_recipient_seen_on_a_second_site_stays_discarded(self):
        out = advise([r("x:1", "Cabinet  B.", "applied 2026-12-18")], recipient="cabinet b")
        self.assertEqual(out["advice"], "same-recipient")

    def test_a_no_go_is_not_reopened(self):
        out = advise([r("x:1", "Cabinet A", "no-go 2026-12-18"), r("x:2", "Cabinet C", "applied 2026-12-12")])
        self.assertEqual(out["advice"], "keep-no-go")
        self.assertEqual(out["ids"], ["x:1"])

    def test_prose_in_the_note_is_not_an_answer(self):
        out = advise([r("x:1", "Cabinet A", "applied 2026-12-18", "they said OK by phone, IV maybe")])
        self.assertEqual(out["advice"], "apply")

    def test_a_row_never_sent_is_not_an_application(self):
        out = advise([r("x:1", "Cabinet A", "discarded"), r("x:2", "Cabinet C", "todo")])
        self.assertEqual(out["advice"], "no-application")


LEDGER = """# Job pipeline — Test

## Ads

| ID | Role | Company | Location / mode | Posted | Match | Pay | Status | Note |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| jobup:aaa | Lead PHP | Cabinet A | Geneva | 2026-12 | 80 % | — | applied 2026-12-18 | sent \\| no reply |
| jobs-ch:bbb | Lead PHP | Cabinet C | Geneva | 2026-12 | 80 % | — | applied 2026-12-19 | `OK:2026-12-22 asked for references` |

## Log
"""


class TheCommandReadsTheLedger(unittest.TestCase):
    def run_prior(self, ids, recipient="Cabinet B"):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "job-pipeline.md")
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(LEDGER)
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "ledger.py"), "prior", "--file", f,
                                "--ids", ids, "--recipient", recipient], capture_output=True, text=True)
        return p.returncode, (json.loads(p.stdout) if p.stdout.strip() else None), p.stderr

    def test_every_linked_row_is_read_not_only_the_first(self):
        rc, out, err = self.run_prior("jobup:aaa,jobs-ch:bbb")
        self.assertEqual(rc, 0, err)
        self.assertEqual([x["id"] for x in out["applications"]], ["jobup:aaa", "jobs-ch:bbb"])
        self.assertEqual(out["advice"], "do-not-advise")

    def test_an_id_the_ledger_does_not_hold_is_said(self):
        rc, out, err = self.run_prior("jobup:aaa,zzz:9")
        self.assertEqual(out["not_found"], ["zzz:9"])
        self.assertEqual(out["advice"], "apply")
        rc, out, err = self.run_prior("zzz:9")
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
