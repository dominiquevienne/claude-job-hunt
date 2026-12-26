"""randstad_bluex.py reads Randstad Canada's and Randstad Argentina's public lists (#2906, #2953).

Measured 2026-12-26 on ONE list page per site: `window.__ROUTE_DATA__` carried an Elasticsearch
answer (`hits.total` 3328 on randstad.ca, 383 on randstad.com.ar, 30 hits each), every hit's `_id`
ended one ad link on the page, and a `seoPager` linked `<path>page-2/`. The fixtures are INVENTED
on that shape: no title, place or number is copied from either page.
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

CA = "https://www.randstad.ca/jobs/"
AR = "https://www.randstad.com.ar/trabajos/"


def hit(num, title="Example Coordinator", city="Exampleton", region="Ontario", kind="Contract",
        day="2026-12-20", company="Randstad Canada"):
    return {"_id": str(num), "_source": {
        "JobInformation": {"Title": title, "JobType": kind, "Description": "<p>x</p>"},
        "JobLocation": {"City": city, "Region": region, "Postcode": None},
        "JobIdentity": {"CompanyName": company},
        "ClientInformation": {"ClientName": None},
        "JobDates": {"DateCreated": day, "DateCreatedTime": day + " 09:00:00"}}}


def listing(hits, total, path="/jobs/", next_page=None, link=True, extra_links=()):
    data = {"searchResults": {"took": 1, "hits": {"total": total, "hits": hits}}, "favoriteJobs": []}
    links = "".join(f'<a href="{path}example-{h["_id"]}_city_{h["_id"]}/">t</a>' for h in hits) if link else ""
    links += "".join(f'<a href="{path}example-{n}_city_{n}/">t</a>' for n in extra_links)
    pager = f'<div class="seoPager"><a href="{path}">1</a><a href="{path}page-{next_page}/">{next_page}</a></div>' \
        if next_page else ""
    return (f"<html><body>{links}{pager}<script>window.__ROUTE_DATA__ = {json.dumps(data)};"
            f"window.__SEO_DATA__ = {{}};</script></body></html>")


class RandstadBlueX(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2906_randstad_bluex",
                                                      os.path.join(SCRIPTS, "randstad_bluex.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, site="ca", limit=None, max_pages=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(site=site, limit=limit, max_pages=max_pages), get)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_two_pages_then_stop_when_no_next_page_is_linked(self):
        m = self._m()
        pages = {CA: (200, listing([hit(11), hit(12, kind="Permanent")], 3, next_page=2)),
                 CA + "page-2/": (200, listing([hit(13, city="Otherville", region="Quebec")], 3))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [CA, CA + "page-2/"])
        self.assertEqual([(r["ledger_id"], r["url"], r["location"], r["contract"], r["posted"], r["country"])
                          for r in recs], [
            ("randstad-ca:11", CA + "example-11_city_11/", "Exampleton, Ontario", "Contract", "2026-12-20", "CA"),
            ("randstad-ca:12", CA + "example-12_city_12/", "Exampleton, Ontario", "Permanent", "2026-12-20", "CA"),
            ("randstad-ca:13", CA + "example-13_city_13/", "Otherville, Quebec", "Contract", "2026-12-20", "CA")])
        self.assertIn("3 read on 2 list page(s), against 3 stated", err)

    def test_the_employer_is_never_named_and_the_agency_is(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {CA: (200, listing([hit(11, company="Randstad Professionals")], 1))})
        self.assertIsNone(recs[0]["employer"])
        self.assertFalse(recs[0]["employer_named"])
        self.assertEqual(recs[0]["agency"], "Randstad Professionals")

    def test_argentina_reads_its_own_path_and_host(self):
        m = self._m()
        pages = {AR: (200, listing([hit(21, region="Buenos Aires", company="Randstad Argentina")], 1,
                                   path="/trabajos/"))}
        rc, recs, err, asked = self._run(m, pages, site="ar")
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [AR])
        self.assertEqual((recs[0]["ledger_id"], recs[0]["url"], recs[0]["country"]),
                         ("randstad-ar:21", AR + "example-21_city_21/", "AR"))

    def test_a_hit_whose_link_is_not_on_the_page_is_unread_and_partial(self):
        m = self._m()
        page = listing([hit(11), hit(12)], 2, link=False, extra_links=(11,))
        rc, recs, err, _ = self._run(m, {CA: (200, page)})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["11"])
        self.assertIn("1 hit(s) with no title or no link", err)

    def test_fewer_ads_than_stated_by_more_than_a_page_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {CA: (200, listing([hit(11)], 1 + m.PER_PAGE + 1))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 ads read against 32 stated", err)

    def test_a_shortfall_within_one_page_is_not_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {CA: (200, listing([hit(11)], 1 + m.PER_PAGE))})
        self.assertIsNone(rc, err)

    def test_the_page_cap_is_partial(self):
        m = self._m()
        pages = {m.page_url("ca", n): (200, listing([hit(n)], 99, next_page=n + 1)) for n in range(1, 5)}
        rc, recs, err, asked = self._run(m, pages, max_pages=3)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 3)
        self.assertNotIn(m.page_url("ca", 4), asked)
        self.assertIn("page cap 3 reached", err)

    def test_a_page_that_repeats_page_one_ends_the_walk(self):
        m = self._m()
        page1 = listing([hit(11)], 1, next_page=2)
        rc, recs, err, asked = self._run(m, {CA: (200, page1), CA + "page-2/": (200, page1)})
        self.assertIsNone(rc, err)
        self.assertEqual(len(recs), 1)
        self.assertIn("repeats page 1", err)

    def test_a_first_page_with_no_hit_is_a_misreading(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {CA: (200, "<html><body>Nothing here</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _, _ = self._run(m, {CA: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_second_page_that_fails_is_partial_and_page_one_is_kept(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {CA: (200, listing([hit(11)], 2, next_page=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("list page 2 answered 404", err)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {CA: (200, listing([hit(11, title="Clerk — write to hr@example.org")], 1))})
        self.assertIsNone(rc, err)
        self.assertNotIn("hr@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {CA: (200, listing([hit(11)], 1))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit_stops_the_walk(self):
        m = self._m()
        pages = {CA: (200, listing([hit(11), hit(12)], 3, next_page=2)),
                 CA + "page-2/": (200, listing([hit(13)], 3))}
        rc, recs, _, asked = self._run(m, pages, limit=1)
        self.assertIsNone(rc)
        self.assertEqual(len(recs), 1)
        self.assertEqual(asked, [CA])


if __name__ == "__main__":
    unittest.main()
