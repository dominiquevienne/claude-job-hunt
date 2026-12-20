"""`govza.py` (#2600): the weekly Public Service Vacancy Circular, on INVENTED posts in its layout.

No real circular is kept here: its posts name the officers to ask, with their numbers. The names, numbers
and addresses below are invented, and the first class proves none of them leaves in a record.
No test here reaches the network.
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest
import zlib

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_govza", os.path.join(SCRIPTS, "govza.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


OFFICER, PHONE, MAIL = "Ms Zanele Inventedname", "(012) 555 0199", "jobs@example.invalid"
NATIONAL = [
    "ANNEXURE A", "DEPARTMENT OF INVENTED AFFAIRS",
    "CLOSING DATE : 21 December 2099 at 16:00",
    "NOTE : To apply, submit a completed Z83 form.",
    "OTHER POSTS",
    "POST 44/01 : DEPUTY DIRECTOR: INVENTED SUPPORT REF NO:",
    "3/3/1/113/2099",
    "Directorate: Invented Relations",
    "SALARY : R932 292 per annum (Level 11)",
    "CENTRE : Gauteng: Pretoria",
    "REQUIREMENTS : A Grade 12 Certificate.",
    "DUTIES : Facilitate coordination.",
    f"ENQUIRIES : {OFFICER} Tel No: {PHONE}",
    f"APPLICATIONS : Private Bag X999, Pretoria, 0001 or {MAIL}",
    "POST 44/02 : CHIEF FOOD SERVICE MANAGER REF NO: 3/3/1/112/2099",
    "SALARY : R413 001 per annum (Level 08)",
    "CENTRE : Eastern Cape: Middelburg",
    f"ENQUIRIES : {OFFICER} Tel No: {PHONE}",
    "POST 44/03 : CLERK REF NO: 7/2020",
    "SALARY : R228 321 per annum (Level 05)",
    "CENTRE : Pretoria",
    "CLOSING DATE : 1 January 2020",
]
PROVINCIAL = [
    "ANNEXURE X", "PROVINCIAL ADMINISTRATION: EASTERN CAPE", "DEPARTMENT OF INVENTED WORKS",
    "The department is an equal opportunity employer.",
    "CLOSING DATE : 23 December 2099",
    "POST 44/299 : ENGINEER PRODUCTION GRADE A: MUNICIPAL",
    "INFRASTRUCTURE SERVICES REF NO: COGTA 02/12/2099",
    "SALARY : R914 517 – R975 582 per annum, (OSD)",
    "CENTRE : Sarah Baartman DSC",
    f"ENQUIRIES : {OFFICER} Tel No: {PHONE}",
]


class TheContactsNeverLeave(unittest.TestCase):
    def test_no_officer_number_or_address_in_any_record_and_each_names_what_it_left(self):
        m = load()
        entries, bad = m.entries_of(NATIONAL)
        doc = {"number": "44", "date": "2099-12-04", "part": "National", "url": "https://www.gov.za/x/National.pdf"}
        records = [m.record(doc, e) for e in entries]
        blob = json.dumps(records, ensure_ascii=False)
        for secret in (OFFICER, "Inventedname", PHONE, "555 0199", MAIL, "Private Bag X999"):
            self.assertNotIn(secret, blob)
        first = records[0]
        self.assertEqual(first["withheld_fields"], ["contact_details", "postal_address"])
        self.assertTrue(first["contacts_withheld"])
        self.assertEqual(records[1]["withheld_fields"], ["contact_details"])

    def test_a_number_inside_an_emitted_field_is_replaced_and_named_but_a_salary_is_not_a_number(self):
        m = load()
        e = {"no": "44/09", "title": "CLERK call 012 555 0199", "ref": None, "dept": "D", "province": None,
             "centre": f"Pretoria {MAIL}", "salary": "R486 501 R573 897 per annum (6/8th)", "closing": "2099-12-21", "contact": set()}
        r = m.record({"number": "44", "date": None, "part": "National", "url": "u"}, e)
        self.assertEqual((r["title"], r["centre"], r["salary"]),
                         ("CLERK call [telephone withheld]", "Pretoria [e-mail withheld]", "R486 501 R573 897 per annum (6/8th)"))
        self.assertEqual(r["withheld_fields"], ["email", "telephone"])


class TheCircularsLayout(unittest.TestCase):
    def test_each_post_takes_its_annexures_department_and_closing_date_and_its_reference(self):
        m = load()
        entries, bad = m.entries_of(NATIONAL + PROVINCIAL)
        got = [(e["no"], e["title"], e["ref"], e["dept"], e["province"], e["closing"], e["centre"]) for e in entries]
        self.assertEqual(bad, 0)
        self.assertEqual(got, [
            ("44/01", "DEPUTY DIRECTOR: INVENTED SUPPORT", "3/3/1/113/2099", "DEPARTMENT OF INVENTED AFFAIRS", None, "2099-12-21", "Gauteng: Pretoria"),
            ("44/02", "CHIEF FOOD SERVICE MANAGER", "3/3/1/112/2099", "DEPARTMENT OF INVENTED AFFAIRS", None, "2099-12-21", "Eastern Cape: Middelburg"),
            ("44/03", "CLERK", "7/2020", "DEPARTMENT OF INVENTED AFFAIRS", None, "2020-01-01", "Pretoria"),
            ("44/299", "ENGINEER PRODUCTION GRADE A: MUNICIPAL INFRASTRUCTURE SERVICES", "COGTA 02/12/2099",
             "DEPARTMENT OF INVENTED WORKS", "Eastern Cape", "2099-12-23", "Sarah Baartman DSC"),
        ])

    def test_a_second_department_heading_inside_a_provincial_annexure_takes_the_posts_after_it(self):
        m = load()
        entries, bad = m.entries_of(PROVINCIAL + ["OFFICE OF THE PREMIER", "POST 44/300 : DRIVER REF NO: OTP 1/2099", "CENTRE : Bhisho"])
        self.assertEqual([(e["no"], e["dept"], e["province"]) for e in entries],
                         [("44/299", "DEPARTMENT OF INVENTED WORKS", "Eastern Cape"), ("44/300", "OFFICE OF THE PREMIER", "Eastern Cape")])

    def test_the_annexures_date_written_after_its_first_post_binds_it(self):
        m = load()
        entries, bad = m.entries_of(["ANNEXURE B", "DEPARTMENT OF LATE DATES", "POST 44/05 : ANALYST REF NO: 1/2099",
                                     "CENTRE : Pretoria", "CLOSING DATE : 22 December 2099"])
        self.assertEqual(([e["closing"] for e in entries], bad), (["2099-12-22"], 0))

    def test_a_post_with_no_closing_date_is_unreadable(self):
        m = load()
        entries, bad = m.entries_of(["ANNEXURE C", "DEPARTMENT OF NO DATES", "POST 44/06 : ANALYST REF NO: 1/2099"])
        self.assertEqual((entries, bad), ([], 1))

    def test_the_page_gives_the_circular_and_its_two_parts_never_the_complete_file(self):
        m = load()
        page = ('<a href="/sites/default/files/2099-12/PSV%20CIRCULAR%2044%20of%202099.pdf">Public Service Vacancy Circular No. 44 of 4 December 2099</a>'
                '<a href="/sites/default/files/Z83.pdf">Z83 form</a>'
                '<a href="https://www.gov.za/sites/default/files/2099-12/National.pdf">Download PDF of National Government jobs</a>'
                '<a href="https://www.gov.za/sites/default/files/2099-12/Province.pdf">Download PDF of Provincial Government jobs</a>')
        self.assertEqual(m.documents_of(page), ("44", "2099-12-04", [
            ("National", "https://www.gov.za/sites/default/files/2099-12/National.pdf"),
            ("Provincial", "https://www.gov.za/sites/default/files/2099-12/Province.pdf")]))


def built_pdf(lines):
    """A one-page PDF of `lines`, built here, with a lone CR around its stream (the circular's own form)."""
    ops = b"BT /F1 10 Tf 72 780 Td " + b" ".join(b"(" + l.encode("latin-1").replace(b"(", b"\\(").replace(b")", b"\\)") + b") Tj 0 -12 Td" for l in lines) + b" ET"
    z = zlib.compress(ops)
    cr = b"\r"
    return (b"%PDF-1.6" + cr + b"3 0 obj" + cr + b"<</Type/Page/Resources<</Font<</F1 5 0 R>>>>/Contents 4 0 R>>" + cr + b"endobj" + cr
            + b"4 0 obj" + cr + b"<</Filter/FlateDecode/Length %d>>" % len(z) + cr + b"stream" + cr + z + cr + b"endstream" + cr + b"endobj" + cr
            + b"5 0 obj" + cr + b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>" + cr + b"endobj" + cr)


class ARunFromThePageToTheRecords(unittest.TestCase):
    PAGE = ('<a href="/sites/default/files/2099-12/C44.pdf">Public Service Vacancy Circular No. 44 of 4 December 2099</a>'
            '<a href="https://www.gov.za/sites/default/files/2099-12/National.pdf">Download PDF of National Government jobs</a>')

    def run_jobs(self, pdf_lines):
        m = load()
        pages = {m.PAGE: (200, self.PAGE, {}), "https://www.gov.za/sites/default/files/2099-12/National.pdf": (200, built_pdf([l.replace("–", "-") for l in pdf_lines]), {})}
        asked = []

        def fake(url, binary=False):
            asked.append(url)
            return pages[url]
        m.request = fake
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["jobs"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_open_posts_are_emitted_a_past_one_is_set_aside_and_the_complete_file_is_never_asked(self):
        got, err, code, asked = self.run_jobs(NATIONAL)
        self.assertEqual(([r["post"] for r in got], code), (["44/01", "44/02"], 0))
        self.assertEqual(got[0]["ledger_id"], "govza:psvc-44:44/01")
        self.assertIn("1 whose closing day has passed", err)
        self.assertIn("Circular No. 44 of 2099-12-04", err)
        self.assertNotIn("C44.pdf", " ".join(asked))
        self.assertNotIn(PHONE, json.dumps(got))

    def test_an_unreadable_post_makes_the_run_partial_after_the_others(self):
        got, err, code, asked = self.run_jobs(NATIONAL[:-1] + ["ANNEXURE C", "DEPARTMENT OF NO DATES", "POST 44/06 : ANALYST REF NO: 1/2099"])
        self.assertEqual(code, 6)
        self.assertIn("1 with no readable title or closing date", err)
        self.assertTrue(got)


if __name__ == "__main__":
    unittest.main()
