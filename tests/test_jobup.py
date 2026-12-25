"""jobup.py: what the cache ages of SEVERAL pages allow the run to say. #2102.

The single-page cases of the stale-list guard live in `test_core.py` (#1260). Here the
pages of one search do not have the same age, which is how the host serves them:
2026-12-10, three terms out of three, page 1 at 48.8 h beside page 2 at 74.2 h.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import tempfile
import textwrap
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import jobup  # noqa: E402
import _cache_age  # noqa: E402
import checked_run  # noqa: E402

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


# #2686: a stale jobup list is followed by its fresh route, and every page's age is kept.
# Measured 2026-12-22: 22 searches out of 22 on jobup and on jobs.ch exited 5, their cached pages
# at `Age` 24.1 h, the edge's copy of our own sweep of the day before. Both remedies are tested
# here without a request: the run log keeps `Age` page by page, and a stale run's launcher line
# orders the measured browser route taken, or says there is none.
ROUTE = "shared/boards/jobup.md § «When the list is stale: read it in the browser»"


def lines_with(err, mark):
    return [x for x in err.splitlines() if x.startswith(mark)]


# Q99 (owner, 24.12, « a », #2686): read `Age`, warn above 24 h with the age in hours, and send nothing more.
# The two header sets the host served on 24.12, copied from the provenance of the +48 h reads: lower-case keys,
# as recorded, so the case fallback of `cache_age` is exercised as well.
JOBUP_2412 = {"age": "172800", "cache-control": 'no-cache="Set-Cookie"', "x-cache": "Hit from cloudfront"}   # 19:40:28Z
JOBSCH_2412 = {"cache-control": 'no-cache="Set-Cookie"', "x-cache": "Miss from cloudfront"}                   # 19:40:29Z


class TheHeadersServedOn24DecemberAreReadAsQ99Asks(unittest.TestCase):

    def test_the_jobup_hit_at_48_h_warns_in_hours_and_exits_stale(self):
        self.assertEqual(jobup.cache_age(JOBUP_2412), (172800, True))
        code, _out, err = run(JOBUP_2412)
        self.assertEqual(code, jobup.EXIT_STALE, err)
        self.assertIn("`Age: 172800` s = 48.0 h", err)
        self.assertIn("exceeded 24 h", err)

    def test_the_jobs_ch_miss_has_no_age_and_no_warning(self):
        self.assertEqual(jobup.cache_age(JOBSCH_2412), (None, False))
        code, _out, err = run(JOBSCH_2412, site="jobs-ch")
        self.assertEqual(code, 0, err)
        self.assertNotIn("BOUNDED", err)
        self.assertNotIn("cache age:", err)
        self.assertEqual(_cache_age.read_page_ages(err)[0]["pages"], [{"page": 1, "age_s": None, "cached": False}])

    def test_the_warning_starts_strictly_above_24_h(self):
        code, _out, err = run(hit(86400))
        self.assertEqual(code, 0, err)
        self.assertIn("= 24.0 h", err)
        code, _out, err = run(hit(86401))
        self.assertEqual(code, jobup.EXIT_STALE, err)


class TheAdapterSaysEveryPagesAge(unittest.TestCase):

    def test_a_stale_run_prints_each_page_in_reading_order(self):
        code, _out, err = run(MISS, H74)
        self.assertEqual(code, jobup.EXIT_STALE, err)
        (got,) = _cache_age.read_page_ages(err)
        self.assertEqual(got, {"host": "www.jobup.ch", "pages": [
            {"page": 1, "age_s": None, "cached": False}, {"page": 2, "age_s": 267120, "cached": True}]})

    def test_a_fresh_run_prints_them_too(self):
        code, _out, err = run(H20)
        self.assertEqual(code, 0, err)
        (got,) = _cache_age.read_page_ages(err)
        self.assertEqual(got["pages"], [{"page": 1, "age_s": 72000, "cached": True}])
        self.assertEqual(len(lines_with(err, _cache_age.PAGE_AGES)), 1)

    def test_the_host_is_the_site_read(self):
        _code, _out, err = run(H20, site="jobs-ch")
        self.assertEqual(_cache_age.read_page_ages(err)[0]["host"], "www.jobs.ch")


class AStaleRunNamesItsRouteOrSaysThereIsNone(unittest.TestCase):

    def test_jobup_names_the_browser_route(self):
        code, _out, err = run(H74)
        self.assertEqual(code, jobup.EXIT_STALE, err)
        self.assertEqual(_cache_age.read_fresh_route(err), ("jobup", ROUTE))

    def test_jobs_ch_says_it_has_none(self):
        code, _out, err = run(H74, site="jobs-ch")
        self.assertEqual(code, jobup.EXIT_STALE, err)
        self.assertEqual(_cache_age.read_fresh_route(err), ("jobs-ch", None))
        self.assertIn("No fresh route is established for jobs-ch", err)

    def test_a_run_that_is_not_stale_names_no_route(self):
        for headers in ((MISS,), (H20,)):
            code, _out, err = run(*headers)
            self.assertEqual(code, 0, err)
            self.assertIsNone(_cache_age.read_fresh_route(err))
            self.assertNotIn("No fresh route", err)


class TheReadersAreStrict(unittest.TestCase):

    def test_a_line_that_does_not_parse_is_skipped(self):
        good = _cache_age.page_ages_line("h", [(1, 5, True)])
        err = "\n".join(["[page ages] {not json", "[page ages] [1, 2]", '[page ages] {"host": "h"}',
                         "x [page ages] " + good, "X" * len(_cache_age.PAGE_AGES) + '{"pages": [], "n": "[page ages]"}',
                         good])
        self.assertEqual(_cache_age.read_page_ages(err), [{"host": "h", "pages": [{"page": 1, "age_s": 5, "cached": True}]}])

    def test_the_last_route_line_wins_and_a_bare_mark_is_none(self):
        self.assertIsNone(_cache_age.read_fresh_route("[fresh route]\n[fresh route] jobup:"))
        err = "\n".join([_cache_age.fresh_route_line("a", None), _cache_age.fresh_route_line("b", "x.md § y")])
        self.assertEqual(_cache_age.read_fresh_route(err), ("b", "x.md § y"))


class TheRunLogKeepsThemAndTheLauncherOrdersTheRoute(unittest.TestCase):

    def run_child(self, says, code):
        with tempfile.TemporaryDirectory() as d:
            script = os.path.join(d, "fakeboard.py")
            with open(script, "w", encoding="utf-8") as fh:
                fh.write(textwrap.dedent(f"""\
                    import sys
                    RUN_CONTRACT = {{"fields": ("title",), "sweep": ("search",)}}
                    sys.stdout.write('{{"title": "T", "ledger_id": "x:1", "url": "u"}}\\n')
                    sys.stderr.write({says!r})
                    sys.exit({code})
                    """))
            log, err = os.path.join(d, "runs.jsonl"), io.StringIO()
            os.environ.pop("JOB_HUNT_HOME", None)
            got = checked_run.run(script, ["search"], log=log, out=io.StringIO(), err=err)
            entry = [e for e in checked_run.entries(log)][0]
            return got, entry, err.getvalue()

    def test_a_stale_run_with_a_route_is_told_to_take_it(self):
        says = "\n".join([_cache_age.page_ages_line("www.jobup.ch", [(1, 86800, True), (2, None, False)]),
                          _cache_age.fresh_route_line("jobup", ROUTE), ""])
        _code, entry, err = self.run_child(says, 5)
        self.assertEqual(entry["class"], "partial_degradation")
        self.assertEqual(entry["page_ages"], [{"host": "www.jobup.ch", "pages": [
            {"page": 1, "age_s": 86800, "cached": True}, {"page": 2, "age_s": None, "cached": False}]}])
        self.assertEqual(entry["fresh_route"], {"site": "jobup", "browser": ROUTE})
        (order,) = lines_with(err, "FRESH ROUTE")
        self.assertIn("take it now, in this run, without asking", order)
        self.assertIn("`checked_run.py browser jobup …`", order)
        self.assertIn(ROUTE, order)

    def test_a_stale_run_without_a_route_says_so(self):
        _code, entry, err = self.run_child(_cache_age.fresh_route_line("jobs-ch", None) + "\n", 5)
        self.assertEqual(entry["fresh_route"], {"site": "jobs-ch", "browser": None})
        (order,) = lines_with(err, "FRESH ROUTE")
        self.assertIn("none established", order)
        self.assertNotIn("take it now", order)

    def test_a_route_line_outside_a_stale_exit_orders_nothing(self):
        says = "\n".join([_cache_age.page_ages_line("www.jobup.ch", [(1, 3600, True)]),
                          _cache_age.fresh_route_line("jobup", ROUTE), ""])
        code, entry, err = self.run_child(says, 0)
        self.assertEqual(code, 0, err)
        self.assertNotIn("fresh_route", entry)
        self.assertEqual(lines_with(err, "FRESH ROUTE"), [])
        self.assertEqual(entry["page_ages"][0]["pages"][0]["age_s"], 3600)

    def test_a_run_that_says_no_age_keeps_no_key(self):
        _code, entry, _err = self.run_child("", 0)
        self.assertNotIn("page_ages", entry)
        json.dumps(entry)


if __name__ == "__main__":
    unittest.main()
