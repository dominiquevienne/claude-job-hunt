"""jobup.py: what the cache ages of SEVERAL pages allow the run to say. #2102.

The single-page cases of the stale-list guard live in `test_core.py` (#1260). Here the
pages of one search do not have the same age, which is how the host serves them:
2026-12-10, three terms out of three, page 1 at 48.8 h beside page 2 at 74.2 h.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import jobup  # noqa: E402

WHOLE = "can be in this output"
NONE = "No single bound holds for the whole output"


def hit(age):
    return {"Age": str(age), "X-Cache": "Hit from cloudfront"}


H48, H74 = hit(175860), hit(267120)         # 48.85 h and 74.2 h, measured 2026-12-10
H11, H20 = hit(41400), hit(72000)           # both under the 24 h threshold
MISS = {"X-Cache": "Miss from cloudfront"}
MUTE = {"X-Cache": "Hit from cloudfront"}   # from the cache, no readable Age


def page(first, n=20, total=60):
    ads = "".join(
        '<script type="application/ld+json">{"@type":"JobPosting","title":"T%d",'
        '"identifier":{"value":"id%d"},"datePosted":"2026-12-07T17:07:14+01:00",'
        '"url":"https://www.jobup.ch/fr/emplois/detail/%d/"}</script>' % (i, i, i)
        for i in range(first, first + n))
    return ('<html><body><span data-cy="total-hits" title="%d offres">x</span>%s'
            '</body></html>' % (total, ads))


def run(*headers, site="jobup"):
    """Drive `cmd_search` over one page per set of headers; `(code, stdout, stderr)`."""
    calls = []

    def fake_get(url):
        calls.append(url)
        i = len(calls) - 1
        return 200, page(20 * i, total=20 * len(headers)), url, headers[i]

    kept = jobup.get, jobup.robots_verdict, jobup.time.sleep
    jobup.get = fake_get
    jobup.robots_verdict = lambda h: {"sweep": True, "reason": "test"}
    jobup.time.sleep = lambda *a: None
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            jobup.cmd_search(argparse.Namespace(
                site=site, term="x", location=None, pages=len(headers),
                limit=None, delay=0))
    except SystemExit as e:
        code = e.code or 0
    finally:
        jobup.get, jobup.robots_verdict, jobup.time.sleep = kept
    assert len(calls) == len(headers), "every page must have been read"
    return code, out.getvalue(), err.getvalue()


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class TheBoundHoldsWhenPagesDifferInAge(unittest.TestCase):

    def test_the_youngest_page_bounds_the_output_in_either_order(self):
        for headers in ((H48, H74), (H74, H48)):
            code, _out, err = run(*headers)
            self.assertEqual(code, jobup.EXIT_STALE, err)
            self.assertIn("Nothing published in the last 48.9 h " + WHOLE, err)
            self.assertNotIn("in the last 74.2 h", err)
            self.assertIn("YOUNGEST", err)

    def test_every_page_says_its_own_age(self):
        _code, _out, err = run(H48, H74)
        self.assertIn("page 1 48.9 h, page 2 74.2 h", err)

    def test_pages_of_one_age_keep_the_full_bound(self):
        code, _out, err = run(H74, H74)
        self.assertEqual(code, jobup.EXIT_STALE, err)
        self.assertIn("Nothing published in the last 74.2 h " + WHOLE, err)
        self.assertNotIn("YOUNGEST", err)

    def test_a_page_from_the_origin_removes_the_whole_output_bound(self):
        code, out, err = run(MISS, H74)
        self.assertEqual(code, jobup.EXIT_STALE, "page 2 is still older than a day")
        self.assertEqual(len(out.splitlines()), 40)
        self.assertNotIn(WHOLE, err)
        self.assertIn(NONE, err)
        self.assertIn("page 1 from the origin, page 2 74.2 h", err)

    def test_a_page_of_unreadable_age_removes_it_too(self):
        _code, _out, err = run(MUTE, H74)
        self.assertNotIn(WHOLE, err)
        self.assertIn(NONE, err)
        self.assertIn("page 1 unknown, page 2 74.2 h", err)

    def test_the_same_holds_under_the_code_threshold(self):
        code, _out, err = run(H11, H20)
        self.assertEqual(code, 0, err)
        self.assertIn("Nothing published in the last 11.5 h " + WHOLE, err)
        self.assertNotIn("in the last 20.0 h", err)
        code, _out, err = run(MISS, H20)
        self.assertEqual(code, 0, err)
        self.assertNotIn(WHOLE, err)


class AStaleRunNamesTheRouteThatWasFresh(unittest.TestCase):

    def test_a_stale_jobup_run_sends_the_reader_to_the_browser_route(self):
        code, _out, err = run(H74)
        self.assertEqual(code, jobup.EXIT_STALE, err)
        self.assertIn("A fresh list is readable in a browser tab", err)

    def test_a_run_that_is_not_stale_does_not(self):
        for headers in ((MISS,), (H20,)):
            code, _out, err = run(*headers)
            self.assertEqual(code, 0, err)
            self.assertNotIn("browser tab", err)

    def test_jobs_ch_names_no_route_because_none_was_measured(self):
        code, _out, err = run(H74, site="jobs-ch")
        self.assertEqual(code, jobup.EXIT_STALE, err)
        self.assertNotIn("browser tab", err)

    def test_the_section_the_message_names_is_in_the_card(self):
        where = jobup.FRESH_ROUTE["jobup"]
        path, title = where.split(" § ")
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with io.open(os.path.join(root, path), encoding="utf-8") as f:
            self.assertIn("\n## " + title.strip("«»") + "\n", f.read())


class TheTownIsInOneOfTwoFields(unittest.TestCase):

    def place(self, **address):
        return jobup.card("jobup", {"jobLocation": {"address": address}})["location_text"]

    def test_region_is_read_when_locality_is_empty(self):
        self.assertEqual(self.place(addressLocality="", addressRegion="Lausanne"), "Lausanne")

    def test_locality_wins_when_it_is_there(self):
        self.assertEqual(self.place(addressLocality="Bern", addressRegion="BE"), "Bern")

    def test_neither_stays_empty(self):
        self.assertFalse(self.place(addressLocality="", addressRegion=""))


if __name__ == "__main__":
    unittest.main()
