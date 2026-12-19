"""iJob.am (#2511): the one listing call, the age read as a day, and the run that says what it left unread."""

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

import ijob_am as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def card(n, title="QA Engineer", age="Posted 2 days ago", company="SnoopGame", place="Yerevan", slug=None,
         cls="job_listing job-type-fulltime job_listing_category-gaming"):
    """The shape of a card in the `html` of the answer on 2026-12-19."""
    slug = slug or f"job-{n}"
    co = f"<strong>{company}</strong>" if company is not None else ""
    return (f'<li id="job_listing-{n}" class="{cls}" >\n'
            f'\t<a href="https://ijob.am/jobs/{slug}/" class="job_listing-clickbox"></a>\n'
            f'\t\t<div class="job_listing-about">\n'
            f'\t\t\t<div class="job_listing-position job_listing__column">\n'
            f'\t\t\t\t<h3 class="job_listing-title">{title}</h3>\n'
            f'\t\t\t\t<div class="job_listing-company">\n\t\t\t\t\t{co} </div>\n\t\t\t</div>\n'
            f'\t\t\t<div class="job_listing-location job_listing__column">\n'
            f'\t\t\t\t<a class="google_map_link" href="http://maps.google.com/maps?q=x">{place}</a>\t\t\t</div>\n'
            f'\t\t\t<ul class="job_listing-meta job_listing__column">\n'
            f'\t\t\t\t\t<li class="job_listing-type job-type fulltime">Full Time</li>\n'
            f'\t\t\t\t<li class="job_listing-date">{age}</li>\n'
            f'\t\t\t\t\t\t\t</ul>\n\t\t</div>\n\t</li>\n')


def answer(*cards, pages=1, found=True):
    return json.dumps({"found_jobs": found, "showing": "", "max_num_pages": pages, "html": "".join(cards)})


def run(body, code=200, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return code, body

    a = dict(query=[], max_age=60, per_page=600, limit=None)
    a.update(kw)
    out, err, exit_code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            exit_code = e.code or 0
    return exit_code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheAge(unittest.TestCase):
    def test_the_forms_seen_on_2026_12_19(self):
        for said, day in (("Posted 10 hours ago", "2026-12-19"), ("Posted 1 day ago", "2026-12-18"),
                          ("Posted 3 days ago", "2026-12-16"), ("Posted 1 week ago", "2026-12-12"),
                          ("Posted 2 weeks ago", "2026-12-05"), ("Posted 2 months ago", "2026-10-20")):
            with self.subTest(said=said):
                self.assertEqual(board.posted(said, TODAY), day)

    def test_a_and_an_are_one(self):
        self.assertEqual(board.posted("Posted a day ago", TODAY), "2026-12-18")
        self.assertEqual(board.posted("Posted an hour ago", TODAY), "2026-12-19")

    def test_another_form_is_no_date(self):
        for said in ("Posted yesterday", "Posted 3 decades ago", "2 days ago", "",
                     "Reposted 2 days ago", "Posted 2 days ago, updated 1 hour ago"):
            with self.subTest(said=said):
                self.assertIsNone(board.posted(said, TODAY))


class TheCall(unittest.TestCase):
    def test_one_call_newest_first_with_the_size_asked(self):
        _, _, _, sent = run(answer(card(1)), per_page=250)
        self.assertEqual(sent, ["https://ijob.am/jm-ajax/get_listings/?per_page=250&orderby=date&order=DESC"])

    def test_a_card_reads_whole(self):
        code, rows, _, _ = run(answer(card(100099426, slug="qa-engineer-10")))
        r = rows[0]
        self.assertEqual(code, 0)
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["employment_type"],
                          r["posted"], r["country"], r["tags"]),
                         ("ijob-am:100099426", "https://ijob.am/jobs/qa-engineer-10/", "QA Engineer", "SnoopGame",
                          "Yerevan", "Full Time", "2026-12-17", "AM", ["gaming"]))

    def test_a_card_without_an_employer_still_reads(self):
        _, rows, _, _ = run(answer(card(1, company=None)))
        self.assertIsNone(rows[0]["employer"])

    def test_an_old_job_is_set_aside(self):
        _, rows, err, _ = run(answer(card(1), card(2, age="Posted 3 months ago")))
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("1 posted more than 60 days ago", err)

    def test_an_undated_job_is_emitted_and_counted(self):
        _, rows, err, _ = run(answer(card(1, age="Posted yesterday")))
        self.assertEqual((len(rows), rows[0]["posted"]), (1, None))
        self.assertIn("1 without a date", err)

    def test_the_query_filters(self):
        _, rows, _, _ = run(answer(card(1, title="Accountant"), card(2, title="Driver")), query=["accountant"])
        self.assertEqual([r["id"] for r in rows], ["1"])

    def test_a_repeated_card_is_emitted_once(self):
        _, rows, _, _ = run(answer(card(1), card(1)))
        self.assertEqual(len(rows), 1)


class WhatIsLeftUnread(unittest.TestCase):
    def test_more_pages_and_a_fresh_oldest_job_is_partial(self):
        code, rows, err, _ = run(answer(card(1), card(2, age="Posted 2 weeks ago"), pages=3))
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 2))
        self.assertIn("jobs were left unread", err)

    def test_more_pages_past_the_window_is_whole(self):
        code, _, err, _ = run(answer(card(1), card(2, age="Posted 3 months ago"), pages=3))
        self.assertEqual(code, 0)
        self.assertNotIn("left unread", err)

    def test_one_page_is_whole(self):
        code, _, _, _ = run(answer(card(1), pages=1))
        self.assertEqual(code, 0)


class AMisreading(unittest.TestCase):
    def test_a_refusal_is_no_empty_board(self):
        code, rows, err, _ = run("<html>", code=403)
        self.assertEqual((code, rows), (board._adverts.EXIT_BROKEN, []))
        self.assertIn("HTTP 403", err)

    def test_a_page_that_is_not_json_is_no_empty_board(self):
        code, _, err, _ = run("<!DOCTYPE html><title>Job Vacancies in Armenia</title>")
        self.assertEqual(code, board._adverts.EXIT_BROKEN)
        self.assertIn("a misreading", err)

    def test_jobs_named_but_no_card_read_is_a_changed_markup(self):
        code, _, err, _ = run(answer('<li class="other">x</li>'))
        self.assertEqual(code, board._adverts.EXIT_BROKEN)
        self.assertIn("markup has changed", err)

    def test_no_job_at_all_is_an_empty_board(self):
        code, rows, _, _ = run(answer(found=False))
        self.assertEqual((code, rows), (0, []))

    def test_a_card_without_a_title_is_counted_and_the_rest_reads(self):
        code, rows, err, _ = run(answer(card(1, title=""), card(2)))
        self.assertEqual((code, [r["id"] for r in rows]), (board._adverts.EXIT_PARTIAL, ["2"]))
        self.assertIn("1 card(s) that do not read", err)


if __name__ == "__main__":
    unittest.main()
