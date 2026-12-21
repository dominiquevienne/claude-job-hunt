"""Civil Service Council of Mongolia (#2589): the list to its `count`, a position open while its registration is."""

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

import csc_mn as board  # noqa: E402

NOW = datetime.datetime(2026, 12, 20, 13, 50, tzinfo=datetime.timezone.utc)
U = "59e39c8f-a5ab-47d4-b404-431dc316186a"


def uid(i):
    return f"{i:08x}-a5ab-47d4-b404-431dc316186a"


def pos(ident=U, name="Эрчим хүч хариуцсан мэргэжилтэн", entity="Төв аймгийн засаг даргын тамгын газар",
        start="2026-12-10T01:00:00.000Z", end="2026-12-23T09:00:00.000Z", exam="2026-12-28T01:00:00.000Z",
        is_open=True, status="PUBLISHED", staff=1, **kw):
    """One position as the list writes it (2026-12-20)."""
    p = {"id": ident, "organization_unit": None, "position_code": "2422-12", "position_name": name,
         "employment_type": "Гүйцэтгэх", "gov_category": "Төрийн захиргааны алба", "job_category": "Дэс түшмэл",
         "job_sub_category": None, "jobgrade": "ТЗ-8", "number_of_staff": staff, "is_open": is_open,
         "created_date": "2026-12-10T03:06:49.416Z",
         "instruction": {"id": "4391e4c8", "title": "ГҮЙЦЭТГЭХ ДЭС ТҮШМЭЛ", "status_id": status,
                         "register_start_date": start, "register_end_date": end, "exam_start_date": exam},
         "masEntity": {"id": "e82a", "name": entity, "sector": {"id": "02001046", "name": "Төв аймаг дахь салбар зөвлөл"}},
         "masDepartment": {"id": "936a", "name": "Хөрөнгө оруулалтын хэлтэс"}}
    p.update(kw)
    return p


def answer(rows, count=None):
    return 200, json.dumps({"count": len(rows) if count is None else count, "rows": rows})


def many(a, b, **kw):
    return [pos(ident=uid(i), **kw) for i in range(a, b)]


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=20, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, now=NOW)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


P = board.page_url


class TheRow(unittest.TestCase):

    def test_a_full_position(self):
        r = board.row_of(pos())
        self.assertEqual((r["id"], r["ledger_id"], r["url"], r["country"]),
                         (U, f"csc_mn:{U}", f"https://se.csc.gov.mn/view/{U}", "MN"))
        self.assertEqual((r["title"], r["employer"], r["employment_type"], r["field"]),
                         ("Эрчим хүч хариуцсан мэргэжилтэн", "Төв аймгийн засаг даргын тамгын газар", "Гүйцэтгэх", "Дэс түшмэл"))
        self.assertEqual((r["posted"], r["closes"], r["open"]), ("2026-12-10", "2026-12-23", True))
        self.assertEqual(r["tags"], ["Төрийн захиргааны алба", "ТЗ-8", "2422-12", "Хөрөнгө оруулалтын хэлтэс",
                                     "Төв аймаг дахь салбар зөвлөл", "ГҮЙЦЭТГЭХ ДЭС ТҮШМЭЛ", "exam 2026-12-28"])

    def test_days_are_read_in_ulaanbaatar(self):
        r = board.row_of(pos(start="2026-12-09T17:00:00.000Z", end="2026-12-23T16:30:00.000Z", exam="2026-12-27T16:00:00Z"))
        self.assertEqual((r["posted"], r["closes"]), ("2026-12-10", "2026-12-24"))
        self.assertIn("exam 2026-12-28", r["tags"])

    def test_postponed_and_several_posts(self):
        r = board.row_of(pos(status="POSTPONEMENT", staff=3))
        self.assertEqual(r["tags"][-2:], ["postponed", "3 posts"])
        self.assertNotIn("1 posts", board.row_of(pos(staff=1))["tags"])

    def test_an_id_with_a_suffix(self):
        self.assertEqual(board.row_of(pos(ident=U + "-1"))["id"], U + "-1")

    def test_a_position_that_does_not_read(self):
        for bad in (pos(ident="x"), pos(ident="zz" + U), pos(ident=U + "-1234"), pos(name=5), pos(instruction="x"), pos(ident=None), pos(name=" "), pos(entity=None),
                    pos(end=None), pos(end="2026-12-23"), pos(instruction=None), pos(masEntity="x"), "x"):
            self.assertIsNone(board.row_of(bad), bad if isinstance(bad, str) else bad.get("id"))
        self.assertIsNone(board.row_of(pos(start="soon"))["posted"])
        self.assertNotIn("exam", " ".join(board.row_of(pos(exam=None))["tags"]))

    def test_the_answer(self):
        self.assertEqual(board.page_of(answer([pos()], 6257)[1])[1], 6257)
        for bad in ("", "<html>", "{}", '{"rows": "x", "count": 1}', '{"rows": [], "count": "many"}', "[]"):
            self.assertIsNone(board.page_of(bad), bad)

    def test_the_address(self):
        self.assertEqual(P(3), "https://se.csc.gov.mn/api/v1/portal/job_position/list?offset=3&limit=500")


class TheRun(unittest.TestCase):

    def test_it_reads_to_the_count_and_keeps_the_open_ones(self):
        first = many(0, 500)
        first[0] = pos(ident=uid(0), end="2026-12-20T13:49:00.000Z")            # ended a minute ago
        first[1] = pos(ident=uid(1), end="2026-12-20T13:51:00.000Z")            # ends in a minute: open
        first[2] = pos(ident=uid(2), is_open=False)
        code, rows, err, sent = run({P(1): answer(first, 520), P(2): answer(many(500, 520), 520)})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([P(1), P(2)], 518))
        self.assertNotIn(uid(0), [r["id"] for r in rows])
        self.assertIn(uid(1), [r["id"] for r in rows])
        self.assertIn("1 closed, 1 withdrawn", err)
        self.assertIn("the site states 520;", err)
        self.assertNotIn("open", rows[0])
        self.assertNotIn("_ends", rows[0])

    def test_a_count_on_a_full_page_asks_no_more(self):
        code, rows, _, sent = run({P(1): answer(many(0, 500), 500)})
        self.assertEqual((code, len(rows), sent), (0, 500, [P(1)]))

    def test_an_empty_page_ends(self):
        code, rows, err, _ = run({P(1): answer(many(0, 500), 9000), P(2): answer([], 9000)})
        self.assertEqual((code, len(rows)), (0, 500))
        self.assertIn("a page without a position", err)

    def test_the_page_cap_short_of_the_count_is_partial(self):
        code, rows, err, sent = run({P(1): answer(many(0, 500), 9000)}, pages=1)
        self.assertEqual((code, len(rows), len(sent)), (board._adverts.EXIT_PARTIAL, 500, 1))
        self.assertIn("the page cap", err)

    def test_a_first_page_unread_dies(self):
        for ans in ((503, ""), (200, "<html/>")):
            code, rows, err, _ = run({P(1): ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_a_later_page_unread_is_partial(self):
        code, rows, err, _ = run({P(1): answer(many(0, 500), 900), P(2): (502, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 500))
        self.assertIn("page 2, HTTP 502", err)

    def test_a_position_that_does_not_read_is_partial_and_named(self):
        code, rows, err, _ = run({P(1): answer([pos(ident=uid(1)), pos(ident="BAD-ONE")])})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("BAD-ONE", err)

    def test_an_open_flag_that_is_not_true_is_withdrawn(self):
        code, rows, err, _ = run({P(1): answer([pos(ident=uid(1), is_open=None), pos(ident=uid(2))])})
        self.assertEqual((code, [r["id"] for r in rows]), (0, [uid(2)]))
        self.assertIn("1 withdrawn", err)

    def test_the_count_is_the_first_page_s(self):
        code, rows, err, sent = run({P(1): answer(many(0, 500), 520), P(2): answer(many(500, 520), 9000)})
        self.assertEqual((code, sent, len(rows)), (0, [P(1), P(2)], 520), err)

    def test_a_position_met_twice(self):
        code, rows, err, _ = run({P(1): answer([pos(), pos()])})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_query_is_matched_here(self):
        rows_ = [pos(ident=uid(1), name="Хуулийн мэргэжилтэн"), pos(ident=uid(2), name="Нягтлан бодогч"),
                 pos(ident=uid(3), name="Ахлах ажилтан", masDepartment={"name": "Хуулийн хэлтэс"})]
        code, rows, err, sent = run({P(1): answer(rows_)}, query=["хуулийн"])
        self.assertEqual((code, sorted(r["id"] for r in rows), sent), (0, [uid(1), uid(3)], [P(1)]))
        self.assertIn("1 not matching --query", err)
        code, rows, _, _ = run({P(1): answer(rows_)}, query=["засаг"])
        self.assertEqual(len(rows), 3)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({P(1): answer(many(0, 5))}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


class TheGuard(unittest.TestCase):

    def test_the_reader_is_on_this_host(self):
        self.assertEqual(board.READER.host, "se.csc.gov.mn")


if __name__ == "__main__":
    unittest.main()
