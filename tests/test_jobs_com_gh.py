"""Jobs.com.gh (`jobs_com_gh.py`, #2013): its guard, in its own file (#2096)."""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


class JobsComGhEmitsEveryOpenAdvertOfTheSitesOwnRoute(unittest.TestCase):
    """#2013. ROW is the advert 179585 of `/wp-json/ghanacareers/v1/jobs`, LIVE 2026-12-10 08:12Z, every field verbatim except the two
    descriptions, cut short, the second with an INVENTED name, e-mail and number in place of the employer's."""

    TODAY = datetime.date(2026, 12, 10)
    ROW = json.loads('{"job_id": 179585, "job_title": "Finance Officer (Tax and Fixed Assets) at Women&#8217;s Development Bank", "company": "Women’s Development Bank Ghana (WDB GH Ltd)", "location": "Ghana", "location_parts": {"city": "", "region": "", "country": "Ghana"}, "short_description": "Finance Officer (Tax and Fixed Assets) – Women\'s Development Bank Reference Code", "full_description": "<h2 class=\\"x1ll2q23 x1a4oops x132q4wb\\"><!--comp--><!--for--><!--it--><!--if-->Finance Offi Write to Ama Example, ama@example.com, 024 000 0000.", "deadline": "2026-12-16", "job_type": "Full Time Job", "job_type_slug": "full-time", "category": "Banking", "category_slug": "banking", "application_url": "https://jobs.com.gh/job/finance-officer-tax-and-fixed-assets-at-womens-development-bank/", "posted_date": "2026-12-09", "slug": "finance-officer-tax-and-fixed-assets-at-womens-development-bank"}')

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2013", os.path.join(SCRIPTS, "jobs_com_gh.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _row(self, i, **changes):
        return dict(self.ROW, job_id=i, **changes)

    def _page(self, rows, total, pages=1, page=1):
        return json.dumps({"source": "GhanaCareers", "count": len(rows), "page": page, "per_page": 20, "total_found": total, "total_pages": pages,
                           "filters": {"category": "", "location": "", "job_type": "", "search": ""}, "jobs": rows})

    def _run(self, mod, answers, **opts):
        """`answers`: {url: one (code, body), or the list of them served in turn, the last one again and again}."""
        sent, served = [], {}

        def get(url):
            sent.append(url)
            a = answers.get(url, (404, ""))
            if isinstance(a, list):
                n = served[url] = served.get(url, -1) + 1
                a = a[min(n, len(a) - 1)]
            return a
        a = argparse.Namespace(limit=None, max_age=60)
        vars(a).update(opts)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def _one(self, mod, rows, **opts):
        return self._run(mod, {mod.ROUTE: (200, self._page(rows, len(rows)))}, **opts)

    def test_the_pages_the_answer_states_are_read_and_each_advert_is_a_row(self):
        mod = self._mod()
        two, three = mod.ROUTE + "?page=2", mod.ROUTE + "?page=3"
        code, recs, err, sent = self._run(mod, {mod.ROUTE: (200, self._page([self.ROW, self._row(2)], 4, 3)), two: (200, self._page([self._row(3)], 4, 3, 2)),
                                                three: (200, self._page([self._row(4)], 4, 3, 3))})
        self.assertEqual(sent, [mod.ROUTE, two, three])
        self.assertEqual(([r["id"] for r in recs], code), (["179585", "2", "3", "4"], 0))
        self.assertEqual(recs[0], {
            "source": "jobs-com-gh", "country": "GH", "ledger_id": "jobs-com-gh:179585", "id": "179585",
            "url": "https://jobs.com.gh/job/finance-officer-tax-and-fixed-assets-at-womens-development-bank/",
            "title": "Finance Officer (Tax and Fixed Assets) at Women’s Development Bank", "employer": "Women’s Development Bank Ghana (WDB GH Ltd)",
            "posted_by": "Women’s Development Bank Ghana (WDB GH Ltd)", "place": "Ghana", "category": "Banking", "job_type": "Full Time Job",
            "posted": "2026-12-09", "closes": "2026-12-16", "withheld_fields": None})
        self.assertNotIn("example.com", json.dumps(recs))
        self.assertIn("the route states 4 advert(s) on 3 page(s): 3 page(s) read, 4 distinct advert(s). **4 emitted**", err)

    def test_the_date_decides_and_an_advert_without_one_has_sixty_days(self):
        mod = self._mod()
        rows = [self._row(1, deadline="2026-12-10"), self._row(2, deadline="2026-12-09"), self._row(3, deadline="", posted_date="2026-10-11"),
                self._row(4, deadline="", posted_date="2026-10-10")]
        code, recs, err, _ = self._one(mod, rows)
        self.assertEqual([(r["id"], r["closes"]) for r in recs], [("1", "2026-12-10"), ("3", None)])
        self.assertIn("**2 emitted** · 1 past their deadline · 1 with no deadline and older than 60 day(s)", err)
        self.assertIn("1 have no deadline. 1 close today", err)
        self.assertEqual(code, 0)
        self.assertEqual(self._one(mod, rows[1:2])[0], mod.EXIT_BROKEN)

    def test_the_sites_own_accounts_are_not_employers_and_an_empty_field_is_null(self):
        mod = self._mod()
        code, recs, err, _ = self._one(mod, [self._row(1, company="Ghana Recruiter"), self._row(2, company="Confidential"), self._row(3, company="", location="", job_type=""),
                                             self._row(4, category="Education &amp; Teaching")])
        self.assertEqual([(r["employer"], r["posted_by"]) for r in recs[:3]], [(None, "Ghana Recruiter"), (None, "Confidential"), (None, None)])
        self.assertEqual((recs[2]["place"], recs[2]["job_type"], recs[3]["category"]), (None, None, "Education & Teaching"))
        self.assertIn("2 are posted by the site's own accounts", err)

    def test_a_contact_typed_into_a_title_is_removed_and_declared(self):
        mod = self._mod()
        code, recs, err, _ = self._one(mod, [self._row(1, job_title="Driver, call 024 000 0000"), self._row(2, company="Kofi Foods kofi@example.com"),
                                             self._row(3, job_title="270+ Roles, GHS 2000-3000")])
        self.assertEqual([(r["title"], r["withheld_fields"], r.get("contacts_withheld")) for r in recs[::2]],
                         [("Driver, call", ["title:telephone"], True), ("270+ Roles, GHS 2000-3000", None, None)])
        self.assertEqual((recs[1]["employer"], recs[1]["withheld_fields"]), ("Kofi Foods", ["company:e-mail"]))

    def test_a_row_without_its_page_on_this_host_is_unread_and_the_run_says_so(self):
        mod = self._mod()
        bad = [self._row(2, application_url="https://forms.example.com/job/x/"), self._row(3, application_url="mailto:ama@example.com"), self._row(4, job_title=""),
               self._row(5, deadline="soon"), None]
        code, recs, err, _ = self._one(mod, [self.ROW] + bad)
        self.assertEqual(([r["id"] for r in recs], code), (["179585"], mod.EXIT_PARTIAL))
        self.assertIn("5 row(s) that do not read", err)
        self.assertIn("row 2: does not read", err)

    def test_a_missing_page_or_a_short_count_never_passes_for_the_whole_route(self):
        mod = self._mod()
        two = mod.ROUTE + "?page=2"
        code, recs, err, sent = self._run(mod, {mod.ROUTE: (200, self._page([self.ROW], 2, 2))})
        self.assertEqual((len(recs), code), (1, mod.EXIT_PARTIAL))
        self.assertIn(two + ": HTTP 404, no job list", err)
        self.assertIn("NOT the whole route", err)
        same = (200, self._page([self.ROW], 2, 2, 2))
        code, recs, err, sent = self._run(mod, {mod.ROUTE: (200, self._page([self.ROW], 2, 2)), two: same})
        self.assertEqual((len(recs), code, len(sent)), (1, mod.EXIT_PARTIAL, 4))        # one advert twice: read once more, still short
        self.assertEqual(self._run(mod, {mod.ROUTE: (200, "{}")})[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run(mod, {mod.ROUTE: (200, json.dumps({"jobs": [self.ROW]}))})[0], mod.EXIT_PARTIAL)

    def test_a_list_that_moved_under_the_walk_is_read_once_more(self):
        mod = self._mod()
        two = mod.ROUTE + "?page=2"
        first = [(200, self._page([self.ROW], 3, 2)), (200, self._page([self.ROW], 2, 2))]
        code, recs, err, sent = self._run(mod, {mod.ROUTE: first, two: (200, self._page([self._row(2)], 2, 2, 2))})
        self.assertEqual(([r["id"] for r in recs], code, len(sent)), (["179585", "2"], 0, 4))
        self.assertIn("walk 1: 3 stated on page 1, 2 distinct read, and the total changed on the way", err)
        # the count can agree by chance while the total moves: page 2 states another total on the first walk
        code, recs, err, sent = self._run(mod, {mod.ROUTE: (200, self._page([self.ROW], 2, 2)), two: [(200, self._page([self._row(2)], 1, 2, 2)), (200, self._page([self._row(2)], 2, 2, 2))]})
        self.assertEqual((len(sent), len(recs), code), (4, 2, 0))

    def test_a_refusal_or_a_demand_for_a_value_stops_the_run_named(self):
        mod = self._mod()
        two = mod.ROUTE + "?page=2"
        demand = json.dumps({"code": "rest_missing_callback_param", "message": "Missing parameter(s): key", "data": {"status": 400}})
        for answer, said in (((403, "<html>"), "HTTP 403"), ((401, ""), "HTTP 401"), ((400, demand), "rest_missing_callback_param"), ((200, demand), "rest_missing_callback_param")):
            code, recs, err, _ = self._run(mod, {mod.ROUTE: (200, self._page([self.ROW], 2, 2)), two: answer})
            self.assertEqual((recs, code), ([], mod.EXIT_REFUSED), said)
            self.assertIn(said, err)

    def test_a_limit_is_said(self):
        mod = self._mod()
        code, recs, err, _ = self._one(mod, [self.ROW, self._row(2)], limit=1)
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("1 left by --limit", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
