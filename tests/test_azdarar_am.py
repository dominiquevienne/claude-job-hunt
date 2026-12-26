"""Azdarar, Armenia (#2660): notice types 87 and 95 of the employment branch, read from the bodies of 2026-12-26."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import azdarar_am as board  # noqa: E402

FIX = os.path.join(HERE, "fixtures")
T87 = "https://azdarar.am/hy/public-announcement/search-result/?query=&announcement_type%5B%5D=87"
T87P2 = "https://azdarar.am/hy/public-announcement/search-result?announcement_type%5B0%5D=87&page=2"
T95 = "https://azdarar.am/hy/public-announcement/search-result/?query=&announcement_type%5B%5D=95"


def fixture(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


SEARCH, P1, P2, P95 = (fixture(f"azdarar-am-{n}.html") for n in ("search", "87-p1", "87-p2", "95"))


def site(**over):
    pages = {board.SEARCH: SEARCH, T87: P1, T87P2: P2, T95: P95}
    pages.update(over)
    return pages


def run(pages, query=(), max_pages=10, limit=None):
    """(rows, addresses asked, the note, exit code)."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, pages[url]) if pages.get(url) is not None else (404, "")

    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(query=list(query), pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return [json.loads(line) for line in out.getvalue().splitlines()], asked, err.getvalue(), code


class TheTwoTypesAreReadFromTheSearchPageAndTheirPager(unittest.TestCase):
    def test_seven_notices_in_four_requests(self):
        rows, asked, note, code = run(site())
        self.assertEqual(code, 0, note)
        self.assertEqual(asked, [board.SEARCH, T87, T87P2, T95])
        self.assertEqual(len(rows), 7)
        self.assertEqual([r["posted"] for r in rows], ["2026-12-17", "2026-12-17", "2026-12-16", "2026-12-15",
                                                       "2026-12-07", "2026-12-01", "2025-04-18"])
        self.assertIn("type 87: 6 notice(s), type 95: 1 notice(s)", note)
        self.assertIn("**7 notice(s) emitted**", note)

    def test_every_row_carries_the_run_contract(self):
        rows, *_ = run(site())
        for r in rows:
            for f in board.RUN_CONTRACT["fields"]:
                self.assertTrue(r.get(f), (f, r))
            self.assertEqual(r["country"], "AM")
            self.assertEqual(r["ledger_id"], f"azdarar-am:{r['id']}")
            self.assertEqual(r["url"], f"https://azdarar.am/hy/public-announcement/view/{r['id']}")

    def test_the_publisher_is_the_employer_and_the_type_a_tag(self):
        rows, *_ = run(site())
        self.assertEqual(rows[0]["employer"], "Ազգային ժողովի աշխատակազմ")
        self.assertEqual(rows[-1]["employer"], "Արդարադատության նախարարություն")
        self.assertEqual(rows[0]["tags"][0], board.TYPES["87"])
        self.assertEqual(rows[-1]["tags"], [board.TYPES["95"]])

    def test_a_cut_title_loses_its_dots_and_says_so(self):
        rows, *_ = run(site())
        self.assertIn(board.TITLE_CUT, rows[0]["tags"])
        self.assertFalse(rows[0]["title"].endswith("..."))
        self.assertTrue(rows[0]["title"].endswith("եվրաինտեգր"), rows[0]["title"])
        self.assertEqual(rows[-1]["title"], "Մրցույթ՝ քաղաքացիական ծառայության թափուր պաշտոնն զբաղեցնելու մասին")
        self.assertNotIn(board.TITLE_CUT, rows[-1]["tags"])

    def test_a_row_with_an_attachment_reads(self):
        rows, *_ = run(site(**{T95: None, T87P2: None}))
        self.assertEqual(rows[2]["posted"], "2026-12-16")          # its attachments cell is an icon, not text

    def test_the_other_types_are_said_to_be_left_out(self):
        _, asked, note, _ = run(site())
        self.assertIn("19 other type(s) of the employment branch are NOT read", note)
        self.assertIn("The list states no total", note)
        self.assertFalse([u for u in asked if "/view/" in u or "login" in u], asked)


class ThePagerIsFollowedOnlyForward(unittest.TestCase):
    def test_next_names_the_same_type_and_the_page_after(self):
        self.assertEqual(board.next_page(P1, "87", 1), T87P2)
        self.assertIsNone(board.next_page(P1, "95", 1))               # another type's pager
        self.assertIsNone(board.next_page(P1, "87", 2))               # not the page after
        self.assertIsNone(board.next_page(P2, "87", 2))               # «Նախորդ» only: the end

    def test_pages_bounds_the_walk_and_says_so(self):
        rows, asked, note, code = run(site(), max_pages=1)
        self.assertEqual(asked, [board.SEARCH, T87, T95])
        self.assertEqual(len(rows), 6)
        self.assertIn("--pages 1 reached (the pager names page 2)", note)
        self.assertEqual(code, 0)


class OnlyTheEmploymentBranchIsRead(unittest.TestCase):
    def test_type_87_under_another_branch_is_not_taken(self):
        other = SEARCH.replace("Աշխատանքի վերաբերյալ հայտարարություններ</span></span>", "Այլ</span></span>", 1)
        self.assertNotEqual(other, SEARCH)
        _, asked, note, code = run(site(**{board.SEARCH: other}))
        self.assertEqual(code, board._adverts.EXIT_BROKEN, note)
        self.assertEqual(asked, [board.SEARCH])

    def test_a_type_the_page_does_not_link_is_a_partial_run(self):
        no95 = SEARCH.replace("announcement_type%5B%5D=95", "announcement_type%5B%5D=9500", 1)
        rows, asked, note, code = run(site(**{board.SEARCH: no95}))
        self.assertEqual(code, board._adverts.EXIT_PARTIAL)
        self.assertNotIn(T95, asked)
        self.assertIn("type 95: not linked by the search page", note)
        self.assertEqual(len(rows), 6)

    def test_a_search_page_that_fails_is_not_an_empty_board(self):
        _, asked, note, code = run(site(**{board.SEARCH: None}))
        self.assertEqual(code, board._adverts.EXIT_BROKEN)
        self.assertIn("a misreading, not an empty board", note)


class WhatDoesNotRead(unittest.TestCase):
    def test_a_row_without_its_date_is_counted_not_emitted(self):
        broken = P95.replace("18.04.2025 16:07:09", "18.04.2025")
        rows, _, note, code = run(site(**{T95: broken}))
        self.assertEqual(code, board._adverts.EXIT_PARTIAL)
        self.assertEqual(len(rows), 6)
        self.assertIn("1 row(s) or page(s) that do not read", note)

    def test_a_row_short_of_a_cell_is_counted_not_emitted(self):
        cells = '<span class="list__result-table-content dib">'
        row = P95.index("<tr class=\"list__result-table-drow")
        first = P95.index(cells, row)                                  # the publisher's cell, dropped
        short = P95[:first] + P95[P95.index("</span>", first) + len("</span>"):]
        self.assertEqual(short.count(cells), P95.count(cells) - 1)
        rows, _, note, code = run(site(**{T95: short}))
        self.assertEqual((len(rows), code), (6, board._adverts.EXIT_PARTIAL))
        self.assertIn("1 row(s) or page(s) that do not read", note)

    def test_a_row_without_a_title_is_counted_not_emitted(self):
        title = "Մրցույթ՝ քաղաքացիական ծառայության թափուր պաշտոնն զբաղեցնելու մասին"
        self.assertEqual(P95.count(title), 1)
        rows, _, _, code = run(site(**{T95: P95.replace(title, "")}))
        self.assertEqual((len(rows), code), (6, board._adverts.EXIT_PARTIAL))

    def test_a_date_that_does_not_exist_is_counted(self):
        rows, _, _, code = run(site(**{T95: P95.replace("18.04.2025", "31.02.2025")}))
        self.assertEqual((len(rows), code), (6, board._adverts.EXIT_PARTIAL))

    def test_a_failed_page_stops_its_type_and_says_so(self):
        rows, asked, note, code = run(site(**{T87P2: None}))
        self.assertEqual(code, board._adverts.EXIT_PARTIAL)
        self.assertIn("type 87 page 2: HTTP 404", note)
        self.assertEqual(len(rows), 6)

    def test_a_notice_met_twice_is_emitted_once(self):
        rows, _, note, _ = run(site(**{T95: P1}))                     # page 1 of type 87 served again as type 95's
        self.assertEqual(len(rows), 6)
        self.assertIn("5 met twice", note)


class TheUsersWords(unittest.TestCase):
    def test_query_keeps_the_notices_that_carry_it(self):
        rows, _, note, _ = run(site(), query=["Պրոբացիայի"])
        self.assertEqual(len(rows), 2)
        self.assertIn("5 not carrying the words asked for", note)

    def test_limit(self):
        rows, *_ = run(site(), limit=3)
        self.assertEqual(len(rows), 3)


if __name__ == "__main__":
    unittest.main()
