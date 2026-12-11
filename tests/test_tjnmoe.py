"""Taiwan's teaching posts in higher education (#2291). The rows have the shape read on 2026-12-11, with invented names.

The host is paused for this project's own sessions: this file cuts the network itself, for a run of this file alone (#2356).
"""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import socket
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import _robots  # noqa: E402
import tjnmoe as m  # noqa: E402

LEFT = []      # what tried to leave
_cuts = []


def _cut(name):
    def f(*a, **k):
        LEFT.append(name)
        raise OSError(f"the test's cut: {name}")
    return f


def setUpModule():
    for obj, name in ((socket, "getaddrinfo"), (socket, "create_connection"), (socket.socket, "connect"), (_robots, "_fetch"), (m.S, "get")):
        p = mock.patch.object(obj, name, _cut(name))
        p.start()
        _cuts.append(p)


def tearDownModule():
    while _cuts:
        _cuts.pop().stop()
    if LEFT:
        raise AssertionError(f"tried to leave: {LEFT}")


def notice(n, posted="2026/12/11", closes="2027/01/05", title="專任教師1名", unit="範例大學人事室"):
    """One notice as the page writes it: a row for a wide screen, then the same one for a telephone."""
    def cells(kind):
        return "".join(f'<td class="{kind}">{x}</td>' for x in (unit, title, "臺南市仁德區", posted, closes))
    link = f'<td><a class="pointer" href="/EduJin/Opening/Detail?num={n}"><i></i></a></td>'
    return (f'<tr class="listColor">\n  {cells("col-md-2 col-lg-2 md-show")}{link}</tr>\n'
            f'<tr class="listColor">\n  {cells("md-hide")}{link}</tr>\n')


def page(numbers, total, **k):
    return f'<table>{"".join(notice(n, **k) for n in numbers)}</table><div>第 1 - 20 筆，共 {total} 筆</div>'


def run(*pages, wanted=0, slow=(), max_age=60):
    """`pages`: the bodies served in turn; a number is the HTTP code served in place of one. `slow`: the pages that take 91 seconds."""
    asked, rests, now, out, err, code = [], [], [0.0], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append((url, now[0]))
        now[0] += 91 if len(asked) in slow else 80
        p = pages[len(asked) - 1]
        return (p, "") if isinstance(p, int) else (200, p)

    def sleep(s):
        rests.append(s)
        now[0] += s
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(pages=wanted, max_age=max_age), get=get, today=datetime.date(2026, 12, 11), sleep=sleep, clock=lambda: now[0])
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked, rests


class ANoticeIsReadOnce(unittest.TestCase):
    def test_the_second_copy_of_each_row_is_not_a_second_notice(self):
        got, err, code, _, _ = run(page(range(1, 4), 3))
        self.assertEqual(([r["id"] for r in got], code), (["1", "2", "3"], 0))
        self.assertIn("0 seen twice, 0 row(s) did not read", err)

    def test_the_year_of_the_republic_is_read(self):
        got = run(page([1], 1, posted="0115/11/30", closes="0116/02/01"))[0]
        self.assertEqual((got[0]["posted"], got[0]["closes"]), ("2026-11-30", "2027-02-01"))
        self.assertEqual(m.a_day("2026/12/11"), "2026-12-11")

    def test_a_closed_notice_is_counted_and_not_emitted(self):
        got, err, code, _, _ = run(page([1], 1, closes="2026/12/10"))
        self.assertEqual((got, code), ([], 0))
        self.assertIn("1 closed by", err)

    def test_no_contact_is_emitted(self):
        r = run(page([1], 1, title="專任教師 02-2345-6789 kyoshi@example.org", unit="範例大學 someone@example.org"))[0][0]
        for x in ("2345", "example.org"):
            self.assertNotIn(x, json.dumps(r, ensure_ascii=False))
        self.assertEqual(r["contacts_withheld"], True)

    def test_a_row_without_its_day_makes_a_part(self):
        self.assertEqual(run(page([1], 1, posted=""))[::2][:2], ([], 6))


class TheListIsWholeOrSaidToBeAPart(unittest.TestCase):
    ONE, TWO = page(range(1, 21), 45), page(range(21, 41), 45)

    def test_whole_with_a_rest_after_each_answer(self):
        got, err, code, asked, rests = run(self.ONE, self.TWO, page(range(41, 46), 45))
        self.assertEqual((len(got), code, rests), (45, 0, [10.0, 10.0]))
        self.assertEqual([u for u, _ in asked], [m.LIST, m.LIST + "?page=2", m.LIST + "?page=3"])
        self.assertEqual([t for _, t in asked], [0, 90, 180], "each answer takes 80 seconds here: the 10 seconds come after it")
        self.assertNotIn("A PART", err)

    def test_a_failed_page_stops_the_run_and_both_numbers_are_said(self):
        for failed in (500, 0, "<html>maintenance</html>"):
            got, err, code, asked, _ = run(self.ONE, failed, page(range(41, 46), 45))
            self.assertEqual((len(got), code, len(asked)), (20, 6, 2), failed)
            self.assertIn("A PART of the list: 20 read of 45 stated; page 2 did not come", err)

    def test_a_page_over_90_seconds_is_read_and_is_the_last_one_asked(self):
        got, err, code, asked, _ = run(self.ONE, self.TWO, slow=(2,))
        self.assertEqual((len(got), code, len(asked)), (40, 6, 2))
        self.assertIn("40 read of 45 stated; page 2 took 91 seconds", err)
        self.assertEqual(run(page([1], 1), slow=(1,))[2], 0, "nothing was left to ask: the list is whole")

    def test_every_page_came_and_the_count_is_short(self):
        """The case of 2026-12-11: 449 read, 453 stated."""
        got, err, code, _, _ = run(self.ONE, self.TWO, page([41], 45))
        self.assertEqual((len(got), code), (41, 6))
        self.assertIn("A PART of the list: 41 read of 45 stated; every page asked came", err)

    def test_the_last_total_is_the_one_compared(self):
        got, err, code, _, _ = run(self.ONE, self.TWO, page([41], 41))
        self.assertEqual((len(got), code), (41, 0))
        self.assertIn("states 45 on the first page and 41 on the last one read", err)

    def test_a_notice_seen_twice_does_not_stand_for_one_that_was_not_read(self):
        got, err, code, _, _ = run(self.ONE, page(range(20, 40), 45), page(range(40, 45), 45))
        self.assertEqual((len(got), code), (44, 6))
        self.assertIn("1 seen twice", err)

    def test_a_first_page_that_does_not_read_is_not_an_empty_board(self):
        for first in (403, "<html>", page([], 45)):
            self.assertEqual(run(first)[::2][:2], ([], 6), first)
        self.assertEqual(run(page([], 0))[::2][:2], ([], 0))

    def test_a_number_of_pages_asked_for_is_not_a_failure(self):
        got, err, code, asked, _ = run(self.ONE, self.TWO, wanted=1)
        self.assertEqual((len(got), code, len(asked)), (20, 0, 1))
        self.assertIn("not the whole list", err)
        self.assertNotIn("A PART", err)


if __name__ == "__main__":
    unittest.main()
