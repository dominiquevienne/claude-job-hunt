"""APSJobs (#2543): the site's own Aura search, page by page; the contact officer never leaves."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
import urllib.parse
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import apsjobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)
FW = "ZjkyMTR4bndvTWpXNFdfN1kxVEkxdzdQNGVGdW05cG5QWGMteGxFREp0ZFExNS4zLjE2MDEx"
APP = "1949_-_8mAkZlBYjSO_uANnd2IA"
# The two ids as the page `/s/` writes them, in the address of its own script (2026-12-20).
ROOT_PAGE = ('<script src="/s/sfsites/l/%7B%22mode%22%3A%22PROD%22%2C%22app%22%3A%22siteforce%3AcommunityApp%22%2C'
             f'%22fwuid%22%3A%22{FW}%22%2C%22loaded%22%3A%7B%22APPLICATION%40markup%3A%2F%2Fsiteforce%3A'
             f'communityApp%22%3A%22{APP}%22%7D%7D/bootstrap.js"></script>')
NAME, PHONE, MAIL = "Heather Example", "0466 452 599", "jobs.officer@example.gov.au"


def job(ident="a05OY00000SNk5FYAT", title="Director", posted="2026-12-17", closes="2027-01-24", low=151938.0,
        high=176530.0, contacts=True, **more):
    """One `jobListings` record as the site sends it (2026-12-20), contact officer included."""
    j = {"jobId": ident, "jobName": title, "departmentName": "Department of Agriculture, Fisheries and Forestry",
         "jobLocation": "Canberra ACT", "jobPostedDate": posted, "jobCloseDate": closes, "jobType": "Full-Time;Part-Time",
         "jobStatus": "Ongoing;Non-Ongoing", "jobClassification": "Executive Level 2", "jobCategory": "Policy",
         "jobSalaryFrom": low, "jobSalaryTo": high, "jobDescription": "<p>Why <strong>YOU</strong> matter</p>",
         "recordType": "Live_Vacancy_Notice", "status": "Live"}
    if contacts:
        j.update(jobContact=NAME, jobContactPhone=PHONE, jobContactEmail=MAIL)
    j.update(more)
    return j


def answer(jobs, count, state="SUCCESS"):
    return (200, json.dumps({"actions": [{"id": "1;a", "state": state, "returnValue": {
        "returnValue": {"jobListingCount": count, "jobListings": jobs, "newOffset": len(jobs)}}, "error": []}]}))


def ident(n):
    return f"a05OY00000SN{n:06d}"


def sent_filter(fields):
    """The `filter` the request carried, as a dict."""
    action = json.loads(fields["message"])["actions"][0]["params"]
    return json.loads(action["params"]["filter"].split("&requested=")[0])


def run(answers, root=(200, ROOT_PAGE), **kw):
    """`answers` maps (offset, words) to an answer; a pair not mapped answers 404."""
    got, sent = [], []

    def get(url):
        got.append(url)
        return root

    def send(url, fields):
        f = sent_filter(fields)
        sent.append((url, f["offset"], f["searchString"]))
        return answers.get((f["offset"], f["searchString"]), (404, ""))

    a = dict(query=[], pages=40, max_age=60, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, send=send, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), got, sent


class TheContext(unittest.TestCase):

    def test_both_ids_are_read_in_the_page(self):
        self.assertEqual(board.context_of(ROOT_PAGE), (FW, APP))

    def test_a_page_without_them_gives_none(self):
        self.assertIsNone(board.context_of("<html>maintenance</html>"))
        self.assertIsNone(board.context_of(ROOT_PAGE.replace("fwuid", "fwXid")))
        self.assertIsNone(board.context_of(ROOT_PAGE.replace("APPLICATION", "COMPONENT")))


class TheRequest(unittest.TestCase):

    def test_it_names_the_class_the_method_and_the_ids(self):
        f = board.form((FW, APP), 30, "data")
        p = json.loads(f["message"])["actions"][0]["params"]
        self.assertEqual((p["classname"], p["method"]), ("aps_jobSearchController", "retrieveJobListings"))
        flt = sent_filter(f)
        self.assertEqual((flt["offset"], flt["searchString"], flt["offsetIsLimit"]), (30, "data", False))
        self.assertEqual(sorted(flt), sorted(board.FILTER))
        ctx = json.loads(f["aura.context"])
        self.assertEqual((ctx["fwuid"], ctx["loaded"]["APPLICATION@markup://siteforce:communityApp"]), (FW, APP))
        self.assertEqual(f["aura.pageURI"], "/s/job-search")

    def test_no_words_send_null(self):
        self.assertIsNone(sent_filter(board.form((FW, APP), 0))["searchString"])


class TheAnswer(unittest.TestCase):

    def test_a_success_gives_the_jobs_and_the_count(self):
        self.assertEqual(board.page_of(answer([job()], 559)[1]), ([job()], 559))

    def test_what_is_not_a_search_answer_gives_none(self):
        self.assertIsNone(board.page_of(answer([job()], 1, state="ERROR")[1]))
        self.assertIsNone(board.page_of('*/{"event":{"descriptor":"markup://aura:clientOutOfSync"}}/*'))
        self.assertIsNone(board.page_of(json.dumps({"actions": [{"state": "SUCCESS", "returnValue": {
            "returnValue": {"jobListings": []}}}]})))
        self.assertIsNone(board.page_of(json.dumps({"actions": [{"state": "SUCCESS", "returnValue": {
            "returnValue": {"jobListings": {}, "jobListingCount": 1}}}]})))
        self.assertIsNone(board.page_of(""))
        self.assertIsNone(board.page_of(answer([job()], "559")[1]))


class TheRecord(unittest.TestCase):

    def test_a_full_record(self):
        r = board.row_of(job())
        self.assertEqual(r["url"], "https://www.apsjobs.gov.au/s/job-details?Id=a05OY00000SNk5FYAT")
        self.assertEqual(r["ledger_id"], "apsjobs:a05OY00000SNk5FYAT")
        self.assertEqual((r["title"], r["employer"], r["place"], r["country"]),
                         ("Director", "Department of Agriculture, Fisheries and Forestry", "Canberra ACT", "AU"))
        self.assertEqual((r["posted"], r["closes"], r["field"]), ("2026-12-17", "2027-01-24", "Policy"))
        self.assertEqual(r["employment_type"], "Full-Time, Part-Time")
        self.assertEqual(r["tags"], ["Ongoing", "Non-Ongoing", "Executive Level 2"])
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (151938, 176530, "AUD", "YEAR"))
        self.assertEqual(r["description_chars"], len("Why YOU matter"))

    def test_the_contact_officer_is_named_never_carried(self):
        r = board.row_of(job(selectionCriteriaEmail="panel@example.gov.au"))
        self.assertEqual(r["withheld_fields"], ["contact:name", "contact:phone", "contact:email",
                                                "selection_criteria:email"])
        out = json.dumps(board._adverts.finish(r))
        for v in (NAME, PHONE, MAIL, "panel@example.gov.au"):
            self.assertNotIn(v, out)
        self.assertTrue(board._adverts.finish(r)["contacts_withheld"])

    def test_an_empty_contact_is_not_declared(self):
        r = board.row_of(job(contacts=False, jobContact="", jobContactPhone=None))
        self.assertEqual(r["withheld_fields"], [])
        self.assertFalse(board._adverts.finish(r)["contacts_withheld"])

    def test_a_name_alone_is_declared_and_is_not_a_contact(self):
        r = board.row_of(job(contacts=False, jobContact=NAME))
        self.assertEqual(r["withheld_fields"], ["contact:name"])
        self.assertNotIn("contacts_withheld", r)
        self.assertTrue(board.row_of(job(contacts=False, jobContactPhone=PHONE))["contacts_withheld"])

    def test_no_pay_is_none(self):
        r = board.row_of(job(low=0.0, high=None))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (None, None, None, None))
        self.assertEqual(board.row_of(job(low="n/a", high=90000.0))["salary_min"], None)

    def test_a_record_without_id_title_or_day_does_not_read(self):
        for bad in (job(ident="a05/../x"), job(ident=""), job(title="  "), job(posted="17/12/2026"), job(posted=None),
                    "not a record"):
            self.assertIsNone(board.row_of(bad))

    def test_a_closing_day_that_does_not_read_is_none(self):
        self.assertIsNone(board.row_of(job(closes="soon"))["closes"])


class TheRun(unittest.TestCase):

    def test_the_page_root_comes_first_then_one_post_a_page_to_the_stated_count(self):
        p1 = [job(ident=ident(i)) for i in range(15)]
        p2 = [job(ident=ident(i)) for i in range(15, 20)]
        code, rows, err, got, sent = run({(0, None): answer(p1, 20), (15, None): answer(p2, 20)})
        self.assertEqual(code, 0, err)
        self.assertEqual(got, [board.ROOT])
        self.assertEqual(sent, [(board.AURA, 0, None), (board.AURA, 15, None)])
        self.assertEqual(len(rows), 20)
        self.assertIn("stopped at the stated count", err)
        self.assertIn("the site states 20;", err)

    def test_a_count_that_ends_on_a_full_page_asks_no_more(self):
        p1 = [job(ident=ident(i)) for i in range(15)]
        p2 = [job(ident=ident(i)) for i in range(15, 30)]
        code, rows, err, _, sent = run({(0, None): answer(p1, 30), (15, None): answer(p2, 30)})
        self.assertEqual((code, len(rows), len(sent)), (0, 30, 2), err)

    def test_an_empty_page_ends_the_pass(self):
        p1 = [job(ident=ident(i)) for i in range(15)]
        code, rows, err, _, sent = run({(0, None): answer(p1, 40), (15, None): answer([], 40)})
        self.assertEqual((code, len(rows), len(sent)), (0, 15, 2))
        self.assertIn("an empty page", err)

    def test_the_page_cap_holds(self):
        full = {(o, None): answer([job(ident=ident(o + i)) for i in range(15)], 300) for o in range(0, 300, 15)}
        code, rows, err, _, sent = run(full, pages=2)
        self.assertEqual((code, len(rows), len(sent)), (0, 30, 2))
        self.assertIn("the page cap", err)

    def test_a_root_without_the_ids_dies_before_any_post(self):
        code, rows, err, _, sent = run({(0, None): answer([job()], 1)}, root=(200, "<html>maintenance</html>"))
        self.assertEqual((code, rows, sent), (2, [], []))
        self.assertIn("no Aura build id", err)
        code, _, _, _, sent = run({(0, None): answer([job()], 1)}, root=(503, ROOT_PAGE))
        self.assertEqual((code, sent), (2, []))

    def test_a_first_page_unread_dies(self):
        code, rows, err, _, _ = run({(0, None): (200, "<html>error</html>")})
        self.assertEqual((code, rows), (2, []))
        self.assertIn("no page of the search read", err)

    def test_a_later_page_unread_is_partial_and_keeps_the_first(self):
        p1 = [job(ident=ident(i)) for i in range(15)]
        code, rows, err, _, _ = run({(0, None): answer(p1, 40), (15, None): (500, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 15))
        self.assertIn("page 2, HTTP 500", err)

    def test_a_record_that_does_not_read_is_partial(self):
        code, rows, _, _, _ = run({(0, None): answer([job(ident=ident(1)), job(ident="bad")], 2)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))

    def test_an_old_job_still_open_is_emitted_and_the_pass_reads_on(self):
        p1 = [job(ident=ident(1), posted="2023-07-05", closes="2027-03-01"),
              job(ident=ident(2), posted="2026-12-01")]
        code, rows, _, _, _ = run({(0, None): answer(p1, 2)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, [ident(1), ident(2)]))

    def test_a_closed_job_and_an_old_job_without_closing_day_are_set_aside(self):
        p1 = [job(ident=ident(1), closes="2026-12-19"), job(ident=ident(2), closes="2026-12-20"),
              job(ident=ident(3), posted="2026-09-01", closes=None), job(ident=ident(4), posted="2026-12-01", closes=None)]
        code, rows, err, _, _ = run({(0, None): answer(p1, 4)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, [ident(2), ident(4)]))
        self.assertIn("1 closed, 1 without a closing day", err)

    def test_each_query_is_a_pass_sent_to_the_site_and_a_job_is_emitted_once(self):
        both = job(ident=ident(1))
        code, rows, err, _, sent = run({(0, "data"): answer([both, job(ident=ident(2))], 2),
                                        (0, "policy"): answer([both], 1)}, query=["data", "policy"])
        self.assertEqual(code, 0, err)
        self.assertEqual([s[2] for s in sent], ["data", "policy"])
        self.assertEqual([r["id"] for r in rows], [ident(1), ident(2)])
        self.assertIn("1 met twice", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, got, sent = run({}, query=["  "])
        self.assertEqual((code, got, sent), (2, [], []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _, _ = run({(0, None): answer([job(ident=ident(i)) for i in range(5)], 5)}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))

    def test_no_contact_reaches_the_output(self):
        _, rows, _, _, _ = run({(0, None): answer([job(ident=ident(i)) for i in range(3)], 3)})
        out = json.dumps(rows)
        for v in (NAME, PHONE, MAIL):
            self.assertNotIn(v, out)
        self.assertTrue(all(r["contacts_withheld"] for r in rows))


class TheWire(unittest.TestCase):

    def test_post_goes_through_the_guard_and_sends_a_form(self):
        seen = {}

        class Resp:
            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def getcode(self):
                return 200

            def read(self):
                return b'{"ok":1}'

        def urlopen(req, timeout=None):
            seen["req"] = req
            return Resp()

        gates = []
        with mock.patch.object(board, "gate", gates.append), mock.patch.object(board._gated, "urlopen", urlopen), \
                mock.patch.object(board.READER.pace, "wait", lambda: None):
            code, body = board.post(board.AURA, board.form((FW, APP), 0))
        self.assertEqual((code, body, gates), (200, '{"ok":1}', [board.AURA]))
        self.assertEqual(seen["req"].get_method(), "POST")
        sent = dict(urllib.parse.parse_qsl(seen["req"].data.decode()))
        self.assertEqual(sorted(sent), ["aura.context", "aura.pageURI", "aura.token", "message"])


class TheGuard(unittest.TestCase):

    def verdict(self, url, allowed):
        err = io.StringIO()
        with mock.patch.object(board, "robots_allowed", lambda h, p, agents=(): {"allowed": allowed, "reason": "r"}), \
                contextlib.redirect_stderr(err):
            try:
                board.gate(url)
            except SystemExit as e:
                return e.code
        return 0

    def test_the_rules_decide_on_this_host(self):
        self.assertEqual(self.verdict(board.AURA, True), 0)
        self.assertEqual(self.verdict(board.AURA, False), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict(board.AURA, None), board._adverts.EXIT_UNKNOWN)

    def test_another_host_is_never_sent(self):
        self.assertEqual(self.verdict("https://apsjobs.gov.au.example/s/", True), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict("http://www.apsjobs.gov.au/s/", True), board._adverts.EXIT_REFUSED)

    def test_the_reader_passes_through_it(self):
        self.assertIs(board.READER.gate, board.gate)


if __name__ == "__main__":
    unittest.main()
