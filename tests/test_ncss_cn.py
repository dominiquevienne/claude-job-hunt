"""ncss.cn (#2530): one pass per province, 5 pages of 20 at most; the login answer is the cap, not a fault."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import ncss_cn as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)
NOON = 1797652800000  # 2026-12-19 04:00 UTC, 12:00 in Beijing
DAY = 86400000
LOGIN = {"flag": False, "global": [{"type": 0, "des": "请登录后查看", "refs": []}], "errors": [], "data": None}


def job(n, name="数据分析师", when=NOON, low=8.0, high=12.0, rec="北京某科技有限公司", pinned=0, area="北京"):
    return {"jobName": name, "jobId": f"Job{n:06d}xyz", "publishDate": when, "lowMonthPay": low, "highMonthPay": high,
            "recName": rec, "areaCodeName": area, "recProperty": "民营企业", "degreeName": "本科及以上",
            "major": "专业不限", "sortPriority": pinned}


def page(jobs, count=None):
    return (200, json.dumps({"flag": True, "global": [], "errors": [], "data": {
        "list": jobs, "pagenation": {"count": len(jobs) if count is None else count, "total": 10, "limit": 20}}}))


def full(start, count=200, when=NOON):
    return page([job(start + i, when=when) for i in range(20)], count)


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], area=["11"], max_age=60, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


def u(page_no, area="11", words=None):
    return board.list_url(area, words, page_no)


class TheJobs(unittest.TestCase):
    def test_a_job_reads_whole(self):
        code, rows, _, _ = run({u(1): page([job(1)])})
        self.assertEqual(code, 0)
        r = rows[0]
        self.assertEqual((r["source"], r["country"], r["id"], r["ledger_id"]),
                         ("ncss-cn", "CN", "Job000001xyz", "ncss-cn:Job000001xyz"))
        self.assertEqual(r["url"], "https://www.ncss.cn/student/jobs/Job000001xyz/detail.html")
        self.assertEqual((r["title"], r["employer"], r["region"], r["posted"]),
                         ("数据分析师", "北京某科技有限公司", "北京", "2026-12-19"))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (8000, 12000, "CNY", "MONTH"))
        self.assertEqual(r["tags"], ["民营企业", "本科及以上", "专业不限"])

    def test_negotiable_pay_is_no_pay_at_all(self):
        _, rows, _, _ = run({u(1): page([job(1, low=0.0, high=0.0)])})
        self.assertEqual((rows[0]["salary_min"], rows[0]["salary_max"], rows[0]["salary_currency"],
                          rows[0]["salary_unit"]), (None, None, None, None))

    def test_the_day_is_beijings(self):
        # 2026-12-18 17:00 UTC is already the 19th in Beijing
        _, rows, _, _ = run({u(1): page([job(1, when=NOON - 11 * 3600000)])})
        self.assertEqual(rows[0]["posted"], "2026-12-19")

    def test_hong_kong_is_its_own_country(self):
        _, rows, _, _ = run({u(1, "81"): page([job(1, area="香港")])}, area=["81"])
        self.assertEqual(rows[0]["country"], "HK")

    def test_a_job_without_a_usable_id_is_counted_not_emitted(self):
        bad = dict(job(2), jobId="../x")
        code, rows, err, _ = run({u(1): page([job(1), bad])})
        self.assertEqual(([r["id"] for r in rows], code), (["Job000001xyz"], board._adverts.EXIT_PARTIAL))
        self.assertIn("1 job(s) and 0 page(s) that do not read", err)


class ThePasses(unittest.TestCase):
    def test_every_province_by_default(self):
        _, _, err, sent = run({}, area=[])
        self.assertEqual(len(sent), 34)
        self.assertIn("34 pass(es) over 34 province(s)", err)

    def test_an_unknown_province_is_refused_before_any_request(self):
        code, _, err, sent = run({}, area=["99"])
        self.assertEqual((code, sent), (board._adverts.EXIT_BROKEN, []))
        self.assertIn("'99'", err)

    def test_five_full_pages_are_the_cap_and_no_sixth_is_asked(self):
        answers = {u(p): full(p * 100) for p in range(1, 6)}
        code, rows, err, sent = run(answers)
        self.assertEqual((code, len(rows), len(sent)), (0, 100, 5))
        self.assertIn("**1 pass(es) stopped at the 100 jobs", err)

    def test_five_full_pages_of_all_there_is_are_not_capped(self):
        answers = {u(p): full(p * 100, count=100) for p in range(1, 6)}
        _, rows, err, _ = run(answers)
        self.assertEqual(len(rows), 100)
        self.assertIn("**0 pass(es) stopped", err)

    def test_the_login_answer_is_the_cap_not_a_fault(self):
        code, rows, err, _ = run({u(1): full(100), u(2): (200, json.dumps(LOGIN))})
        self.assertEqual((code, len(rows)), (0, 20))
        self.assertIn("**1 pass(es) stopped", err)
        self.assertIn("0 page(s) that do not read", err)

    def test_a_refusal_without_the_login_words_is_a_fault(self):
        other = dict(LOGIN, **{"global": [{"type": 0, "des": "系统繁忙"}]})
        code, _, err, _ = run({u(1): full(100), u(2): (200, json.dumps(other))})
        self.assertEqual(code, board._adverts.EXIT_PARTIAL)
        self.assertIn("**0 pass(es) stopped", err)

    def test_a_short_page_ends_the_pass(self):
        _, _, _, sent = run({u(1): page([job(1)]), u(2): full(100)})
        self.assertEqual(sent, [u(1)])

    def test_an_old_job_ends_the_pass(self):
        old = job(99, when=NOON - 90 * DAY)
        _, rows, err, sent = run({u(1): page([job(i) for i in range(19)] + [old], 200), u(2): full(100)})
        self.assertEqual((len(rows), sent), (19, [u(1)]))
        self.assertIn("1 posted before 2026-10-21", err)

    def test_an_old_pinned_job_does_not_end_the_pass(self):
        old = job(99, when=NOON - 90 * DAY, pinned=1792565919)
        _, rows, _, sent = run({u(1): page([old] + [job(i) for i in range(19)], 200), u(2): page([job(500)])})
        self.assertEqual((len(rows), sent), (20, [u(1), u(2)]))

    def test_a_job_met_twice_is_emitted_once(self):
        code, rows, err, _ = run({u(1): page([job(1)]), u(1, "12"): page([job(1), job(2)])}, area=["11", "12"])
        self.assertEqual(([r["id"] for r in rows], code), (["Job000001xyz", "Job000002xyz"], 0))
        self.assertIn("1 already met in another pass", err)

    def test_a_province_that_does_not_read_makes_the_run_partial(self):
        code, rows, _, _ = run({u(1): page([job(1)]), u(1, "12"): (503, "")}, area=["11", "12"])
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))

    def test_nothing_read_anywhere_is_a_misreading(self):
        code, rows, err, _ = run({u(1): (200, "<html>")}, area=["11", "12"])
        self.assertEqual((code, rows), (board._adverts.EXIT_BROKEN, []))
        self.assertIn("a misreading, not an empty board", err)

    def test_limit_stops_the_emission(self):
        _, rows, _, _ = run({u(1): page([job(i) for i in range(5)])}, limit=2)
        self.assertEqual(len(rows), 2)


class TheQuery(unittest.TestCase):
    def test_the_words_go_to_the_server_one_pass_each(self):
        answers = {u(1, words="数据"): page([job(1)]), u(1, words="教师"): page([job(2, name="理化学科教师")])}
        _, rows, _, sent = run(answers, query=["数据", "教师"])
        self.assertEqual(sent, [u(1, words="数据"), u(1, words="教师")])
        self.assertEqual(len(rows), 2)
        self.assertIn("jobName=%E6%95%B0%E6%8D%AE", sent[0])

    def test_the_employers_name_answers_the_words_too(self):
        _, rows, _, _ = run({u(1, words="数据"): page([job(1, name="歌手管理", rec="快斧数据科技")])}, query=["数据"])
        self.assertEqual([r["title"] for r in rows], ["歌手管理"])

    def test_a_job_the_server_sent_without_the_words_is_set_aside(self):
        _, rows, err, _ = run({u(1, words="数据"): page([job(1, name="教师", rec="某中学")])}, query=["数据"])
        self.assertEqual(rows, [])
        self.assertIn("1 not carrying the words asked for", err)

    def test_an_empty_query_is_refused_before_any_request(self):
        code, _, _, sent = run({}, query=["--"])
        self.assertEqual((code, sent), (board._adverts.EXIT_BROKEN, []))


if __name__ == "__main__":
    unittest.main()
