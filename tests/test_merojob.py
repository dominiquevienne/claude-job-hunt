"""merojob.py: the list is the site's own, and what employers hide stays hidden. #2196."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import merojob  # noqa: E402

SITEMAP = ("<urlset><url><loc>https://merojob.com/old-ad</loc>"
           "<lastmod>2026-12-04</lastmod></url></urlset>").encode()


def ad(slug, posted="2026-12-10", hidden=True, **more):
    return dict({"slug": slug, "title": "T " + slug, "status": "Published",
                 "client": {"client_name": "A School", "org_name": "REAL NAME",
                            "about": "write to boss@example.org"},
                 "description": "call 9800000000", "job_locations": [{"address": "Kathmandu"}],
                 "posted_date": posted, "deadline": "2999-01-01T18:10:00Z",
                 "available_for": ["Full Time"], "hide_salary": hidden,
                 "offered_salary": {"currency": "NRs", "minimum": 41234.0,
                                    "maximum": 51234.0, "unit": "Monthly"}}, **more)


def run(pages, **args):
    """`list` over canned API pages (a dict, or a code); `(code, output, stderr, urls)`."""
    urls = []

    def get(url, binary=False):
        urls.append(url)
        if binary:
            return 200, SITEMAP
        p = pages[len(urls) - 1]
        return (200, json.dumps(p)) if isinstance(p, dict) else (p, "")

    kept, merojob.get = merojob.get, get
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            merojob.cmd_list(argparse.Namespace(**dict(
                dict(since=None, live=False, fetch=False, limit=None), **args)))
    except SystemExit as e:
        code = e.code or 0
    finally:
        merojob.get = kept
    return code, json.loads(out.getvalue()), err.getvalue(), urls


def slugs(d):
    return [a["id"].split(":")[1] for a in d["ads"]]


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class TheSitesOwnListIsRead(unittest.TestCase):

    def test_every_page_the_site_names_is_read_once(self):
        code, d, _err, urls = run([
            {"count": 3, "next": "x", "results": [ad("a"), ad("b")]},
            {"count": 3, "next": None, "results": [ad("b"), ad("c")]}])
        self.assertEqual((code, slugs(d), d["stated_total"]), (0, ["a", "b", "c"], 3))
        self.assertEqual([u.split("page=")[1].split("&")[0] for u in urls], ["1", "2"])

    def test_a_salary_the_employer_hides_is_never_emitted(self):
        _c, d, err, _u = run([{"count": 1, "next": None, "results": [ad("a")]}])
        self.assertTrue(d["ads"][0]["salary_hidden_by_employer"])
        self.assertNotIn("41234", json.dumps(d) + err)

    def test_a_salary_not_said_to_be_shown_is_hidden_too(self):
        _c, d, _e, _u = run([{"count": 1, "next": None, "results": [ad("a", hidden=None)]}])
        self.assertNotIn("41234", json.dumps(d))

    def test_a_salary_the_employer_shows_is_emitted(self):
        _c, d, _e, _u = run([{"count": 1, "next": None, "results": [ad("a", hidden=False)]}])
        self.assertEqual((d["ads"][0]["salary_min"], d["ads"][0]["salary_unit"]),
                         (41234.0, "Monthly"))

    def test_the_hidden_name_and_the_prose_are_never_emitted(self):
        _c, d, err, _u = run([{"count": 1, "next": None, "results": [ad("a", hidden=False)]}])
        self.assertEqual(d["ads"][0]["employer"], "A School")
        for secret in ("REAL NAME", "boss@example.org", "9800000000"):
            self.assertNotIn(secret, json.dumps(d) + err)

    def test_dates_filter_without_opening_a_page(self):
        page = {"count": 3, "next": None, "results": [
            ad("new"), ad("old", posted="2026-11-01"), ad("past", deadline="2020-01-01T00:00:00Z")]}
        _c, d, _e, urls = run([page], since="2026-12-01", live=True)
        self.assertEqual((slugs(d), d["older_dropped"], d["expired_dropped"]), (["new"], 1, 1))
        self.assertEqual(len(urls), 1)

    def test_a_list_that_does_not_answer_falls_back_to_the_file_and_says_its_date(self):
        for first in (406, {"detail": "no"}):
            code, d, err, _u = run([first])
            self.assertEqual((code, slugs(d)), (0, ["old-ad"]))
            self.assertIn("latest advertisements can be missing", err)
            self.assertIn("latest entry is dated 2026-12-04", err)

    def test_a_later_page_that_fails_keeps_the_rows_and_exits_partial(self):
        code, d, err, _u = run([{"count": 3, "next": "x", "results": [ad("a")]}, 500])
        self.assertEqual((code, slugs(d)), (merojob.EXIT_PARTIAL, ["a"]))
        self.assertIn("page 2", err)

    def test_a_pager_that_brings_nothing_new_stops_as_partial(self):
        same = {"count": 3, "next": "x", "results": [ad("a")]}
        code, _d, _e, urls = run([same, same, same])
        self.assertEqual((code, len(urls)), (merojob.EXIT_PARTIAL, 2))


if __name__ == "__main__":
    unittest.main()
