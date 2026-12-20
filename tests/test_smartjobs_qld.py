"""SmartJobs (#2547): the Queensland Government's search form, a public POST, 20 results a page to the count."""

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

import smartjobs_qld as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)


def item(n=222709387, ref=None, title="Registered Nurse (Orthopaedics)", employer="Queensland Health",
         kind="Fixed Term Temporary Part-time", place="Gold Coast,Logan - Beaudesert", grade="Nurse Grade 5",
         sal=("77250", "97991"), closes=("2027-01-24", "24-Jan-2027")):
    """One result as the site writes it (2026-12-20)."""
    href = f"/jobs/{ref}" if ref else \
        f"jncustomsearch.viewFullSingle?in_organid=14904&amp;in_jnCounter={n}&amp;in_orderby=DATEINPUT"
    s1, s2 = sal
    cl = (f'<time class="date-closes" datetime="{closes[0]}T23:59:59+10:00"> closes {closes[1]}</time>'
          if closes else "")
    return (f'<!--Summary Body org 14093--> <li> <h3> <A HREF="{href}" onMouseOver="x"><span class="result-title">'
            f'<strong>{title}</strong>, {employer}</span></a> <span class="type">{kind}</span> </h3> '
            f'<ul class="location"> <li><strong class="locality">{place}</strong></li> </ul> '
            '<div class="search-description"> Call Jane Example on 0400 000 000 </div> '
            f'<div class="meta"> <strong class="grade">{grade}</strong> <span class="salary"> <script>\n\t\t\t\t'
            f"sal1 =  '{s1}';\n\t\t\t\tsal2 =  '{s2}';\n\t\t\t\tsal3 =  '2961.00';\n</script> </span> {cl} </div> </li> ")


def page(items, first=1, total=None):
    head = (f'<h2 class="resultset-title">Displaying search results <strong> {first}&ndash;{first + len(items) - 1}'
            f'</strong> of <strong>{total}</strong> matching jobs</h2>') if total is not None else ""
    return 200, f'<html>{head}<ol class="search-results jobs">{"".join(items)}</ol></html>'


def many(a, b):
    return [item(n=1000 + i) for i in range(a, b)]


def run(answers, **kw):
    """`answers` maps (url, in_pg or None, in_skills) to an answer."""
    sent = []

    def send(url, fields):
        key = (url, fields.get("in_pg"), fields.get("in_skills"))
        sent.append(key)
        return answers.get(key, (404, ""))

    a = dict(query=[], pages=100, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), send=send, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


F, N = board.FIRST, board.NEXT


class TheRequest(unittest.TestCase):

    def test_the_first_page_posts_the_form(self):
        url, f = board.request(0, "nurse")
        self.assertEqual(url, "https://smartjobs.qld.gov.au/jobtools/jncustomsearch.searchResults")
        self.assertEqual(f, {"in_organid": "14904", "in_orderby": "DATEINPUT", "in_skills": "nurse"})

    def test_a_next_page_posts_the_pager(self):
        url, f = board.request(3, None, 1821)
        self.assertEqual(url, "https://smartjobs.qld.gov.au/jobtools/jncustomsearch.searchAction")
        self.assertEqual((f["in_pg"], f["in_nav"], f["in_totalrows"], f["in_skills"], f["in_summary"]),
                         ("60", "next_set", "1821", "", "S"))


class TheResult(unittest.TestCase):

    def test_a_full_result(self):
        r = board.row_of(item())
        self.assertEqual((r["id"], r["ledger_id"]), ("222709387", "smartjobs_qld:222709387"))
        self.assertEqual(r["url"], "https://smartjobs.qld.gov.au/jobtools/jncustomsearch.viewFullSingle"
                                   "?in_organid=14904&in_jnCounter=222709387")
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"]),
                         ("Registered Nurse (Orthopaedics)", "Queensland Health", "Gold Coast, Logan - Beaudesert",
                          "Queensland"))
        self.assertEqual((r["employment_type"], r["tags"], r["closes"], r["posted"]),
                         ("Fixed Term Temporary Part-time", ["Nurse Grade 5"], "2027-01-24", None))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (77250, 97991, "AUD", "YEAR"))

    def test_the_reference_address(self):
        r = board.row_of(item(ref="QLD-526440CAP-23"))
        self.assertEqual((r["id"], r["url"]), ("QLD-526440CAP-23", "https://smartjobs.qld.gov.au/jobs/QLD-526440CAP-23"))

    def test_ongoing_is_no_closing_day(self):
        r = board.row_of(item(closes=("2049-12-31", "Ongoing")))
        self.assertEqual((r["closes"], r["tags"]), (None, ["Nurse Grade 5", "ongoing"]))
        self.assertIsNone(board.row_of(item(closes=None))["closes"])

    def test_pay_only_as_a_yearly_range(self):
        for sal in (("", ""), ("77250", ""), ("97991", "77250"), ("0", "0"), ("-5", "90000"), ("<SAL1>", "<SAL2>")):
            r = board.row_of(item(sal=sal))
            self.assertEqual((r["salary_min"], r["salary_max"], r["salary_unit"]), (None, None, None), sal)

    def test_a_result_without_address_or_title_does_not_read(self):
        self.assertIsNone(board.row_of(item().replace("viewFullSingle", "viewOther")))
        self.assertIsNone(board.row_of(item(ref="../admin")))
        self.assertIsNone(board.row_of(item(title=" ")))

    def test_the_summary_never_leaves(self):
        out = json.dumps(board._adverts.finish(board.row_of(item())))
        self.assertNotIn("0400", out)
        self.assertNotIn("Jane", out)

    def test_the_count_and_the_list(self):
        self.assertEqual(board.total_of(page([], total="1,821")[1]), 1821)
        self.assertIsNone(board.total_of("<html/>"))
        self.assertIsNone(board.items_of("<html>no list</html>"))
        self.assertEqual(board.items_of(page([])[1]), [])


class TheRun(unittest.TestCase):

    def test_it_reads_to_the_stated_count(self):
        code, rows, err, sent = run({(F, None, ""): page(many(0, 20), 1, 25), (N, "20", ""): page(many(20, 25), 21, 25)})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([(F, None, ""), (N, "20", "")], 25))
        self.assertIn("the site states 25;", err)

    def test_a_count_that_ends_on_a_full_page_asks_no_more(self):
        code, rows, _, sent = run({(F, None, ""): page(many(0, 20), 1, 40), (N, "20", ""): page(many(20, 40), 21, 40)})
        self.assertEqual((code, len(rows), len(sent)), (0, 40, 2))

    def test_a_short_page_before_the_last_is_named(self):
        code, rows, err, _ = run({(F, None, ""): page(many(0, 9), 1, 30), (N, "20", ""): page(many(9, 19), 21, 30)})
        self.assertEqual((code, len(rows)), (0, 19))
        self.assertIn("(page:results): 1:9", err)
        self.assertNotIn("2:10", err)

    def test_an_empty_page_ends_the_pass(self):
        code, rows, err, _ = run({(F, None, ""): page(many(0, 20), 1, 99), (N, "20", ""): page([], 21, 99)})
        self.assertEqual((code, len(rows)), (0, 20))
        self.assertIn("a page without a job", err)

    def test_the_page_cap_holds(self):
        code, rows, err, sent = run({(F, None, ""): page(many(0, 20), 1, 900), (N, "20", ""): page(many(20, 40), 21, 900)},
                                    pages=2)
        self.assertEqual((code, len(rows), len(sent)), (0, 40, 2))
        self.assertIn("the page cap", err)

    def test_a_first_page_unread_dies(self):
        code, rows, err, _ = run({(F, None, ""): (503, "")})
        self.assertEqual((code, rows), (2, []))
        self.assertIn("no page of the search read", err)
        code, _, _, _ = run({(F, None, ""): (200, "<html>maintenance</html>")})
        self.assertEqual(code, 2)

    def test_a_stated_zero_is_an_empty_list(self):
        code, rows, err, _ = run({(F, None, "zzz"): page([], 1, 0)}, query=["zzz"])
        self.assertEqual((code, rows), (0, []), err)

    def test_a_later_page_without_its_list_is_partial(self):
        code, rows, err, _ = run({(F, None, ""): page(many(0, 20), 1, 40), (N, "20", ""): (200, "<html>error</html>")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 20))
        self.assertIn("page 2, HTTP 200, no result list", err)

    def test_a_result_that_does_not_read_is_partial_and_named(self):
        bad = item(title=" ").replace("222709387", "777")
        code, rows, err, _ = run({(F, None, ""): page(many(0, 2) + [bad], 1, 3)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 2))
        self.assertIn("in_jnCounter=777", err)

    def test_a_closed_job_is_set_aside(self):
        items = [item(n=1, closes=("2026-12-19", "19-Dec-2026")), item(n=2, closes=("2026-12-20", "20-Dec-2026"))]
        code, rows, err, _ = run({(F, None, ""): page(items, 1, 2)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2"]))
        self.assertIn("1 closed", err)

    def test_each_query_is_a_pass_and_a_job_is_emitted_once(self):
        code, rows, err, sent = run({(F, None, "nurse"): page(many(0, 2), 1, 2), (F, None, "cook"): page(many(1, 3), 1, 2)},
                                    query=["nurse", "cook"])
        self.assertEqual(code, 0, err)
        self.assertEqual([s[2] for s in sent], ["nurse", "cook"])
        self.assertEqual(len(rows), 3)
        self.assertIn("1 met twice", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({(F, None, ""): page(many(0, 5), 1, 5)}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


class TheWire(unittest.TestCase):

    def test_post_goes_through_the_guard_and_sends_the_form(self):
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
                return b"<html/>"

        def urlopen(req, timeout=None):
            seen["req"] = req
            return Resp()

        with mock.patch.object(board, "gate", gates.append), mock.patch.object(board._gated, "urlopen", urlopen), \
                mock.patch.object(board.READER.pace, "wait", lambda: None):
            code, body = board.post(*board.request(1, "nurse", 40))
        self.assertEqual((code, body, gates), (200, "<html/>", [N]))
        self.assertEqual(seen["req"].get_method(), "POST")
        self.assertEqual(dict(urllib.parse.parse_qsl(seen["req"].data.decode()))["in_pg"], "20")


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
        self.assertEqual(self.verdict(F, True), 0)
        self.assertEqual(self.verdict(F, False), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict(F, None), board._adverts.EXIT_UNKNOWN)

    def test_another_host_is_never_sent(self):
        self.assertEqual(self.verdict("https://www.qld.gov.au/jobs", True), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict("http://smartjobs.qld.gov.au/jobtools/x", True), board._adverts.EXIT_REFUSED)

    def test_the_reader_passes_through_it(self):
        self.assertIs(board.READER.gate, board.gate)


if __name__ == "__main__":
    unittest.main()
