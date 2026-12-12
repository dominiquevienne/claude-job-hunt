"""#2366: jobup.py says its zero with a witness, and the launcher reads it as one; without a witness it stays a failure.

No request to jobup.ch: the pages are built here, in the shape of the `__INIT__` state the card documents (#1390).
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import checked_run  # noqa: E402
import jobup  # noqa: E402


def state(cards, total):
    """A list page whose `__INIT__` state holds `cards` and states `total`; total None leaves the count out."""
    meta = {} if total is None else {"totalHits": total}
    etat = {"vacancy": {"results": {"main": {"results": cards, "meta": meta}}}}
    return "<html><script>window.__INIT__ = %s;</script></html>" % json.dumps(etat)


def card(i, place):
    return {"id": "id%d" % i, "title": "T%d" % i, "company": {"name": "C"}, "place": place,
            "publicationDate": "2026-12-10T10:00:00+01:00", "isActive": True}


def run(body, location=None):
    """`(the launcher's class, stdout, stderr)` of one `search` over one page."""
    kept = jobup.get, jobup.robots_verdict, jobup.time.sleep, jobup._refusal.stop
    jobup.get = lambda url: (200, body, url, {})
    jobup.robots_verdict = lambda h: {"sweep": True, "reason": "test"}
    jobup.time.sleep = lambda *a: None
    jobup._refusal.stop = lambda *a, **k: None
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            jobup.cmd_search(argparse.Namespace(site="jobup", term="x", location=location, pages=1, limit=None, delay=0))
    except SystemExit as e:
        code = e.code or 0
    finally:
        jobup.get, jobup.robots_verdict, jobup.time.sleep, jobup._refusal.stop = kept
    classe = checked_run.verdict(code, out.getvalue(), err.getvalue(), jobup.RUN_CONTRACT, True)[0]
    return classe, out.getvalue(), err.getvalue()


class JobupSaysItsZeroWithAWitness(unittest.TestCase):

    def test_the_site_states_0_hits(self):
        classe, out, err = run(state([], 0))
        self.assertEqual((classe, out), (None, ""), err)
        self.assertIn("the board itself states 0", err)
        self.assertNotIn("ZERO RESULTS", err, "a witnessed zero is not «a finding, not an answer»")

    def test_the_place_asked_for_sets_every_advert_aside(self):
        classe, out, err = run(state([card(1, "Genève"), card(2, "Zürich")], 2), location="Lausanne")
        self.assertEqual((classe, out), (None, ""), err)
        self.assertIn("0 kept among the 2 read", err)

    def test_an_advert_in_the_place_asked_for_is_kept_and_no_zero_is_said(self):
        classe, out, err = run(state([card(1, "Lausanne"), card(2, "Zürich")], 2), location="Lausanne")
        self.assertEqual((classe, out.count("\n")), (None, 1), err)
        self.assertNotIn("0 kept", err)

    def test_a_page_without_a_count_is_no_witness(self):
        classe, _out, err = run(state([], None))
        self.assertIsNotNone(classe, err)
        self.assertNotIn("the board itself states 0", err)

    def test_a_count_above_0_is_no_witness(self):
        classe, _out, err = run(state([], 4))
        self.assertIsNotNone(classe, err)


if __name__ == "__main__":
    unittest.main()
