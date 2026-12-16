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


def item(i, title="IT Specialist", contact=True, sched="1", orgs=None):
    details = {"JobSummary": "Summary.", "WhoMayApply": {"Name": "United States Citizens"}}
    if orgs:
        details["OrganizationCodes"] = orgs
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
        "PositionSchedule": [{"Name": "", "Code": sched}], "JobGrade": [{"Code": "GS"}],
        "UserArea": {"Details": details}}}


def code_list(*codes):
    """`(code, parent)` pairs, in the shape of /api/codelist/agencysubelements."""
    return {"CodeList": [{"id": "AgencySubElement", "ValidValue": [
        dict({"Code": c, "Value": c, "IsDisabled": "No"}, **({"ParentCode": p} if p else {})) for c, p in codes]}]}


class Api:
    """A fabricated USAJOBS: `jobs` are `(id, organization, schedule)`; the count AND the rows stop at `cap`.

    `families` maps an Organization code to the organizations it also returns (the undocumented case of `DD`)."""

    def __init__(self, mod, jobs, codes, cap=100, fail_at=None, families=None):
        self.mod, self.jobs, self.codes, self.cap = mod, jobs, codes, cap
        self.fail_at, self.families, self.asked = fail_at, families or {}, []
        mod.QUERY_CAP = cap
        mod.credentials = lambda: (KEY, MAIL)
        mod._PACE.wait = lambda: None
        mod.api = self.api

    def api(self, params, creds, url=None):
        self.asked.append((url or "search", dict(params)))
        if self.fail_at and len(self.asked) == self.fail_at:
            return 429, None
        if url == self.mod.CODELIST:
            return 200, self.codes
        sel = self.jobs
        if "Organization" in params:
            want = set()
            for c in params["Organization"].split(";"):
                want |= {c} | set(self.families.get(c, ()))
            sel = [j for j in sel if j[1] in want]
        if "PositionScheduleTypeCode" in params:
            sel = [j for j in sel if j[2] == params["PositionScheduleTypeCode"]]
        per, page = params["ResultsPerPage"], params["Page"]
        reach = sel[:self.cap]
        rows = [item(j[0], sched=j[2], orgs=j[3] if len(j) > 3 else j[1]) for j in reach[(page - 1) * per: page * per]]
        return 200, answer(rows, min(len(sel), self.cap))

    def searches(self):
        return [p for u, p in self.asked if u == "search"]

    def list(self, **kw):
        a = argparse.Namespace(keyword=None, location=None, max_calls=60, per_page=10)
        vars(a).update(kw)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(a)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), code


def jobs(org, n, start, sched="1", codes=None):
    return [(start + i, org, sched, codes or org) for i in range(n)]


def answer(items, total):
    return {"SearchResult": {"SearchResultCount": len(items), "SearchResultCountAll": total,
                             "SearchResultItems": items}}


THREE = code_list(("AA", None), ("AA01", "AA"), ("BB", None), ("CC", None))


class BelowTheCap(unittest.TestCase):
    def test_one_query_read_to_the_end_and_no_code_list(self):
        api = Api(load(), jobs("AA", 70, 0), THREE)
        rows, err, code = api.list()
        self.assertEqual((len(rows), code), (70, 0))
        self.assertIn("emitted 70 of 70 (SearchResultCountAll), 7 call(s)", err)
        self.assertEqual([u for u, _ in api.asked], ["search"] * 7)

    def test_the_page_never_asks_more_than_500(self):
        api = Api(load(), jobs("AA", 3, 0), THREE)
        api.list(per_page=5000)
        self.assertEqual(api.searches()[0]["ResultsPerPage"], 500)

    def test_a_row_without_a_title_is_counted_not_emitted(self):
        mod = load()
        api = Api(mod, jobs("AA", 2, 0), THREE)
        real = api.api

        def untitled(params, creds, url=None):
            code, data = real(params, creds, url)
            data["SearchResult"]["SearchResultItems"][1]["MatchedObjectDescriptor"]["PositionTitle"] = ""
            return code, data
        mod.api = untitled
        rows, err, code = api.list()
        self.assertEqual([x["id"] for x in rows], ["0"])
        self.assertIn("1 row(s) without an id or a title", err)


class AtTheCap(unittest.TestCase):
    def test_split_by_department_until_each_part_is_below_the_cap(self):
        api = Api(load(), jobs("AA", 60, 0) + jobs("BB", 50, 100) + jobs("CC", 30, 200), THREE)
        rows, err, code = api.list()
        self.assertEqual(len(rows), 140)
        self.assertEqual(len({r["id"] for r in rows}), 140)
        self.assertEqual(code, 0, err)
        self.assertIn("emitted 140 of 140 (the sum of 2 slice counts", err)
        self.assertIn("140 distinct ids inside the slices", err)
        orgs = [p.get("Organization") for p in api.searches() if p["Page"] == 1]
        self.assertEqual(orgs, [None, "AA;BB;CC", "AA", "BB;CC"], "the code list's top codes, halved")
        self.assertNotIn("AA01", ";".join(o or "" for o in orgs), "a child code is not a department")

    def test_a_department_still_at_the_cap_goes_by_schedule(self):
        api = Api(load(), jobs("AA", 90, 0) + jobs("AA", 60, 100, sched="2") + jobs("BB", 5, 200),
                  code_list(("AA", None), ("BB", None)))
        rows, err, code = api.list()
        self.assertEqual(len(rows), 155)
        self.assertEqual(code, 0, err)
        self.assertIn("slice Organization=AA schedule=1: states 90", err)
        self.assertIn("slice Organization=AA schedule=2: states 60", err)

    def test_an_organization_missing_from_the_code_list_is_named(self):
        api = Api(load(), jobs("ZZ", 5, 0) + jobs("AA", 60, 100) + jobs("BB", 50, 200), THREE)
        rows, err, code = api.list()
        self.assertEqual(code, 6)
        self.assertIn("5 id(s) seen on a capped page and in no slice", err)

    def test_an_overlap_named_by_both_codes_is_explained_and_counted_once(self):
        # Measured 2026-12-16: `Organization=DD` returns «DD/NV27» announcements that `NV` returns too.
        api = Api(load(), jobs("DD", 10, 0) + jobs("AF", 70, 100, codes="DD/AF01") + jobs("BB", 30, 200),
                  code_list(("DD", None), ("AF", "DD"), ("BB", None)), families={"DD": ("AF",)})
        rows, err, code = api.list()
        self.assertEqual(len({r["id"] for r in rows}), 110)
        self.assertIn("emitted 110 of 180", err, "AF 70 + BB 30 + DD 80 (DD returns AF too)")
        self.assertIn("70 id(s) read in two slices (70 extra), 70 explained", err)
        self.assertIn("180 − 70 = 110", err)
        self.assertIn("twice: 100 OrganizationCodes='DD/AF01' in Organization=AF and Organization=DD", err)
        self.assertEqual(code, 0, err)

    def test_an_overlap_no_code_explains_keeps_the_run_partial(self):
        api = Api(load(), jobs("DD", 10, 0) + jobs("AF", 70, 100, codes="AF01") + jobs("BB", 30, 200),
                  code_list(("DD", None), ("AF", "DD"), ("BB", None)), families={"DD": ("AF",)})
        rows, err, code = api.list()
        self.assertIn("70 unexplained", err)
        self.assertIn("TWICE, UNEXPLAINED: 100", err)
        self.assertEqual(code, 6)

    def test_the_cap_on_calls_is_never_passed_and_is_said_before(self):
        api = Api(load(), jobs("AA", 60, 0) + jobs("BB", 50, 100) + jobs("CC", 30, 200), THREE)
        rows, err, code = api.list(max_calls=8)
        self.assertLessEqual(len(api.asked), 8)
        self.assertEqual(code, 6)
        self.assertIn("more call(s) and", err)

    def test_a_429_stops_the_run_and_is_not_asked_again(self):
        api = Api(load(), jobs("AA", 60, 0) + jobs("BB", 50, 100), THREE, fail_at=3)
        rows, err, code = api.list()
        self.assertEqual(len(api.asked), 3)
        self.assertIn("HTTP 429", err)
        self.assertEqual(code, 6)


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
        self.assertEqual(rec["schedule_codes"], ["1"])
        self.assertIsNone(rec["organization_codes"])
        self.assertEqual(load().record(item(8, orgs="DD/NV27"))["organization_codes"], "DD/NV27")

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
