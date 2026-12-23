"""facultyhub.py: the OPEN rows of Faculty Hub's `/jobs` payload (#2298). OFF by default (terms).

Shape measured 2026-12-23 (30 rows, total 4152, openTotal 10); the rows below are INVENTED in that shape.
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


def load():
    spec = importlib.util.spec_from_file_location("_t2298_facultyhub", os.path.join(SCRIPTS, "facultyhub.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F = load()


def job(i, status="OPEN", **kw):
    j = {"id": f"cm{i}", "code": "x", "slug": f"teacher-{i}", "title": f"PGT Teacher {i} ", "status": status,
         "employer": {"orgName": "Rajpal School"}, "companyName": "Other", "city": "Delhi", "state": "Delhi",
         "country": "India", "salary": "₹30,000 – ₹40,000", "salaryType": "Monthly Fixed", "jobType": "Full-time",
         "jobCategory": "Teaching", "createdAt": "2026-12-21T11:00:40.319Z", "applicationDeadline": "2026-12-28T00:00:00.000Z",
         "expiresAt": "2027-02-19T11:00:40.316Z", "description": "never kept {braces}", "howToApply": "never kept",
         "hrContactName": "", "hrEmail": "", "hrPhone": ""}
    j.update(kw)
    return j


def page(jobs, total=4152, open_total=10):
    init = {"jobs": jobs, "total": total, "openTotal": open_total, "pages": 139}
    s = 'd:["$","$L14",null,{"initialQ":"$undefined","initial":' + json.dumps(init, ensure_ascii=False) + '}]\n'
    esc = json.dumps(s, ensure_ascii=False)[1:-1]
    return 200, f'<script>self.__next_f.push([1,"a:1"])</script><script>self.__next_f.push([1,"{esc}"])</script>'


def run(answer, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return answer
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            F.cmd_list(argparse.Namespace(limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(F._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(F, "robots_allowed", side_effect=lambda *a: sent.append(a)), \
                mock.patch.object(F._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            F.fetch(F.LIST)
        self.assertEqual((e.exception.code, sent), (7, []))


class Gate(unittest.TestCase):

    def test_only_the_list_page_is_ever_sent(self):
        for bad in ("https://facultyhub.in/jobs?page=2", "https://facultyhub.in/api/jobs", "https://facultyhub.in/job/x/"):
            sent = []
            with mock.patch.object(F._refusal, "stop"), \
                    mock.patch.object(F, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                    mock.patch.object(F._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
                F.fetch(bad)
            self.assertEqual((e.exception.code, sent), (7, []), bad)
            self.assertIn("never sent", err.getvalue())


class List(unittest.TestCase):

    def test_open_rows_only_and_the_record(self):
        code, rows, err, asked, raw = run(page([job(1), job(2, status="CLOSED"), job(3, hrEmail="hr@x.example",
                                                                                         hrPhone="98", hrContactName="A")]))
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["cm1", "cm3"], [F.LIST]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["city"], r["state"], r["country"],
                          r["salary"], r["salary_basis"], r["employment"], r["category"], r["posted"], r["closes"]),
                         ("facultyhub:cm1", "https://facultyhub.in/job/teacher-1/", "PGT Teacher 1", "Rajpal School",
                          "Delhi", "Delhi", "IN", "₹30,000 – ₹40,000", "Monthly Fixed", "Full-time", "Teaching",
                          "2026-12-21", "2026-12-28"))
        self.assertEqual((r["withheld_fields"], "contacts_withheld" in r), ([], False))
        self.assertEqual((rows[1]["withheld_fields"], rows[1]["contacts_withheld"]), (["hr:name", "hr:e-mail", "hr:phone"], True))
        for gone in ("never kept", "hr@x.example", '"98"'):
            self.assertNotIn(gone, raw)
        self.assertIn("the list shows 3 of the 4152 jobs it states; 2 open emitted of the 10 open it states, 1 closed "
                      "not emitted. Its other pages are asked through `/api/`", err)
        for k in F.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_the_employer_and_closing_day_fall_back(self):
        _, rows, _, _, _ = run(page([job(1, employer=None, applicationDeadline=None)]))
        self.assertEqual((rows[0]["employer"], rows[0]["closes"]), ("Other", "2027-02-19"))

    def test_an_open_row_that_does_not_read_is_partial(self):
        for bad in (job(9, slug="../x"), job(9, title="  "), job(9, slug=None), "not a row"):
            code, rows, err, _, _ = run(page([job(1), bad]))
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["cm1"]), bad)
            self.assertIn("1 open row(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no job list"),
                          ((200, '<script>self.__next_f.push([1,"\\"initial\\":{\\"jobs\\": broken"])</script>'), "no job list"),
                          (page("not a list"), "no job list")):
            code, rows, err, _, _ = run(got)
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _, _ = run(page([job(1), job(2)]), limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
