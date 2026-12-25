"""`charityvillage.py` (#2218): invented pages in the form `/jobs` serves (`__NEXT_DATA__`, 2026-12-23). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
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
B = "https://www.charityvillage.com"
VOL = B + "/jobs/unpaid-volunteer-position?cv_internal=neutral_volunteer_button"
NOW = dt.datetime(2026, 12, 23, 18, 0, tzinfo=dt.timezone.utc)


def load():
    spec = importlib.util.spec_from_file_location("_t2218_cv", os.path.join(SCRIPTS, "charityvillage.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rec(i, title, published, expires="2027-01-31T23:59:59-05:00", top=False):
    return {"__typename": "Job", "id": str(i), "title": title, "organization": "Org %d" % i,
            "urlNoPrefix": "/job/x-%d" % i, "published": published, "expiration": expires, "isTopJob": top,
            "address": ["Toronto, ON, Canada"], "remoteOptions": [{"label": "Onsite"}]}


def page(records, total, links=(), vol_link=True):
    d = {"props": {"pageProps": {"data": {"jobs": {"result_count": total, "pages": records, "facets": [
        {"name": "field_job_employment_type", "values": [{"label": "Unpaid Volunteer Position", "totalCount": 3},
                                                         {"label": "Request for Proposal", "totalCount": 1}]}]}}}}}
    a = "".join('<a href="%s">x</a>' % h for h in links)
    if vol_link:
        a += '<a href="/jobs/unpaid-volunteer-position?cv_internal=neutral_volunteer_button">Volunteer</a>'
    return a + '<script id="__NEXT_DATA__" type="application/json">%s</script>' % json.dumps(d)


J1 = page([rec(1, "Pinned Director", "2026-12-01T10:00:00-05:00", top=True),
           rec(2, "Program Manager", "2026-12-22T10:00:00-05:00"),
           rec(3, "Canvasser", "2026-12-21T10:00:00-05:00"),
           rec(4, "RFP Housing Evaluation", "2026-12-20T10:00:00-05:00")], 8, links=["/jobs?page=2"])
J2 = page([rec(5, "Old Closed Post", "2026-12-10T10:00:00-05:00", expires="2026-12-20T23:59:59-05:00"),
           rec(6, "Coordinator", "2026-12-09T10:00:00-05:00"),
           rec(7, "Board Volunteer", "2026-12-08T10:00:00-05:00")], 8, links=["/jobs?page=3"])
V1 = page([rec(3, "Canvasser", "2026-12-21T10:00:00-05:00"), rec(7, "Board Volunteer", "2026-12-08T10:00:00-05:00")], 3,
          links=["/jobs/unpaid-volunteer-position?cv_internal=neutral_volunteer_button&page=2"], vol_link=False)
V2 = page([rec(9, "Older Volunteer", "2026-11-01T10:00:00-05:00")], 3, vol_link=False)
V2_URL = VOL + "&page=2"


class ARun(unittest.TestCase):
    def run_list(self, pages, n=2):
        m = load()
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(pages=n, limit=None), get=get, now=NOW)
            except SystemExit as e:
                code = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, sent

    def test_volunteers_rfps_and_expired_posts_are_counted_apart_and_the_bound_is_said(self):
        recs, err, code, sent = self.run_list({B + "/jobs": J1, B + "/jobs?page=2": J2, VOL: V1, V2_URL: V2})
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in recs], ["1", "2", "6"])
        self.assertEqual(recs[1], {"source": "charityvillage", "country": "CA", "ledger_id": "charityvillage:2", "id": "2",
                                   "url": B + "/job/x-2", "title": "Program Manager", "employer": "Org 2",
                                   "place": "Toronto, ON, Canada", "posted": "2026-12-22", "closes": "2027-01-31",
                                   "remote": "Onsite"})
        self.assertEqual(sent, [B + "/jobs", B + "/jobs?page=2", VOL, V2_URL])   # never page 3: --pages 2
        self.assertIn("7 record(s) read, its first 2 page(s), --pages 2, of the 8 the site states", err)
        self.assertIn("2 volunteer (the site's facet: 3), 1 request(s) for proposal by their title (facet: 1), 1 expired", err)
        self.assertIn("**3 emitted.**", err)

    def test_the_volunteer_walk_stops_below_the_floor(self):
        # the floor is 2026-12-01 (the pinned record); V2's newest free record is 2026-11-01: page 2 is the last read
        V3_URL = VOL + "&page=3"
        v2 = page([rec(9, "Older Volunteer", "2026-11-01T10:00:00-05:00")], 3, vol_link=False,
                  links=["/jobs/unpaid-volunteer-position?cv_internal=neutral_volunteer_button&page=3"])
        _, err, code, sent = self.run_list({B + "/jobs": J1, B + "/jobs?page=2": J2, VOL: V1, V2_URL: v2, V3_URL: V2})
        self.assertEqual(code, 0, err)
        self.assertNotIn(V3_URL, sent)

    def test_a_volunteer_list_not_all_known_emits_nothing(self):
        short = page([rec(3, "Canvasser", "2026-12-21T10:00:00-05:00")], 3, vol_link=False)   # no pager, 1 of 3
        recs, err, code, _ = self.run_list({B + "/jobs": J1, B + "/jobs?page=2": J2, VOL: short})
        self.assertEqual((recs, code), ([], 6))
        self.assertIn("the volunteers are not all known", err)
        recs, err, code, _ = self.run_list({B + "/jobs": J1.replace("unpaid-volunteer-position", "elsewhere"),
                                            B + "/jobs?page=2": J2})
        self.assertEqual((recs, code), ([], 6))
        self.assertIn("links no volunteer list", err)


class TheAddressGuard(unittest.TestCase):
    def test_only_the_two_lists_pass(self):
        m = load()
        for u in (B + "/jobs", B + "/jobs?page=7", VOL, VOL + "&page=3"):
            self.assertTrue(m.addressed(u), u)
        for u in (B + "/job/x-1", B + "/api/gmapi/jobs", "http://www.charityvillage.com/jobs",
                  "https://charityvillage.com.evil.example/jobs", B + "/jobs/full-time"):
            self.assertFalse(m.addressed(u), u)


if __name__ == "__main__":
    unittest.main()
