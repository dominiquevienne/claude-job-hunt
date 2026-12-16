"""USAJOBS (#2032): the federal Search API under the user's key, read without one request leaving the machine.

Every answer here is fabricated: the shape follows the API's documented `SearchResult` object, the values are invented,
the key and the e-mail are placeholders that the cases assert never reach stdout or stderr.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

KEY, MAIL = "k3y-NOT-REAL-0000", "someone@example.invalid"


def load():
    spec = importlib.util.spec_from_file_location("_usajobs_t", os.path.join(SCRIPTS, "usajobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def item(i, title="IT Specialist", contact=True):
    details = {"JobSummary": "Summary.", "WhoMayApply": {"Name": "United States Citizens"}}
    if contact:
        details.update({"AgencyContactEmail": "hr@agency.invalid", "AgencyContactPhone": "000-000-0000"})
    return {"MatchedObjectId": str(i), "MatchedObjectDescriptor": {
        "PositionTitle": title, "PositionURI": f"https://www.usajobs.gov/job/{i}",
        "OrganizationName": "Agency", "DepartmentName": "Department",
        "PositionLocationDisplay": "Washington, District of Columbia",
        "PositionLocation": [{"CityName": "Washington, District of Columbia", "CountryCode": "United States"}],
        "PublicationStartDate": "2026-12-01T00:00:00.0000", "ApplicationCloseDate": "2026-12-31T23:59:59.9970",
        "PositionRemuneration": [{"MinimumRange": "90000", "MaximumRange": "120000", "RateIntervalCode": "PA",
                                  "Description": "Per Year"}],
        "PositionSchedule": [{"Name": "Full-time"}], "JobGrade": [{"Code": "GS"}],
        "UserArea": {"Details": details}}}


def answer(items, total):
    return {"SearchResult": {"SearchResultCount": len(items), "SearchResultCountAll": total,
                             "SearchResultItems": items}}


class Run:
    def __init__(self, mod, pages):
        self.mod, self.pages, self.asked = mod, pages, []
        mod.credentials = lambda: (KEY, MAIL)
        mod._PACE.wait = lambda: None
        mod.api = self.api

    def api(self, params, creds):
        self.asked.append(dict(params))
        n = params["Page"]
        return (200, self.pages[n - 1]) if n <= len(self.pages) else (200, answer([], 0))

    def list(self, **kw):
        a = argparse.Namespace(keyword=None, location=None, max_pages=20, per_page=500)
        vars(a).update(kw)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(a)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), code


class TheWalk(unittest.TestCase):
    def test_every_row_is_emitted_and_the_count_is_the_apis(self):
        r = Run(load(), [answer([item(i) for i in range(500)], 700), answer([item(i) for i in range(500, 700)], 700)])
        rows, err, code = r.list()
        self.assertEqual(len(rows), 700)
        self.assertEqual(code, 0)
        self.assertIn("emitted 700 of 700", err)
        self.assertEqual([p["Page"] for p in r.asked], [1, 2])
        self.assertTrue(all(p["ResultsPerPage"] == 500 for p in r.asked))

    def test_a_short_walk_says_so_and_exits_partial(self):
        r = Run(load(), [answer([item(i) for i in range(500)], 1200)])
        rows, err, code = r.list(max_pages=1)
        self.assertEqual(len(rows), 500)
        self.assertEqual(code, 6)
        self.assertIn("emitted 500 of 1200", err)
        self.assertIn("--max-pages 1", err)

    def test_the_page_never_asks_more_than_500(self):
        r = Run(load(), [answer([item(1)], 1)])
        r.list(per_page=5000)
        self.assertEqual(r.asked[0]["ResultsPerPage"], 500)

    def test_the_walk_stops_at_the_10000th_row(self):
        full = answer([item(i) for i in range(500)], 25000)
        r = Run(load(), [full] * 30)
        rows, err, code = r.list(max_pages=30)
        self.assertEqual(len(r.asked), 20, "500 × 20 = the API's 10 000 rows per query")
        self.assertIn("10 000 rows per query", err)
        self.assertIn("narrow the query", err)
        self.assertEqual(code, 6)

    def test_a_row_without_a_title_is_counted_not_emitted(self):
        r = Run(load(), [answer([item(1), item(2, title="")], 2)])
        rows, err, code = r.list()
        self.assertEqual([x["id"] for x in rows], ["1"])
        self.assertIn("1 row(s) without an id or a title", err)


class TheRecord(unittest.TestCase):
    def test_fields(self):
        rec = load().record(item(7))
        self.assertEqual(rec["ledger_id"], "usajobs:7")
        self.assertEqual(rec["url"], "https://www.usajobs.gov/job/7")
        self.assertEqual(rec["employer"], "Agency")
        self.assertEqual(rec["closes"], "2026-12-31")
        self.assertEqual(rec["salary_min_stated"], "90000")
        self.assertEqual(rec["salary_interval"], "Per Year")
        self.assertEqual(rec["salary_currency"], "USD")

    def test_the_points_of_contact_leave_and_are_named(self):
        rec = load().record(item(7))
        text = json.dumps(rec)
        self.assertNotIn("hr@agency.invalid", text)
        self.assertNotIn("000-000-0000", text)
        self.assertEqual(rec["withheld_fields"], ["AgencyContactEmail:e-mail", "AgencyContactPhone:telephone"])
        self.assertIs(rec["contacts_withheld"], True)

    def test_a_name_alone_is_named_but_reaches_nobody(self):
        it = item(7, contact=False)
        it["MatchedObjectDescriptor"]["UserArea"]["Details"]["AgencyContactName"] = "A. Person"
        rec = load().record(it)
        self.assertEqual(rec["withheld_fields"], ["AgencyContactName:name"])
        self.assertNotIn("contacts_withheld", rec)
        self.assertNotIn("A. Person", json.dumps(rec))

    def test_no_contact_no_declaration(self):
        rec = load().record(item(7, contact=False))
        self.assertIsNone(rec["withheld_fields"])
        self.assertNotIn("contacts_withheld", rec)


class TheKey(unittest.TestCase):
    def test_the_request_carries_the_three_headers_and_our_declaration(self):
        mod = load()
        mod._PACE.wait = lambda: None
        seen = {}

        def fake(req, *a, **kw):
            seen.update({k.lower(): v for k, v in req.header_items()})
            seen["url"] = req.full_url
            raise mod.urllib.error.URLError("stubbed")
        self.addCleanup(setattr, mod._gated, "urlopen", mod._gated.urlopen)
        mod._gated.urlopen = fake
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            mod.api({"Keyword": "x", "Page": 1}, (KEY, MAIL))
        self.assertEqual(seen["authorization-key"], KEY)
        self.assertEqual(seen["user-agent"], MAIL)
        self.assertEqual(seen["host"], "data.usajobs.gov")
        self.assertEqual(seen["x-client-agent"], mod.UA)
        self.assertTrue(seen["url"].startswith("https://data.usajobs.gov/api/search?"))
        self.assertNotIn(KEY, err.getvalue())
        self.assertNotIn(MAIL, err.getvalue())

    def test_a_refused_key_names_neither_value(self):
        mod = load()
        mod._PACE.wait = lambda: None

        def fake(req, *a, **kw):
            raise mod.urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b""))
        self.addCleanup(setattr, mod._gated, "urlopen", mod._gated.urlopen)
        mod._gated.urlopen = fake
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as cm:
            mod.api({"Page": 1}, (KEY, MAIL))
        self.assertEqual(cm.exception.code, mod.EXIT_BROKEN)
        self.assertIn("HTTP 401", err.getvalue())
        self.assertNotIn(KEY, err.getvalue())
        self.assertNotIn(MAIL, err.getvalue())

    def test_no_key_stops_before_any_request(self):
        mod = load()
        mod.secret_get = lambda *a, **k: None
        self.addCleanup(setattr, mod._gated, "urlopen", mod._gated.urlopen)
        mod._gated.urlopen = lambda *a, **k: self.fail("a request left without a key")
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as cm:
            mod.cmd_list(argparse.Namespace(keyword=None, location=None, max_pages=1, per_page=500))
        self.assertEqual(cm.exception.code, mod.EXIT_BROKEN)
        self.assertIn("USAJOBS_API_KEY", err.getvalue())


if __name__ == "__main__":
    unittest.main()
