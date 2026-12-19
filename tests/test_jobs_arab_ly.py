"""Jobs-Arab, Libya section (#2499): the Sudan template under `/ly/`, and the walk's stop at a page older than the window."""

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
LY = board.SECTIONS["ly"][1]


def card(n, day="10 ديسمبر", year="2026", section="ly", place="طرابلس", cls="job"):
    """The shape of a card of `/ly/job-location/ليبيا/` on 2026-12-19 (the Sudan template)."""
    return (f'<li class="{cls}">\n<div class="job-details">\n<h2 class="job-title">\n'
            f'<a href="https://www.jobs-arab.com/{section}/jobs/{n}/">مطلوب محاسب {n}</a>\n</h2>\n'
            f'<p class="job-excerpt">- نص الإعلان ...</p>\n</div>\n'
            f'<div class="job-location"><strong>{place}</strong></div>\n'
            f'<div class="job-date">\n<strong>{day}</strong> <span class="year">{year}</span>\n</div>\n</li>')


def pager(*ns):
    return "".join(f'<a class="page larger" href="https://www.jobs-arab.com{LY}page/{n}/">{n}</a>' for n in ns)


def run(pages, section="ly", days=60):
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


class TheLibyaSection(unittest.TestCase):
    def test_a_libyan_card_reads_with_its_own_key_and_country(self):
        r = board.cards(card(6899), "ly")[0]
        self.assertEqual((r["ledger_id"], r["id"], r["country"], r["url"], r["place"], r["posted"]),
                         ("jobs_arab:ly:6899", "6899", "LY", "https://www.jobs-arab.com/ly/jobs/6899/", "طرابلس",
                          "2026-12-10"))

    def test_a_card_of_another_section_is_not_read(self):
        self.assertEqual(board.cards(card(1, section="sd"), "ly"), [])
        self.assertEqual(board.cards(card(1, section="ly"), "sd"), [])

    def test_the_section_list_and_its_pager_are_asked(self):
        code, rows, _, sent = run({B + LY: card(3) + pager(2), B + LY + "page/2/": card(2, day="8 ديسمبر")})
        self.assertEqual(sent, [B + LY, B + LY + "page/2/"])
        self.assertEqual(([r["id"] for r in rows], code), (["3", "2"], 0))

    def test_sudan_stays_the_default(self):
        _, _, _, sent = run({}, section="sd")
        self.assertEqual(sent, [B + board.SECTIONS["sd"][1]])


class TheStop(unittest.TestCase):
    def test_the_walk_stops_at_a_page_where_every_card_is_older_than_the_window(self):
        code, rows, err, sent = run({B + LY: card(9) + pager(2, 3, 30),
                                     B + LY + "page/2/": card(5, day="2 أغسطس") + card(4, day="1 أغسطس"),
                                     B + LY + "page/3/": card(3)})
        self.assertEqual((len(sent), [r["id"] for r in rows], code), (2, ["9"], 0))
        self.assertIn("stopped at page 2 of 30, every card on it posted before 2026-10-20", err)

    def test_one_young_card_keeps_the_walk_going(self):
        _, _, _, sent = run({B + LY: card(9) + pager(2, 3),
                             B + LY + "page/2/": card(5, day="2 أغسطس") + card(4, day="1 ديسمبر"),
                             B + LY + "page/3/": card(3)})
        self.assertEqual(len(sent), 3)

    def test_an_undated_card_keeps_the_walk_going(self):
        _, _, _, sent = run({B + LY: card(9) + pager(2, 3),
                             B + LY + "page/2/": card(5, day="2 أغسطس") + card(4, day="?? شهر"),
                             B + LY + "page/3/": card(3)})
        self.assertEqual(len(sent), 3)

    def test_a_site_marked_card_counts_by_its_date_too(self):
        _, _, _, sent = run({B + LY: card(9) + pager(2, 3),
                             B + LY + "page/2/": card(5, day="2 أغسطس", cls="job job--notvalid"),
                             B + LY + "page/3/": card(3)})
        self.assertEqual(len(sent), 2)

    def test_a_refused_later_page_ends_the_walk_as_partial_and_is_named(self):
        code, rows, err, sent = run({B + LY: card(9) + pager(2), B + LY + "page/2/": (403, "")})
        self.assertEqual((code, len(rows)), (board.EXIT_PARTIAL, 1))
        self.assertIn("page/2/: HTTP 403, no card — not read, named here", err)


if __name__ == "__main__":
    unittest.main()
