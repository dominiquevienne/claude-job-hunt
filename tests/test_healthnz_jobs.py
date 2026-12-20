"""Health NZ Careers (#2571): one JSON answer with every vacancy, two forms of address, «01-Jan-2099» = ongoing."""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import healthnz_jobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)
T = board.TOOLS


def job(n=224845083, href=None, title="Radiologist", closes="18-Jan-2027", posted="07-Sep-2026", **kw):
    """One vacancy as the list writes it (2026-12-20)."""
    j = {"position": "<a href='…'>x</a>", "positionTitle": title, "occupation": "<OCCUPATION>", "exp1": "Clinical",
         "exp2": "Senior Medical Officers, Medical Officers and Fellows", "exp3": "Radiology",
         "jobtype": "Permanent Full time", "location": "Christchurch", "jobreference": "239544", "dateposted": posted,
         "closedate": closes, "agency": "Health New Zealand - Te Whatu Ora  Waitaha Canterbury", "island": "South Island",
         "region": "Canterbury", "district": "Christchurch", "timestamp": "2027-01-18T23:59:59+10:00",
         "href": href or f"jncustomsearch.viewFullSingle?in_organid=19739&amp;in_jnCounter={n}&amp;in_orderby=scoring desc,originaldate desc",
         "featured": "<FEATUREDJOB_YN>"}
    j.update(kw)
    return j


def answer(jobs, count=None):
    return 200, json.dumps({"RASP": {"BASE": [], "FILTER": [], "JOBS": [
        {"jobs": jobs, "total": [{"count": str(len(jobs) if count is None else count)}], "default": []}]}})


def run(answers, **kw):
    """`answers` maps the words of a pass (None for the whole list) to its answer."""
    sent = []

    def get(url):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        sent.append(q)
        return answers.get((q.get("in_skills") or [None])[0], (404, ""))

    a = dict(query=[], limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheRequest(unittest.TestCase):

    def test_the_list_as_the_results_page_asks_it(self):
        u = urllib.parse.urlsplit(board.list_url("mental health", usid="u-1"))
        self.assertEqual(f"{u.scheme}://{u.netloc}{u.path}", "https://jobs.tewhatuora.govt.nz/jobtools/"
                                                             "jn_search_xml.pr_get_jobad_search_filters")
        q = dict(urllib.parse.parse_qsl(u.query))
        self.assertEqual(q, {"in_organid": "19739", "in_usid": "u-1", "in_orderby": "dateinput desc", "in_jobdate": "All",
                             "in_exact_phrase_match": "Y", "in_maxrows": "50", "in_skills": "mental health"})
        self.assertNotIn("in_skills", dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(board.list_url()).query)))

    def test_each_pass_has_its_own_usid(self):
        a, b = (dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(board.list_url()).query))["in_usid"] for _ in "ab")
        self.assertNotEqual(a, b)


class TheRow(unittest.TestCase):

    def test_a_row_by_its_counter(self):
        r = board.row_of(job())
        self.assertEqual((r["id"], r["ledger_id"], r["url"]),
                         ("224845083", "healthnz_jobs:224845083",
                          T + "jncustomsearch.viewFullSingle?in_organid=19739&in_jnCounter=224845083"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"], r["country"]),
                         ("Radiologist", "Health New Zealand - Te Whatu Ora Waitaha Canterbury", "Christchurch", "Canterbury", "NZ"))
        self.assertEqual((r["posted"], r["closes"], r["employment_type"], r["reference"]),
                         ("2026-09-07", "2027-01-18", "Permanent Full time", "239544"))
        self.assertEqual((r["field"], r["tags"]), ("Senior Medical Officers, Medical Officers and Fellows",
                                                   ["Clinical", "Radiology", "South Island"]))

    def test_a_row_by_its_reference(self):
        r = board.row_of(job(href="/jobs/WHA00530"))
        self.assertEqual((r["id"], r["url"]), ("WHA00530", "https://jobs.tewhatuora.govt.nz/jobs/WHA00530"))
        r = board.row_of(job(href="/jobs/19739/KHJ-OT"))
        self.assertEqual((r["id"], r["url"]), ("19739/KHJ-OT", "https://jobs.tewhatuora.govt.nz/jobs/19739/KHJ-OT"))
        r = board.row_of(job(href="/jobs/HNZ-196`533"))
        self.assertEqual(r["url"], "https://jobs.tewhatuora.govt.nz/jobs/HNZ-196%60533")

    def test_an_address_that_is_neither(self):
        for h in ("/jobs/", "/jobs/a/b/c", "/jobs/a b", "https://elsewhere.example/jobs/X1", "jncustomsearch.viewFullSingle"
                  "?in_organid=1&in_jnCounterX=5", "jncustomsearch.viewFullSingle?in_organid=1&in_jnCounter=5x", "/jobs/x?y=1", "javascript:alert(1)"):
            self.assertIsNone(board.row_of(job(href=h)), h)
        self.assertIsNone(board.row_of(dict(job(), href="")))
        self.assertIsNone(board.row_of(dict(job(), href=None)))
        self.assertIsNone(board.row_of("not a dict"))

    def test_a_template_is_no_value(self):
        r = board.row_of(job(exp3="<MULTIH07C>", exp1="<MULTIH07A>", district="", agency="Te Matau a M&#257;ui"))
        self.assertEqual((r["tags"], r["place"], r["employer"]), (["South Island"], "Christchurch", "Te Matau a Māui"))
        self.assertIsNone(board.value("<OCCUPATION>"))
        self.assertEqual(board.value("<b>x</b>  y"), "x y")
        self.assertIsNone(board.value(None))
        self.assertIsNone(board.value(5))
        self.assertEqual(board.row_of(job(jobreference=239544))["reference"], None)

    def test_the_days(self):
        self.assertEqual(board.day("01-Feb-2027"), datetime.date(2027, 2, 1))
        for v in ("31-Feb-2027", "1-Feb-2027", "01-February-2027", "2027-02-01", "01-Feb-2027x", None):
            self.assertIsNone(board.day(v), v)
        self.assertIsNone(board.row_of(job(closes="")))
        self.assertIsNone(board.row_of(job(title=" ")))
        self.assertIsNone(board.row_of(job(posted="soon"))["posted"])

    def test_2099_is_ongoing(self):
        r = board.row_of(job(closes="01-Jan-2099"))
        self.assertEqual((r["closes"], r["tags"][-1]), (None, "Ongoing"))
        r = board.row_of(job(closes="01-Jul-2030"))
        self.assertEqual((r["closes"], "Ongoing" in r["tags"]), ("2030-07-01", False))

    def test_the_answer(self):
        self.assertEqual(board.jobs_of(answer([job()], 7)[1])[1], 7)
        for bad in ("", "<html>", "{}", '{"RASP": {"JOBS": []}}', '{"RASP": {"JOBS": [{"jobs": "x", "total": [{"count": "1"}]}]}}',
                    '{"RASP": {"JOBS": [{"jobs": [], "total": [{"count": "many"}]}]}}'):
            self.assertIsNone(board.jobs_of(bad), bad)


class TheRun(unittest.TestCase):

    def test_one_answer_is_the_whole_list(self):
        code, rows, err, sent = run({None: answer([job(1), job(2), job(href="/jobs/A1")])})
        self.assertEqual(code, 0, err)
        self.assertEqual((len(sent), [r["id"] for r in rows]), (1, ["1", "2", "A1"]))
        self.assertIn("the site states 3;", err)

    def test_an_answer_short_of_its_count_is_partial(self):
        code, rows, err, _ = run({None: answer([job(1)], 50)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("1 vacancies in the answer, 50 stated", err)

    def test_a_row_that_does_not_read_is_partial_and_named(self):
        code, rows, err, _ = run({None: answer([job(1), job(href="/elsewhere/BAD9")])})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("BAD9", err)

    def test_no_list_dies(self):
        for ans in ((503, ""), (200, "<html>maintenance</html>")):
            code, rows, err, _ = run({None: ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_a_stated_zero_is_an_empty_list(self):
        code, rows, err, _ = run({"zzz": answer([], 0)}, query=["zzz"])
        self.assertEqual((code, rows), (0, []), err)

    def test_a_closed_vacancy_is_set_aside_an_ongoing_one_kept(self):
        code, rows, err, _ = run({None: answer([job(1, closes="19-Dec-2026"), job(2, closes="20-Dec-2026"),
                                                job(3, closes="01-Jan-2099", posted="05-Jun-2024")])})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2", "3"]))
        self.assertIn("1 closed", err)

    def test_each_query_is_a_pass_and_a_vacancy_is_emitted_once(self):
        code, rows, err, sent = run({"nurse": answer([job(1), job(2)]), "midwife": answer([job(2), job(3)])},
                                    query=["nurse", "midwife"])
        self.assertEqual(code, 0, err)
        self.assertEqual(([q["in_skills"] for q in sent], len(rows)), ([["nurse"], ["midwife"]], 3))
        self.assertIn("1 met twice", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({None: answer([job(i) for i in range(5)])}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


class TheGuard(unittest.TestCase):

    def test_the_reader_is_on_this_host(self):
        self.assertEqual(board.READER.host, "jobs.tewhatuora.govt.nz")


if __name__ == "__main__":
    unittest.main()
