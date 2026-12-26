"""jobmail.py reads Job Mail's public list of adverts (#2913).

Measured 2026-12-26 on ONE list page: «19516 Jobs in South Africa and Abroad on Job Mail», 20
cards (`results-item tablinks`, 4 sponsored), each with an advert link `…-id-<n>` around an
`<h3>` title, «DD Month YYYY», a place, sometimes a salary line, and «Employer»/«Recruiter»;
`<link rel="next">` named `/jobs/page2`. The fixtures are INVENTED on that shape: no title,
company, place or number is copied from the page.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://www.jobmail.co.za/jobs"


def card(num, title="Example Clerk", who="Recruiter", name="Example Staffing (Pty) Ltd",
         posted="24 December 2026", place="Exampleton", info=None, sponsored=False, link=True):
    status = '<div class="status sponsored"></div>' if sponsored else '<div class="status verified"></div>'
    a = (f'<a class="tablinks" id="jobDetailUrl-{num}" href="/jobs/sector/sub/place/example-id-{num}">\n'
         f'  <h3>{title}</h3>\n</a>') if link else f"<h3>{title}</h3>"
    inf = f'<div class="job-info">{info}</div>' if info else ""
    return (f'<div class="results-item tablinks" onclick="openJob(event,{num});" id="results-item-{num}">'
            f'<div>{status}</div><div><div class="job-posted">{posted}</div></div>'
            f'<div style="width: 90%;">{a}</div>{inf}<div class="job-location">{place}</div>'
            f'<div class="resault-company-name"><span class="c-title">{who}</span>'
            f'<span class="recruiter">\n  {name}\n</span></div></div>')


def listing(cards, total=99, next_page=None):
    nxt = f'<link rel="next" href="{LIST}/page{next_page}"/>' if next_page else ""
    return (f"<html><head>{nxt}</head><body><h1>{total} Jobs in South Africa and Abroad on Job Mail</h1>"
            f'<div class="results-container tab mb-4" id="results">{"".join(cards)}</div></body></html>')


class JobMail(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2913_jobmail", os.path.join(SCRIPTS, "jobmail.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, n=None, limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(pages=n, limit=limit), get)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_two_pages_followed_by_rel_next_and_a_sponsored_card_read_once(self):
        m = self._m()
        pages = {LIST: (200, listing([card(1, sponsored=True), card(2, who="Employer", name="Example Works")],
                                     total=3, next_page=2)),
                 LIST + "/page2": (200, listing([card(1, sponsored=True), card(3, info="R18 000,00 - R20 000,00")],
                                                total=3))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, LIST + "/page2"])
        self.assertEqual([(r["ledger_id"], r["employer"], r["agency"], r["sponsored"], r["salary"]) for r in recs], [
            ("jobmail:1", None, "Example Staffing (Pty) Ltd", True, None),
            ("jobmail:2", "Example Works", None, False, None),
            ("jobmail:3", None, "Example Staffing (Pty) Ltd", False, "R18 000,00 - R20 000,00")])
        self.assertEqual(recs[0]["url"], "https://www.jobmail.co.za/jobs/sector/sub/place/example-id-1")
        self.assertEqual((recs[0]["posted"], recs[0]["location"], recs[0]["country"]),
                         ("2026-12-24", "Exampleton", "ZA"))
        self.assertIn("3 read on 2 list page(s)", err)
        self.assertIn("against 3 stated", err)

    def test_the_sample_stops_at_pages_and_is_not_partial(self):
        m = self._m()
        pages = {LIST: (200, listing([card(1)], next_page=2)),
                 LIST + "/page2": (200, listing([card(2)], next_page=3)),
                 LIST + "/page3": (200, listing([card(3)]))}
        rc, recs, err, asked = self._run(m, pages, n=2)
        self.assertIsNone(rc, err)
        self.assertEqual(len(recs), 2)
        self.assertNotIn(LIST + "/page3", asked)
        self.assertIn("declared sample", err)

    def test_a_rand_salary_is_kept_whole_and_a_phone_in_it_is_not(self):
        m = self._m()
        self.assertEqual(m.salary("R 1 250 000 - R 1 500 000 per annum"), "R 1 250 000 - R 1 500 000 per annum")
        self.assertEqual(m.salary("Negotiable"), "Negotiable")
        self.assertNotIn("555", m.salary("Call 082 555 1234"))

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, listing([card(1, title="Clerk - mail hr@example.org")]))})
        self.assertIsNone(rc, err)
        self.assertNotIn("hr@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, listing([card(1)]))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_a_card_with_no_advert_link_is_partial_and_the_rest_is_emitted(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, listing([card(1, link=False), card(2)]))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["2"])
        self.assertIn("1 card(s) with no title or no advert link", err)

    def test_a_first_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, "<html><body>Nothing</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_second_page_that_fails_is_partial_and_page_one_is_kept(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, listing([card(1)], next_page=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("list page 2 answered 404", err)

    def test_an_unreadable_date_is_null(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, listing([card(1, posted="yesterday")]))})
        self.assertIsNone(recs[0]["posted"])

    def test_limit_stops_the_walk(self):
        m = self._m()
        pages = {LIST: (200, listing([card(1), card(2)], next_page=2)), LIST + "/page2": (200, listing([card(3)]))}
        rc, recs, _, asked = self._run(m, pages, limit=1)
        self.assertIsNone(rc)
        self.assertEqual(len(recs), 1)
        self.assertEqual(asked, [LIST])


if __name__ == "__main__":
    unittest.main()
