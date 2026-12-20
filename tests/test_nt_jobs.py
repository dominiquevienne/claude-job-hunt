"""NTG Jobs (#2564): the search page's own `POST /Home/Search`, every job at once; the contact officer never leaves."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import nt_jobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)
DEC_19 = "/Date(1797696016092)/"        # 2026-12-19 16:00:16Z = 2026-12-20 01:30 in Darwin


def job(rtf=104487, title="Classroom Teacher Recruitment Pool", agency="Department of Education and Training",
        section="Northern Territory Classroom Teachers", kind="Fixed (Temporary) - Full Time",
        locations=" Darwin, Alice Springs, Darwin", added=DEC_19, closing="29/06/2028", formatted=None,
        cancelled=False, contact="Jane Example on 08 8999 0000 or jane.example@nt.gov.au",
        designations="Classroom Teacher - Remuneration Package $113,663 - $161,130 (including salary $96,180 - $136,997)<br/>",
        objective="As a teacher, develop and deliver learning programs."):
    """One job as the answer writes it (2026-12-20), the fields the adapter reads."""
    return {"rtfId": rtf, "positionNumber": "017937", "jobTitle": title, "vacancyType": kind, "agency": agency,
            "section": section, "contactPerson": contact, "primaryObjective": objective, "locations": locations,
            "dateAdded": added, "closingDate": closing, "isCanceled": cancelled,
            "formattedClosingDate": formatted or (f"Closes: {closing}" if closing else "Register of Interest"),
            "getFormattedDesignationList": designations}


def answer(*jobs):
    return 200, json.dumps({"success": True, "successMessage": None, "errorMessage": None, "data": list(jobs)})


def run(answers, **kw):
    """`answers` maps the keyword sent (None for the search on load) to an answer."""
    sent = []

    def send(url, body):
        sent.append((url, body["Keyword"]))
        return answers.get(body["Keyword"], (404, ""))

    a = dict(query=[], max_age=60, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), send=send, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheRequest(unittest.TestCase):

    def test_the_model_as_the_page_sends_it(self):
        m = board.model()
        self.assertEqual(set(m), set(board.MODEL))
        self.assertTrue(all(v is None for v in m.values()))
        self.assertEqual(board.model("nurse")["Keyword"], "nurse")

    def test_the_answer(self):
        self.assertEqual(board.jobs_of(answer(job())[1])[0]["rtfId"], 104487)
        for body in ("", "<html>error</html>", '{"success": false, "data": []}', '{"success": true, "data": null}', '{"success": true, "data": "x"}', "[]"):
            self.assertIsNone(board.jobs_of(body), body)


class TheJob(unittest.TestCase):

    def test_a_full_job(self):
        r = board.row_of(job())
        self.assertEqual((r["id"], r["ledger_id"], r["url"]),
                         ("104487", "nt_jobs:104487", "https://jobs.nt.gov.au/Home/JobDetails?rtfId=104487"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"], r["employment_type"]),
                         ("Classroom Teacher Recruitment Pool", "Department of Education and Training",
                          "Darwin, Alice Springs, Darwin", "Northern Territory", "Fixed (Temporary) - Full Time"))
        self.assertEqual((r["posted"], r["closes"], r["tags"]),
                         ("2026-12-20", "2028-06-29", ["Northern Territory Classroom Teachers"]))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (96180, 136997, "AUD", "YEAR"))
        self.assertEqual(r["description_chars"], len("As a teacher, develop and deliver learning programs."))

    def test_the_contact_officer_never_leaves_and_is_declared(self):
        r = board.row_of(job())
        self.assertEqual(sorted(r["withheld_fields"]), ["contact:email", "contact:name", "contact:phone"])
        self.assertIs(r["contacts_withheld"], True)
        out = json.dumps(board._adverts.finish(r))
        for leak in ("Jane", "8999", "jane.example", "develop and deliver"):
            self.assertNotIn(leak, out)
        self.assertEqual(board.row_of(job(contact="Jane Example on 08 8999 0000"))["withheld_fields"],
                         ["contact:name", "contact:phone"])
        self.assertEqual(board.row_of(job(contact="teach@nt.gov.au"))["withheld_fields"], ["contact:email"])
        r = board.row_of(job(contact=""))
        self.assertEqual((r["withheld_fields"], r.get("contacts_withheld")), (None, None))

    def test_the_salary_never_the_package(self):
        r = board.row_of(job(designations="Remuneration Package $73,548 - $81,719 (including salary $62,167 - $69,074)"))
        self.assertEqual((r["salary_min"], r["salary_max"]), (62167, 69074))
        for d in ("Remuneration Package $73,548 - $81,719", "(including salary $9,000 - $9,500)",
                  "(including salary $90,000 - $80,000)", None):
            r = board.row_of(job(designations=d))
            self.assertEqual((r["salary_min"], r["salary_unit"]), (None, None), d)

    def test_a_register_of_interest_has_no_closing_day(self):
        r = board.row_of(job(closing=None))
        self.assertEqual((r["closes"], r["tags"]), (None, ["Northern Territory Classroom Teachers", "register of interest"]))
        self.assertIsNone(board.row_of(job(closing="31/02/2027"))["closes"])
        self.assertIsNone(board.row_of(job(closing="2027-02-01"))["closes"])

    def test_the_days(self):
        self.assertEqual(board.stamp_day("/Date(1673830586081)/"), "2023-01-16")
        for s in ("1673830586081", "/Date(abc)/", None):
            self.assertIsNone(board.stamp_day(s), s)

    def test_a_job_without_id_or_title_does_not_read(self):
        self.assertIsNone(board.row_of(job(rtf=None)))
        self.assertIsNone(board.row_of(job(rtf="../1")))
        self.assertIsNone(board.row_of(job(title=" ")))
        self.assertIsNone(board.row_of("not a job"))


class TheRun(unittest.TestCase):

    def test_one_search_gives_every_job(self):
        code, rows, err, sent = run({None: answer(job(1), job(2), job(3))})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, [r["id"] for r in rows]), ([(board.SEARCH, None)], ["1", "2", "3"]))
        self.assertIn("3 job(s) emitted", err)

    def test_set_aside_cancelled_closed_and_old(self):
        jobs = [job(1, cancelled=True), job(2, cancelled="True"), job(3, closing="19/12/2026"),
                job(4, closing="20/12/2026"), job(5, closing=None, added="/Date(1673830586081)/"),
                job(6, closing=None)]
        code, rows, err, _ = run({None: answer(*jobs)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["4", "6"]))
        self.assertIn("2 cancelled, 1 closed, 1 without a closing day posted more than 60 days ago", err)
        code, rows, _, _ = run({None: answer(*jobs)}, max_age=2000)
        self.assertEqual([r["id"] for r in rows], ["4", "5", "6"])

    def test_each_query_is_a_search_and_a_job_is_emitted_once(self):
        code, rows, err, sent = run({"nurse": answer(job(1), job(2)), "cook": answer(job(2), job(3))},
                                    query=["nurse", "cook"])
        self.assertEqual(code, 0, err)
        self.assertEqual([s[1] for s in sent], ["nurse", "cook"])
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3"])
        self.assertIn("1 met twice", err)

    def test_no_search_answered_dies(self):
        for ans in ((503, ""), (200, "<html>maintenance</html>")):
            code, rows, err, _ = run({None: ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("no search answered", err)

    def test_an_empty_answer_is_an_empty_board(self):
        code, rows, err, _ = run({None: answer()})
        self.assertEqual((code, rows), (0, []), err)

    def test_one_search_unanswered_of_two_is_partial(self):
        code, rows, err, _ = run({"nurse": answer(job(1))}, query=["nurse", "cook"])
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("1 of 2 search(es) answered", err)

    def test_a_job_that_does_not_read_is_partial_and_named(self):
        code, rows, err, _ = run({None: answer(job(1), job("x7"))})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("'x7'", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({None: answer(job(1), job(2), job(3))}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


class TheWire(unittest.TestCase):

    def test_post_goes_through_the_guard_and_sends_the_model_as_json(self):
        seen, gates = {}, []

        class Resp:
            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def getcode(self):
                return 200

            def read(self):
                return b'{"success": true, "data": []}'

        def urlopen(req, timeout=None):
            seen["req"] = req
            return Resp()

        with mock.patch.object(board, "gate", gates.append), mock.patch.object(board._gated, "urlopen", urlopen), \
                mock.patch.object(board.READER.pace, "wait", lambda: None):
            code, body = board.post(board.SEARCH, board.model("nurse"))
        self.assertEqual((code, gates), (200, [board.SEARCH]))
        req = seen["req"]
        self.assertEqual((req.get_method(), req.get_header("Content-type")), ("POST", "application/json; charset=utf-8"))
        self.assertEqual(json.loads(req.data)["Keyword"], "nurse")


class TheGuard(unittest.TestCase):

    def verdict(self, url, allowed):
        with mock.patch.object(board, "robots_allowed", lambda h, p, agents=(): {"allowed": allowed, "reason": "r"}), \
                contextlib.redirect_stderr(io.StringIO()):
            try:
                board.gate(url)
            except SystemExit as e:
                return e.code
        return 0

    def test_the_rules_then_this_host(self):
        self.assertEqual(self.verdict(board.SEARCH, True), 0)
        self.assertEqual(self.verdict(board.SEARCH, False), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict(board.SEARCH, None), board._adverts.EXIT_UNKNOWN)
        self.assertEqual(self.verdict("https://nt.gov.au/Home/Search", True), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict("http://jobs.nt.gov.au/Home/Search", True), board._adverts.EXIT_REFUSED)

    def test_the_reader_passes_through_it(self):
        self.assertIs(board.READER.gate, board.gate)


if __name__ == "__main__":
    unittest.main()
