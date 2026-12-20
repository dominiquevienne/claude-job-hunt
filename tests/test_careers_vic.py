"""Careers Vic (#2546): the Drupal list of the Victorian public sector, 15 cards a page, to the stated count."""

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

import careers_vic as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)


def card(slug="lifestyle-assistant-101014", title="Lifestyle Assistant", employer="Bendigo Health",
         work="Part-time", salary="Salary not specified", grade="Grade not specified",
         occupation="Health and allied health", place="Loddon Mallee - Greater Bendigo",
         closes="Sunday 10 January 2027"):
    """One card as the site writes it (2026-12-20)."""
    def d(k, v):
        return (f'<div class="job-searchResult-details"> <p><strong>{k}:</strong></p> <p>{v}</p> </div>'
                if v is not None else "")
    return ('<div class="views-row"><rpl-content class="job-searchResult"> <div class="job-searchResult-header"> '
            '<div class="job-searchResult-header__title"> '
            f'<a class="rpl-text-link rpl-u-focusable-inline" href="/job/{slug}"><h3>{title}</h3></a> '
            f'<p class="rpl-type-p-small rpl-u-margin-t-1" style="color: x">{employer}</p> </div> '
            '<div class=" flag-favourite-job "> <a href="/vpsc-dialog/login_favourite_jobs/1?destination">Favourite</a>'
            ' </div> </div> <div class="job-searchResult-detailsWrapper"> '
            + d("Work Type", work) + d("Salary", salary) + d("Grade", grade) + d("Occupation", occupation)
            + d("Location", place) + d("Applications close", closes)
            + ' </div> <div class="job-searchResult-description"><p>Call Jane Example on 0400 000 000 …</p></div>'
              '</rpl-content> </div>')


def page(cards, first=1, total=None):
    head = f'<div class="view-header"> Displaying {first} to {first + len(cards) - 1} of {total} results. </div>' \
        if total is not None else ""
    return 200, "<html>" + head + "".join(cards) + "</html>"


def ids(a, b):
    return [card(slug=f"job-{i}") for i in range(a, b)]


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=80, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


P0, P1, P2 = board.page_url(0), board.page_url(1), board.page_url(2)


class TheAddresses(unittest.TestCase):

    def test_the_pager_counts_from_zero_and_the_words_ride_along(self):
        self.assertEqual(P0, "https://www.careers.vic.gov.au/jobs?keywords=")
        self.assertEqual(P1, "https://www.careers.vic.gov.au/jobs?keywords=&page=1")
        self.assertEqual(board.page_url(3, "nurse unit"), "https://www.careers.vic.gov.au/jobs?keywords=nurse+unit&page=3")

    def test_the_count(self):
        self.assertEqual(board.total_of(page([], total="1,114")[1]), 1114)
        self.assertIsNone(board.total_of("<html>nothing</html>"))


class TheCard(unittest.TestCase):

    def test_a_full_card(self):
        r = board.row_of(card(salary="$100,000 - $120,000", grade="VPS 5", work="Fixed-term - Full-time"))
        self.assertEqual((r["id"], r["ledger_id"]), ("101014", "careers_vic:101014"))
        self.assertEqual(r["url"], "https://www.careers.vic.gov.au/job/lifestyle-assistant-101014")
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"], r["country"]),
                         ("Lifestyle Assistant", "Bendigo Health", "Loddon Mallee - Greater Bendigo", "Victoria", "AU"))
        self.assertEqual((r["closes"], r["posted"], r["employment_type"], r["field"], r["tags"]),
                         ("2027-01-10", None, "Fixed-term - Full-time", "Health and allied health", ["VPS 5"]))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (100000, 120000, "AUD", "YEAR"))

    def test_an_address_without_a_number_keeps_its_slug_as_id(self):
        r = board.row_of(card(slug="teacher-support-5-daysweek-niddrie"))
        self.assertEqual(r["id"], "teacher-support-5-daysweek-niddrie")

    def test_not_specified_is_none(self):
        r = board.row_of(card())
        self.assertEqual((r["salary_min"], r["salary_unit"], r["tags"]), (None, None, None))

    def test_only_a_yearly_range_is_pay(self):
        for said in ("$45.50 - $52.10", "$120,000", "From $90,000", "$120,000 - $100,000"):
            self.assertEqual(board.pay(said), (None, None), said)
        self.assertEqual(board.pay("$84,100 - $120,400"), (84100, 120400))

    def test_the_closing_day(self):
        self.assertEqual(board.closing("Thursday 1 January 2060"), "2060-01-01")
        self.assertEqual(board.closing("2 January 2027"), "2027-01-02")
        for said in ("Ongoing", "31 Febtober 2027", "", None):
            self.assertIsNone(board.closing(said))

    def test_a_card_without_address_title_or_closing_day_does_not_read(self):
        self.assertIsNone(board.row_of(card().replace('href="/job/', 'href="/other/')))
        self.assertIsNone(board.row_of(card(title=" ")))
        self.assertIsNone(board.row_of(card(closes="Ongoing")))
        self.assertIsNone(board.row_of(card(closes=None)))

    def test_the_summary_never_leaves(self):
        r = board._adverts.finish(board.row_of(card()))
        self.assertNotIn("0400", json.dumps(r))
        self.assertNotIn("Jane", json.dumps(r))


class TheRun(unittest.TestCase):

    def test_it_reads_to_the_stated_count(self):
        code, rows, err, sent = run({P0: page(ids(0, 15), 1, 20), P1: page(ids(15, 20), 16, 20)})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([P0, P1], 20))
        self.assertIn("stopped at the stated count", err)
        self.assertIn("the site states 20;", err)

    def test_a_count_that_ends_on_a_full_page_asks_no_more(self):
        code, rows, _, sent = run({P0: page(ids(0, 15), 1, 30), P1: page(ids(15, 30), 16, 30)})
        self.assertEqual((code, len(rows), sent), (0, 30, [P0, P1]))

    def test_an_empty_page_ends_the_pass(self):
        code, rows, err, sent = run({P0: page(ids(0, 15), 1, 99), P1: page([], 16, 99)})
        self.assertEqual((code, len(rows), len(sent)), (0, 15, 2))
        self.assertIn("a page without a job", err)

    def test_the_page_cap_holds(self):
        code, rows, err, sent = run({P0: page(ids(0, 15), 1, 900), P1: page(ids(15, 30), 16, 900)}, pages=2)
        self.assertEqual((code, len(rows), sent), (0, 30, [P0, P1]))
        self.assertIn("the page cap", err)

    def test_a_first_page_unread_dies(self):
        code, rows, err, _ = run({P0: (503, "")})
        self.assertEqual((code, rows), (2, []))
        self.assertIn("no page of the list read", err)
        code, _, _, _ = run({P0: (200, "<html>maintenance</html>")})
        self.assertEqual(code, 2)

    def test_a_stated_zero_is_an_empty_list_not_a_failure(self):
        code, rows, err, _ = run({board.page_url(0, "zzz"): page([], 1, 0)}, query=["zzz"])
        self.assertEqual((code, rows), (0, []), err)

    def test_a_later_page_unread_is_partial(self):
        code, rows, err, _ = run({P0: page(ids(0, 15), 1, 40), P1: (500, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 15))
        self.assertIn("page 2, HTTP 500", err)

    def test_a_card_that_does_not_read_is_partial_and_named(self):
        cards = ids(0, 2) + [card(slug="broken-7", closes="Ongoing")]
        code, rows, err, _ = run({P0: page(cards, 1, 3)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 2))
        self.assertIn("/job/broken-7", err)

    def test_a_closed_job_is_set_aside(self):
        cards = [card(slug="a-1", closes="Saturday 19 December 2026"), card(slug="a-2", closes="Sunday 20 December 2026")]
        code, rows, err, _ = run({P0: page(cards, 1, 2)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2"]))
        self.assertIn("1 closed", err)

    def test_each_query_is_a_pass_and_a_job_is_emitted_once(self):
        q1, q2 = board.page_url(0, "nurse"), board.page_url(0, "teacher")
        code, rows, err, sent = run({q1: page(ids(0, 2), 1, 2), q2: page(ids(1, 3), 1, 2)}, query=["nurse", "teacher"])
        self.assertEqual(code, 0, err)
        self.assertEqual(sent, [q1, q2])
        self.assertEqual([r["id"] for r in rows], ["0", "1", "2"])
        self.assertIn("1 met twice", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({P0: page(ids(0, 5), 1, 5)}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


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
        self.assertEqual(self.verdict(P0, True), 0)
        self.assertEqual(self.verdict(P0, False), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict(P0, None), board._adverts.EXIT_UNKNOWN)

    def test_another_host_is_never_sent(self):
        self.assertEqual(self.verdict("https://careers.vic.gov.au.example/jobs", True), board._adverts.EXIT_REFUSED)
        self.assertEqual(self.verdict("http://www.careers.vic.gov.au/jobs", True), board._adverts.EXIT_REFUSED)

    def test_the_reader_passes_through_it(self):
        self.assertIs(board.READER.gate, board.gate)


if __name__ == "__main__":
    unittest.main()
