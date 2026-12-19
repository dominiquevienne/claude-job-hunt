"""employmentnews.py reads the job highlights of India's Employment News (#2506).

Measured LIVE 2026-12-19: `/backend/api/home-api?lang=en` (the call in the site's own bundle)
answered `success: true`, 7 `jobHighlight` rows with `job_link: null`, and 40 undated showcase
advertisements. The fixtures are INVENTED on that shape: no organisation or post is copied.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

API = "https://employmentnews.gov.in/backend/api/home-api?lang=en"


def hl(org="Example Institute of Testing", posts="12", post="Junior Example Officer", last="27 Dec 2026"):
    return {"organisation": org, "post": posts, "method_of_appointment": post, "last_date": last, "job_link": None}


def answer(rows, ads=2, success=True):
    return json.dumps({"success": success, "message": "x", "announcement": {"data": []}, "jobHighlight": rows,
                       "advertisement": [{"title": f"AD {i}", "image": "i.jpg", "pdf": "p.pdf"} for i in range(ads)]},
                      ensure_ascii=False)


class EmploymentNews(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2506_employmentnews", os.path.join(SCRIPTS, "employmentnews.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, today="2026-12-19", code=200):
        asked = []

        def get(url):
            asked.append(url)
            return code, body
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue(), [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_one_request_one_record_per_highlight(self):
        m = self._m()
        rc, _, recs, err, asked = self._run(m, answer([hl(), hl(org="Other Example Board", posts="x", last="07 Jan 2027")]))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [API])
        self.assertEqual([(r["employer"], r["title"], r["posts"], r["closes"], r["url"]) for r in recs], [
            ("Example Institute of Testing", "Junior Example Officer", 12, "2026-12-27", "https://employmentnews.gov.in/"),
            ("Other Example Board", "Junior Example Officer", None, "2027-01-07", "https://employmentnews.gov.in/")])
        self.assertEqual(len({r["ledger_id"] for r in recs}), 2)
        self.assertTrue(all(r["ledger_id"].startswith("employmentnews:") for r in recs))
        self.assertIn("2 showcase advertisement(s) counted, not emitted", err)

    def test_the_showcase_advertisements_are_never_emitted(self):
        m = self._m()
        _, out, recs, _, _ = self._run(m, answer([hl()], ads=5))
        self.assertEqual(len(recs), 1)
        self.assertNotIn("AD 0", out)

    def test_a_highlight_past_its_deadline_is_not_emitted_and_today_is_indias(self):
        m = self._m()
        rc, _, recs, err, _ = self._run(m, answer([hl(last="18 Dec 2026"), hl(org="B", last="19 Dec 2026")]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["employer"] for r in recs], ["B"])
        self.assertIn("1 past their deadline", err)
        utc = datetime.timezone.utc
        self.assertEqual(m.india_today(datetime.datetime(2026, 12, 19, 18, 29, tzinfo=utc)), "2026-12-19")
        self.assertEqual(m.india_today(datetime.datetime(2026, 12, 19, 18, 30, tzinfo=utc)), "2026-12-20")

    def test_the_month_is_read_without_the_locale(self):
        m = self._m()
        self.assertEqual([m.day(s) for s in ("27 Dec 2026", "7 January 2027", " 01  Sep  2026 ", "31 Feb 2026",
                                             "27 Dez 2026", "2026-12-27")],
                         ["2026-12-27", "2027-01-07", "2026-09-01", None, None, None])

    def test_an_unreadable_row_is_partial(self):
        m = self._m()
        for bad in (hl(org=""), hl(post=""), hl(last="soon")):
            rc, _, recs, err, _ = self._run(m, answer([hl(org="Good"), bad]))
            self.assertEqual((rc, len(recs)), (m.EXIT_PARTIAL, 1), bad)
            self.assertIn("1 unreadable", err)

    def test_a_contact_inside_an_emitted_field_is_withheld_and_declared(self):
        m = self._m()
        _, out, recs, _, _ = self._run(m, answer([hl(post="Clerk, write to hr@example.test or call +91 98765 43210")]))
        self.assertEqual(recs[0]["title"], "Clerk, write to [e-mail withheld] or call [telephone withheld]")
        self.assertEqual(recs[0].get("contacts_withheld"), True)
        self.assertNotIn("98765", out)

    def test_a_changed_answer_is_a_misreading_not_an_empty_week(self):
        m = self._m()
        for body in ("<html>", json.dumps({"jobs": []}), answer([hl()], success=False), answer([])):
            rc, _, recs, _, _ = self._run(m, body)
            self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []), body)
        rc, _, _, _, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)


if __name__ == "__main__":
    unittest.main()
