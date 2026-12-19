"""Jobs-Arab, Syria and Yemen sections (#2504), and the age the list writes instead of a day («منذ 5 أيام»)."""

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

import jobs_arab as board  # noqa: E402

TODAY = datetime.date(2026, 12, 19)


def card(n, section="ye", when="<strong>10 ديسمبر</strong> <span class=\"year\">2026</span>", cls="job"):
    """The shape of a card on 2026-12-19; `when` is the inside of `job-date` as the page writes it."""
    return (f'<li class="{cls}">\n<div class="job-details">\n<h2 class="job-title">\n'
            f'<a href="https://www.jobs-arab.com/{section}/jobs/{n}/">مطلوب محاسب {n}</a>\n</h2>\n</div>\n'
            f'<div class="job-location"><strong>صنعاء</strong></div>\n'
            f'        <div class="job-date">\n{when}\n            </div>\n        </li>')


def ago(said):
    """The relative form, verbatim from the Yemen list on 2026-12-19."""
    return f'<span class="year">منذ</span><strong>{said}</strong>'


def run(pages, section, days=60):
    sent = []

    def get(url):
        sent.append(url)
        got = pages.get(url, (404, ""))
        return got if isinstance(got, tuple) else (200, got)

    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(section=section, days=days, limit=None), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


B = board.BASE


class TheAge(unittest.TestCase):
    def test_the_forms_seen_on_2026_12_19_read_as_days(self):
        for said, day in (("5 أيام", "2026-12-14"), ("3 أيام", "2026-12-16"), ("6 أيام", "2026-12-13"),
                          ("يوم", "2026-12-18"), ("يومين", "2026-12-17")):
            with self.subTest(said=said):
                self.assertEqual(board.cards(card(1, when=ago(said)), "ye", TODAY)[0]["posted"], day)

    def test_hours_are_today_and_weeks_are_seven_days(self):
        self.assertEqual(board.ago("3 ساعات", TODAY), TODAY)
        self.assertEqual(board.ago("ساعة", TODAY), TODAY)
        self.assertEqual(board.ago("أسبوعين", TODAY), datetime.date(2026, 12, 5))
        self.assertEqual(board.ago("3 أسابيع", TODAY), datetime.date(2026, 11, 28))

    def test_an_unknown_age_stays_undated_and_is_counted(self):
        self.assertIsNone(board.ago("قليل", TODAY))
        self.assertIsNone(board.ago("5 قرون", TODAY), "a number with an unknown unit is no date")
        code, rows, err, _ = run({B + board.SECTIONS["ye"][1]: card(1, when=ago("قليل")) + card(2)}, "ye")
        self.assertEqual([r["id"] for r in rows], ["2"])
        self.assertIn("1 undated", err)

    def test_an_absolute_day_still_reads(self):
        self.assertEqual(board.cards(card(1), "ye", TODAY)[0]["posted"], "2026-12-10")

    def test_a_card_aged_in_days_is_emitted_not_dropped(self):
        code, rows, err, _ = run({B + board.SECTIONS["ye"][1]: card(1, when=ago("5 أيام"))}, "ye")
        self.assertEqual(([r["posted"] for r in rows], code), (["2026-12-14"], 0))
        self.assertIn("0 undated", err)


class TheSections(unittest.TestCase):
    def test_yemen_reads_its_country_list(self):
        _, rows, _, sent = run({B + board.SECTIONS["ye"][1]: card(7)}, "ye")
        self.assertEqual(sent, ["https://www.jobs-arab.com/ye/job-location/%D8%A7%D9%84%D9%8A%D9%85%D9%86/"])
        self.assertEqual((rows[0]["ledger_id"], rows[0]["country"]), ("jobs_arab:ye:7", "YE"))

    def test_syria_reads_its_section_root_and_its_pager(self):
        root = card(9, section="sy") + '<a href="https://www.jobs-arab.com/sy/page/2/">2</a>'
        _, rows, _, sent = run({B + "/sy/": root, B + "/sy/page/2/": card(8, section="sy")}, "sy")
        self.assertEqual(sent, [B + "/sy/", B + "/sy/page/2/"])
        self.assertEqual([(r["ledger_id"], r["country"]) for r in rows], [("jobs_arab:sy:9", "SY"), ("jobs_arab:sy:8", "SY")])

    def test_a_card_of_another_section_is_not_read(self):
        self.assertEqual(board.cards(card(1, section="sy"), "ye", TODAY), [])


if __name__ == "__main__":
    unittest.main()
