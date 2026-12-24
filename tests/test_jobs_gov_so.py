"""`jobs_gov_so.py` (#2766): an invented Inertia home page and an invented latest-jobs list. No test reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import html
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
HOME, LATEST = "https://jobs.gov.so/", "https://jobs.gov.so/api/jobs/latest"


def load():
    spec = importlib.util.spec_from_file_location("_t_jobs_gov_so", os.path.join(SCRIPTS, "jobs_gov_so.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def home(n):
    page = {"component": "Home", "props": {"stats": {"jobs_count": n, "employers_count": 3}}}
    return f'<div id="app" data-page="{html.escape(json.dumps(page))}"></div>'


def job(slug, title="Inventado Officer"):
    return {"unique_identifier": slug, "title": title, "employer": "Inventada Agency", "city_name": "Mogadishu",
            "job_category": "Healthcare", "job_type": "Full-time", "published_at": "2 weeks ago",
            "deadline": "1 week from now", "employer_logo": "data:image/png;base64,AAAA", "description": "x"}


class ARun(unittest.TestCase):
    def run_list(self, n, jobs, home_code=200, latest_code=200):
        m = load()
        asked = []
        pages = {HOME: (home_code, home(n) if n is not None else "<p>no</p>"),
                 LATEST: (latest_code, jobs if isinstance(jobs, str) else json.dumps(jobs))}
        m.request = lambda url: (asked.append(url), pages[url])[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_each_job_once_with_its_own_route_and_the_count_compared(self):
        recs, err, rc, asked = self.run_list(2, [job("health-specialist-no-3-ta"), job("driver-2", "Driver"),
                                                 job("driver-2", "Driver again")])
        self.assertEqual((rc, asked), (0, [HOME, LATEST]), err)
        self.assertEqual(recs[0], {"source": "jobs-gov-so", "country": "SO", "ledger_id": "jobs-gov-so:health-specialist-no-3-ta",
                                   "id": "health-specialist-no-3-ta", "url": "https://jobs.gov.so/jobs/health-specialist-no-3-ta",
                                   "title": "Inventado Officer", "company": "Inventada Agency", "location": "Mogadishu",
                                   "category": "Healthcare", "employment_type": "Full-time", "posted_ago": "2 weeks ago",
                                   "deadline_as_written": "1 week from now"})
        self.assertEqual([r["id"] for r in recs], ["health-specialist-no-3-ta", "driver-2"])
        self.assertIn("2 distinct job(s) in the portal's latest list, the portal states 2 — equal.", err)

    def test_a_short_list_a_bad_job_or_a_missing_count_is_partial(self):
        recs, err, rc, _ = self.run_list(5, [job("a-1")])
        self.assertEqual((len(recs), rc), (1, 6))
        self.assertIn("SHORT", err)
        self.assertEqual(self.run_list(1, [job("A B/../x")])[2], 6)
        self.assertEqual(self.run_list(1, [job("a-1", " ")])[2], 6)
        recs, err, rc, asked = self.run_list(None, [job("a-1")])
        self.assertEqual((recs, rc, asked), ([], 6, [HOME]))
        self.assertIn("INDETERMINATE", err)
        self.assertEqual(self.run_list(1, "<html>", latest_code=200)[2], 6)
        self.assertEqual(self.run_list(1, [], latest_code=500)[2], 6)

    def test_a_stated_zero_with_an_empty_list_is_a_zero(self):
        recs, err, rc, _ = self.run_list(0, [])
        self.assertEqual((recs, rc), ([], 0))
        self.assertIn("states 0 — equal", err)

    def test_nothing_but_the_home_page_and_the_latest_list_is_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://jobs.gov.so/jobs/a-1", "https://jobs.gov.so/jobs", "https://jobs.gov.so/api/jobs",
                    LATEST + "?page=2", "http://jobs.gov.so/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
