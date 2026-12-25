"""`advanceafrica.py` (#2825): an invented country page in the site's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
PAGE = "https://www.advance-africa.com/Jobs-in-South-Sudan.html"


def load():
    spec = importlib.util.spec_from_file_location("_t_advanceafrica", os.path.join(SCRIPTS, "advanceafrica.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: dt.date(2026, 12, 23)
    return mod


def link(slug, label):
    return f'<p><a href="https://www.advance-africa.com/{slug}.html" target="_blank"><b>{label}</b></a></p>'


BODY = ("<h2>Daily Jobs in South Sudan - Tuesday 22nd December 2026</h2>"
        + link("acme-head-of-programs-jobs-in-south-sudan", "ACME Head of Programs Jobs in South Sudan - Apply by 31st December 2026")
        + link("unmiss-assistant-jobs", "UN Mission Ramp Assistant Jobs - Apply by 8th December 2026")
        + link("acme-head-of-programs-jobs-in-south-sudan", "ACME Head of Programs Jobs in South Sudan - Apply by 31st December 2026")
        + link("writing-prize", "The Inventada Prize for African Writing - Apply by 27th January 2027")
        + link("Jobs-in-Kenya", "Jobs in Kenya"))


class ARun(unittest.TestCase):
    def run_list(self, body):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), (200, body))[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list", "--country", "SS"])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_only_job_links_by_their_own_deadline_the_past_counted_and_a_prize_never_a_job(self):
        recs, err, rc, asked = self.run_list(BODY)
        self.assertEqual((rc, asked), (0, [PAGE]), err)
        self.assertEqual(recs, [{"source": "advanceafrica", "country": "SS",
                                 "ledger_id": "advanceafrica:acme-head-of-programs-jobs-in-south-sudan",
                                 "id": "acme-head-of-programs-jobs-in-south-sudan",
                                 "url": "https://www.advance-africa.com/acme-head-of-programs-jobs-in-south-sudan.html",
                                 "title": "ACME Head of Programs", "closes": "2026-12-31"}])
        self.assertIn("2 job link(s) read — the page states no total; 1 emitted, 1 past their deadline", err)

    def test_a_page_with_no_job_link_is_indeterminate_and_a_bad_date_is_partial(self):
        recs, err, rc, _ = self.run_list(link("writing-prize", "A Prize - Apply by 27th January 2027"))
        self.assertEqual((recs, rc), ([], 6))
        self.assertIn("INDETERMINATE", err)
        _, err, rc, _ = self.run_list(link("x-jobs", "X Jobs - Apply by 30th Apply 2027"))
        self.assertEqual(rc, 6)
        self.assertIn("deadlines that do not read, as written: '30 Apply 2027'", err)

    def test_a_misspelt_month_reads_by_its_first_three_letters_and_a_word_does_not(self):
        m = load()
        self.assertEqual([m.deadline(*x) for x in (("14", "Janury", "2027"), ("20", "Janua", "2027"), ("30", "Apply", "2027"),
                                                    ("31", "February", "2027"), ("8", "December", "2026"))],
                         ["2027-01-14", "2027-01-20", None, None, "2026-12-08"])
        self.assertNotIn("GH", m.COUNTRIES)   # read 2, both past, 2026-12-23: not declared

    def test_nothing_but_an_exercised_country_page_is_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://www.advance-africa.com/", "https://www.advance-africa.com/Jobs-in-Ghana.html",
                    "https://www.advance-africa.com/acme-jobs-in-south-sudan.html", PAGE + "?x=1"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
