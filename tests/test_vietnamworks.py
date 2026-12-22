"""vietnamworks.py: the open jobs of VietnamWorks, newest first (#2745).

Measured on 2026-12-22 (15:28:41–15:30:03Z): `POST ms.vietnamworks.com/job-search/v1.0/search`
answered `{"meta": {"code": 200, "nbHits": 7972, "nbPages": 160, "hitsPerPage": 50, ...}, "data": [...]}`;
every row carried `jobId`, `jobTitle`, `jobUrl`, `companyName`, `approvedOn`, `expiredOn`,
`workingLocations`, `prettySalary`, and also `contactName`, `emailAddress` and the street address.
Rows below are INVENTED in that shape.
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
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

TODAY = "2026-12-22"


def job(jid, title="Kế Toán Thuế", company="Công Ty ABC", slug="ke-toan-thue-1796972072782840355",
        approved="2026-12-22T16:56:37+07:00", expired="2027-01-21T23:59:59+07:00",
        cities=(("Hồ Chí Minh", "Ho Chi Minh"),), salary="20tr-30tr ₫/tháng", anonymous=False,
        contact="Ms. Lan", email="", street="12 Lê Lợi, Quận 1", url=None):
    return {
        "jobId": jid, "jobTitle": title, "companyName": company, "isAnonymous": anonymous,
        "jobUrl": f"https://www.vietnamworks.com/{slug}-{jid}-jv" if url is None else url,
        "approvedOn": approved, "expiredOn": expired, "prettySalary": salary,
        "jobLevel": "Experienced (non-manager)", "contactName": contact, "emailAddress": email,
        "address": street,
        "workingLocations": [{"cityNameVI": vi, "cityName": en, "address": street} for vi, en in cities],
    }


def answer(rows, stated=7972, pages=160, code=200):
    return 200, json.dumps({"meta": {"code": code, "message": "Success", "nbHits": stated, "page": 0,
                                     "nbPages": pages, "hitsPerPage": 50}, "data": rows})


def load():
    spec = importlib.util.spec_from_file_location("_t2745_vietnamworks", os.path.join(SCRIPTS, "vietnamworks.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, answers, limit=None, n=20):
    asked = []

    def get(body):
        asked.append(body)
        return answers[body["page"]]
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(limit=limit, pages=n), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class TheRecord(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_a_row_reads_into_the_record_and_its_contacts_do_not(self):
        code, rows, err, _ = run(self.m, {0: answer([job(2144955)], stated=1, pages=1)})
        self.assertEqual(code, 0, err)
        r = rows[0]
        self.assertEqual(r["ledger_id"], "vietnamworks:2144955")
        self.assertEqual(r["url"], "https://www.vietnamworks.com/ke-toan-thue-1796972072782840355-2144955-jv")
        self.assertEqual((r["title"], r["employer"], r["place"]), ("Kế Toán Thuế", "Công Ty ABC", "Hồ Chí Minh"))
        self.assertEqual((r["posted"], r["closes"], r["salary"]), ("2026-12-22", "2027-01-21", "20tr-30tr ₫/tháng"))
        flat = json.dumps(r, ensure_ascii=False)
        self.assertNotIn("Ms. Lan", flat)
        self.assertNotIn("Lê Lợi", flat)
        self.assertEqual(r["withheld_fields"], ["contact:name", "premises:street"])
        self.assertIs(r["contacts_withheld"], True)

    def test_an_email_in_the_row_is_declared_and_not_copied(self):
        _c, rows, _e, _a = run(self.m, {0: answer([job(1, email="hr@abc.vn")], stated=1, pages=1)})
        self.assertNotIn("hr@abc.vn", json.dumps(rows[0]))
        self.assertIn("contact:e-mail", rows[0]["withheld_fields"])

    def test_a_row_with_no_contact_declares_nothing(self):
        _c, rows, _e, _a = run(self.m, {0: answer([job(1, contact="", street="")], stated=1, pages=1)})
        self.assertNotIn("withheld_fields", rows[0])
        self.assertNotIn("contacts_withheld", rows[0])

    def test_a_number_and_an_address_in_the_text_are_withheld(self):
        r = self.m.row(job(1, title="Kế toán — gọi 0912 345 678", company="ABC (hr@abc.vn)", contact="", street=""))
        self.assertEqual(r["title"], "Kế toán — gọi [telephone withheld]")
        self.assertEqual(r["employer"], "ABC ([e-mail withheld])")
        self.assertEqual(r["withheld_fields"], ["e-mail", "telephone"])
        self.assertIs(r["contacts_withheld"], True)

    def test_the_figures_titles_carry_are_not_numbers(self):
        # the forms of the 122 rows read on 2026-12-22: short amounts and reference codes
        for t in ("Trợ Lý Dự Án | Lương 14 - 16 Triệu (Thử việc 01 tháng nhận 100% lương)",
                  "Kỹ Sư Cơ Điện (M&E) — Thu Nhập 30–55M+ | Thưởng Lên Đến 5 Tháng Lương",
                  "Chuyên Viên Kinh Doanh Thẻ (2026TD458309)", "Kỹ sư phòng Kỹ Thuật (R_TSD2610)"):
            r = self.m.row(job(1, title=t, contact="", street=""))
            self.assertEqual(r["title"], t)
            self.assertNotIn("withheld_fields", r)

    def test_a_long_dotted_amount_costs_its_second_half_never_a_number(self):
        # The shared bounds (#1812) spare a range from its first half; a second «20.000.000» alone
        # reads as eight digits. Not in any title read on 2026-12-22; the cost is a lost amount.
        r = self.m.row(job(1, title="Lương 15.000.000 - 20.000.000", contact="", street=""))
        self.assertEqual(r["title"], "Lương 15.000.000 - [telephone withheld]")

    def test_an_anonymous_ad_has_no_employer(self):
        self.assertIsNone(self.m.row(job(1, anonymous=True, company="Vietnamworks' Client"))["employer"])
        self.assertIsNone(self.m.row(job(1, anonymous=False, company="Vietnamworks' Client"))["employer"])
        self.assertEqual(self.m.row(job(1, anonymous=False, company="Autoliv"))["employer"], "Autoliv")
        # the flag alone hides the name, whatever the row's companyName says
        self.assertIsNone(self.m.row(job(1, anonymous=True, company="Autoliv"))["employer"])

    def test_a_street_only_in_the_working_locations_is_declared(self):
        src = job(1, contact="", street="")
        src["workingLocations"][0]["address"] = "Lô CN-XL-10, KCN Sông Khoai"
        r = self.m.row(src)
        self.assertNotIn("Sông Khoai", json.dumps(r, ensure_ascii=False))
        self.assertEqual(r["withheld_fields"], ["premises:street"])

    def test_places_are_the_cities_once_each_in_order(self):
        r = self.m.row(job(1, cities=(("Hà Nội", "Ha Noi"), ("Hồ Chí Minh", "Ho Chi Minh"), ("Hà Nội", "Ha Noi"))))
        self.assertEqual(r["place"], "Hà Nội, Hồ Chí Minh")
        r = self.m.row(job(1, cities=(("", "Da Nang"),)))
        self.assertEqual(r["place"], "Da Nang")

    def test_a_slug_with_an_underscore_reads(self):
        self.assertIsNotNone(self.m.row(job(2144908, slug="chuyen-vien_admission-executive")))

    def test_a_row_that_does_not_read_is_none(self):
        self.assertIsNone(self.m.row(job(5, url="")))
        self.assertIsNone(self.m.row(job(5, url="https://www.vietnamworks.com/ke-toan-6-jv")))   # another id
        self.assertIsNone(self.m.row(job(5, url="https://evil.example/ke-toan-5-jv")))
        self.assertIsNone(self.m.row(job(5, title="  ")))
        self.assertIsNone(self.m.row(job(5, approved="")))
        self.assertIsNone(self.m.row(job(5, expired="soon")))
        self.assertIsNone(self.m.row(job("5")))
        self.assertIsNone(self.m.row(None))

    def test_why_a_row_does_not_read_is_named(self):
        u = self.m.unread
        self.assertIsNone(u(job(5)))
        self.assertEqual(u(None), "not an object")
        self.assertEqual(u(job("5")), "no jobId")
        self.assertEqual(u(job(5, title=" ")), "no jobTitle")
        self.assertEqual(u(job(5, url="https://www.vietnamworks.com/x-6-jv")), "jobUrl 'https://www.vietnamworks.com/x-6-jv'")
        self.assertEqual(u(dict(job(5, url=""), alias="", canonical="-5-jv")), self.m.NO_ADDRESS)
        self.assertEqual(u(job(5, approved=None)), "approvedOn None")
        self.assertEqual(u(job(5, expired="soon")), "expiredOn 'soon'")


class TheWalk(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_the_body_is_the_bundles_date_order_with_no_field_list(self):
        _c, _r, _e, asked = run(self.m, {0: answer([job(1)], stated=1, pages=1)})
        self.assertEqual(asked, [{"query": "", "filter": [], "ranges": [],
                                  "order": [{"field": "approvedOn", "value": "desc"}], "hitsPerPage": 50, "page": 0}])

    def test_the_bound_stops_the_walk_by_design(self):
        a = {0: answer([job(1)], pages=5), 1: answer([job(2)], pages=5), 2: answer([job(3)], pages=5)}
        code, rows, err, asked = run(self.m, a, n=2)
        self.assertEqual(code, 0, err)
        self.assertEqual([b["page"] for b in asked], [0, 1])
        self.assertEqual([r["id"] for r in rows], [1, 2])
        self.assertIn("partial by design: 2 page(s) read of the 5", err)

    def test_the_whole_list_read_is_complete(self):
        a = {0: answer([job(1), job(2)], stated=3, pages=2), 1: answer([job(3)], stated=3, pages=2)}
        code, rows, err, asked = run(self.m, a)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(asked), 2)
        self.assertNotIn("partial", err)

    def test_a_list_that_ends_short_of_its_total_is_partial(self):
        a = {0: answer([job(1), job(2)], stated=4, pages=2), 1: answer([job(3)], stated=4, pages=2)}
        code, _r, err, _a = run(self.m, a)
        self.assertEqual(code, 6)
        self.assertIn("3 of the 4", err)

    def test_an_empty_page_ends_the_list(self):
        a = {0: answer([job(1)], stated=1, pages=9), 1: answer([], stated=1, pages=9)}
        code, rows, err, asked = run(self.m, a)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(asked), 2)

    def test_a_row_that_does_not_read_makes_the_run_partial(self):
        code, rows, err, _a = run(self.m, {0: answer([job(1), job(2, url="")], stated=2, pages=1)})
        self.assertEqual(code, 6)
        self.assertEqual([r["id"] for r in rows], [1])
        self.assertIn("1 row(s) did not read, NOT emitted: [\"2: jobUrl ''\"]", err)

    def test_an_ad_the_site_gives_no_address_is_named_and_the_run_is_not_partial(self):
        bare = dict(job(2144365, title="高级区域销售经理 ", url=""), alias="", canonical="-2144365-jv")
        code, rows, err, _a = run(self.m, {0: answer([job(1), bare], stated=2, pages=1)})
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], [1])
        self.assertIn("1 open job(s) the site gives no address (a title it cannot slug), NOT emitted: [2144365]", err)
        self.assertNotIn("did not read", err)

    def test_an_empty_address_of_any_other_form_is_still_partial(self):
        for alias, canonical in (("x", "-7-jv"), ("", "x-7-jv"), ("", "-8-jv"), ("", None)):
            row = dict(job(7, url=""), alias=alias, canonical=canonical)
            code, rows, err, _a = run(self.m, {0: answer([row], stated=1, pages=1)})
            self.assertEqual(code, 6, (alias, canonical))
            self.assertIn("7: jobUrl ''", err)

    def test_a_row_past_its_closing_date_is_counted_not_emitted(self):
        a = {0: answer([job(1), job(2, expired="2026-12-21T23:59:59+07:00")], stated=2, pages=1)}
        code, rows, err, _a = run(self.m, a)
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], [1])
        self.assertIn("1 past their closing date", err)

    def test_a_row_closing_today_is_open(self):
        _c, rows, _e, _a = run(self.m, {0: answer([job(1, expired=TODAY + "T23:59:59+07:00")], stated=1, pages=1)})
        self.assertEqual(len(rows), 1)

    def test_a_row_seen_twice_is_emitted_once(self):
        a = {0: answer([job(1), job(2)], stated=3, pages=2), 1: answer([job(2), job(3)], stated=3, pages=2)}
        code, rows, err, _a = run(self.m, a)
        self.assertEqual([r["id"] for r in rows], [1, 2, 3])
        self.assertEqual(code, 0, err)

    def test_limit_prints_fewer_and_says_so(self):
        _c, rows, err, _a = run(self.m, {0: answer([job(1), job(2), job(3)], stated=3, pages=1)}, limit=2)
        self.assertEqual(len(rows), 2)
        self.assertIn("2 printed under --limit", err)

    def test_a_refused_answer_is_broken(self):
        code, _r, err, _a = run(self.m, {0: (500, "")})
        self.assertEqual(code, 2)
        self.assertIn("HTTP 500", err)

    def test_an_answer_of_another_shape_is_broken(self):
        for body in ("<html></html>", json.dumps({"data": []}), json.dumps({"meta": {"code": 200}, "data": []}),
                     json.dumps({"meta": {"code": 200, "nbHits": 1, "nbPages": 1}, "data": {}})):
            code, _r, err, _a = run(self.m, {0: (200, body)})
            self.assertEqual(code, 2, body)
            self.assertIn("shape changed", err)

    def test_an_answer_whose_code_is_not_200_is_broken(self):
        code, _r, err, _a = run(self.m, {0: answer([job(1)], code=400)})
        self.assertEqual(code, 2)

    def test_a_first_page_with_no_row_against_a_total_is_broken(self):
        code, _r, err, _a = run(self.m, {0: answer([], stated=7972)})
        self.assertEqual(code, 2)
        self.assertIn("holds no row", err)


class TheRequest(unittest.TestCase):
    def setUp(self):
        self.m = load()
        for target, attr, value in ((self.m, "robots_allowed", lambda h, p: {"allowed": True, "reason": ""}),
                                    (self.m._PACE, "wait", lambda: None)):
            p = mock.patch.object(target, attr, value)
            p.start()
            self.addCleanup(p.stop)

    def test_it_posts_json_and_sends_no_label_of_the_sites_page(self):
        seen = {}

        class R:
            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def getcode(self):
                return 200

            def read(self):
                return b'{"meta": {}, "data": []}'

        def urlopen(req, timeout=None):
            seen["req"] = req
            return R()
        with mock.patch.object(self.m._gated, "urlopen", urlopen):
            code, body = self.m.fetch(self.m.query(3))
        req = seen["req"]
        self.assertEqual(code, 200)
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.full_url, "https://ms.vietnamworks.com/job-search/v1.0/search")
        self.assertEqual(json.loads(req.data)["page"], 3)
        self.assertEqual(req.get_header("Content-type"), "application/json")
        self.assertNotIn("x-source", {k.lower() for k, _v in req.header_items()})
        self.assertNotIn("retrieveFields", json.loads(req.data))

    def test_rules_that_refuse_stop_with_7(self):
        with mock.patch.object(self.m, "robots_allowed", lambda h, p: {"allowed": False, "reason": "no"}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            self.m.fetch(self.m.query(0))
        self.assertEqual(e.exception.code, 7)

    def test_rules_unknown_stop_with_8(self):
        with mock.patch.object(self.m, "robots_allowed", lambda h, p: {"allowed": None, "reason": "?"}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            self.m.fetch(self.m.query(0))
        self.assertEqual(e.exception.code, 8)


if __name__ == "__main__":
    unittest.main()
