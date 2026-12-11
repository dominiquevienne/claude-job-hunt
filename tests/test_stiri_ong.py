import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import stiri_ong as P  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
# A card of the list, VERBATIM from 2026-12-10, its extract shortened.
CARD = '''<div class="news ">
				<div class="newsHead">
				<h4 id="12239">
					<a href="https://www.stiri.ong/anunturi-ale-organizatiilor/angajari/project-manager-educational--teach-for-romania">Project Manager Educational - Teach for Romania</a>
				</h4></div>
				<div class="newsDate"><span>18 Nov 2026</span></div>
				<div class="newsBody">Rolul este full time, in Timisoara. Contact: ana@ong.ro</div>
			</div>'''


def card(n, date="18 Nov 2026", title="Project Manager Educational - Teach for Romania"):
    return CARD.replace("12239", str(n)).replace("18 Nov 2026", date).replace(">Project Manager Educational - Teach for Romania<", f">{title}<")


class TwoListPagesAtMostAndNothingElse(unittest.TestCase):
    """#2246: the terms forbid sending more requests than a person could."""

    def run_(self, *pages):
        asked, pages = [], list(pages)

        def get(url):
            asked.append(url)
            r = pages.pop(0)
            return r if isinstance(r, tuple) else (200, r)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(argparse.Namespace(), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_record_holds_no_extract(self):
        rows, _, code, _ = self.run_(CARD + card(1, "01 Jan 2026"))
        self.assertEqual((rows, code), ([{
            "source": "stiri_ong", "country": "RO", "ledger_id": "stiri_ong:12239", "id": "12239",
            "url": "https://www.stiri.ong/anunturi-ale-organizatiilor/angajari/project-manager-educational--teach-for-romania",
            "title": "Project Manager Educational - Teach for Romania", "kind": "job", "posted": "2026-11-18"}], 0))

    def test_never_a_third_page_and_it_is_said(self):
        _, line, _, asked = self.run_(card(1), card(2), card(3))
        self.assertEqual(asked, [P.LIST, P.LIST + "?page=2"])
        self.assertIn("later pages may hold more", line)

    def test_the_second_page_is_not_asked_once_an_old_notice_is_met(self):
        rows, line, _, asked = self.run_(card(1) + card(2, "10 Oct 2026"))
        self.assertEqual((len(asked), len(rows)), (1, 1))
        self.assertIn("1 posted more than 60 days ago", line)
        self.assertNotIn("later pages", line)

    def test_sixty_days_is_kept_and_sixty_one_is_not(self):
        self.assertEqual([r["id"] for r in self.run_(card(1, "11 Oct 2026") + card(2, "10 Oct 2026"))[0]], ["1"])

    def test_the_pace_is_ten_seconds(self):
        self.assertEqual((P._PACE.own, P.MAX_PAGES), (10.0, 2))

    def test_the_kind_is_read_in_the_title(self):
        for title, k in (("Cartea Daliei caută Community Manager Intern | Internship plătit, remote", "internship"),
                         ("Salvați Copiii România caută un consultant național", "consultancy"), ("Căutăm voluntari", "volunteering"),
                         ("Expert în Consiliere Psihologică", "job"), ("Manager internațional", "job"), ("Director financiar", "job")):
            self.assertEqual(P.kind(title), k, title)

    def test_the_months_of_both_spellings(self):
        self.assertEqual([P.day(x) and P.day(x).month for x in ("09 Dec 2026", "1 Ian 2026", "1 Jan 2026", "1 Mai 2026", "1 May 2026", "31 Feb 2026", "ieri")],
                         [12, 1, 1, 5, 5, None, None])

    def test_what_cannot_be_read_is_counted_and_the_exit_says_it(self):
        _, line, code, _ = self.run_(card(1) + card(2, "ieri") + card(3, "01 Jan 2026") + '<div class="newsHead"><h5>x</h5></div>')
        self.assertEqual(code, P.EXIT_PARTIAL)
        self.assertIn("1 with no readable title or date, 1 unreadable", line)

    def test_a_failure_is_not_an_empty_board(self):
        self.assertEqual(self.run_("<html></html>")[2], P.EXIT_PARTIAL)
        rows, line, code, _ = self.run_(card(1), (500, ""))
        self.assertEqual((len(rows), code), (1, P.EXIT_PARTIAL))
        self.assertIn("page 2 unread", line)


if __name__ == "__main__":
    unittest.main()
