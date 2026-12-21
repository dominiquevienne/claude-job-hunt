"""Collegenp (#2648): off until the user's line; the list newest first, its deadlines read and checked."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import collegenp as board  # noqa: E402

TODAY = datetime.date(2026, 12, 21)
V = "https://www.collegenp.com/vacancy"


def item(slug, title="Village School Primary Teacher Vacancy 2083", posted="2026-12-16",
         deadline="Tuesday, Dec 29, 2026", state="open"):
    """One list item as the site writes it (2026-12-21)."""
    d = (f'<br><span class="news-deadline news-deadline--{state}" title="Application deadline: {deadline}">'
         f'<i class="fa-regular fa-calendar-check" aria-hidden="true"></i> Deadline: x</span>') if deadline else ""
    return (f' <div class="col-md-6"> <a class="news-list-item media" href="{V}/{slug}" style="height: 100px;">'
            f'<div class="sim-media-date"><b>16</b><br>Dec<br>2026</div><div class="media-body"> '
            f'<h5 class="mt-0">{title}</h5> <span class="address"><i class="fa fa-clock-o"></i>{posted}</span>'
            f'{d} </div> </a> </div>')


def lead(slug, title="Hill Municipality Vacancy for 10 Technical Posts", when="2026-12-20T12:23:45+05:45",
         deadline="Friday, Jan 1, 2027"):
    return (f'<article class="nl-card nl-card--compact"> <a href="{V}/{slug}" class="nl-thumb nl-tone--teal" '
            f'tabindex="-1" aria-hidden="true"> </a> <div class="nl-card-body"> <div class="nl-card-tags"> '
            f'<span class="news-deadline news-deadline--open" title="Application deadline: {deadline}">D</span> </div> '
            f'<h3 class="nl-card-title"><a href="{V}/{slug}">{title}</a></h3> <div class="nl-meta"> '
            f'<time datetime="{when}" title="x"> 20 hours ago </time> </div> </div> </article>')


SIDEBAR = (f'<ol class="nl-rank-list"> <li class="nl-rank"> <a href="{V}/an-older-notice" class="nl-rank-link"> '
           f'<span class="nl-rank-title">Older</span></a></li></ol>')


def page(*parts):
    return 200, "<html>" + "".join(parts) + SIDEBAR + "</html>"


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=10, max_age=60, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(board._refusal, "stop", lambda r, host=None: None):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class Workspace:
    """A config.yml with the board's key written (or not)."""

    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  collegenp:\n    terms_acknowledged: true\n" if acknowledged else ""))

    def __enter__(self):
        self.p = mock.patch.dict(os.environ, {"JOB_HUNT_HOME": self.d.name})
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()
        self.d.cleanup()


class OffByDefault(unittest.TestCase):
    def test_without_the_key_nothing_is_sent_and_the_clause_is_said(self):
        sent = []

        def transport(*a, **k):
            sent.append(a)
            raise AssertionError("a request left without the key")
        with Workspace(False), mock.patch.object(board._adverts._gated, "urlopen", transport):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
                board.cmd_list(argparse.Namespace(query=[], pages=10, max_age=60, limit=None))
        self.assertEqual((e.exception.code, sent), (board._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.collegenp.terms_acknowledged: true", err.getvalue())
        self.assertIn("harmful scraping", err.getvalue())

    def test_the_refusal_is_said_before_the_query_is_even_looked_at(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
            board.cmd_list(argparse.Namespace(query=["--"], pages=10, max_age=60, limit=None), get=lambda u: (200, ""))
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)

    def test_every_request_of_the_reader_passes_the_refusal_first(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
            board.READER.gate(board.LIST)
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)

    def test_with_the_key_the_gate_goes_on_to_the_rules(self):
        seen = []
        with Workspace(True), contextlib.redirect_stderr(io.StringIO()) as err, \
                mock.patch.object(board._adverts.Reader, "gate", lambda self, url: seen.append(url) or {"allowed": True}):
            board.READER.gate(board.LIST)
        self.assertEqual(seen, [board.LIST])
        self.assertIn("WRITTEN REFUSAL ACKNOWLEDGED", err.getvalue())


class TheNotices(unittest.TestCase):
    def test_a_list_item_reads_whole(self):
        (r,) = board.notices(page(item("a-school-teacher-vacancy-2083"))[1])
        self.assertEqual(r, {"source": "collegenp", "country": "NP", "ledger_id": "collegenp:a-school-teacher-vacancy-2083",
                             "id": "a-school-teacher-vacancy-2083", "url": f"{V}/a-school-teacher-vacancy-2083",
                             "title": "Village School Primary Teacher Vacancy 2083", "posted": "2026-12-16",
                             "closes": "2026-12-29"})

    def test_a_lead_card_reads_and_comes_first_and_the_sidebar_is_not_read(self):
        rows = board.notices(page(item("b"), lead("a-lead"))[1])
        self.assertEqual([(r["id"], r["posted"], r["closes"]) for r in rows],
                         [("a-lead", "2026-12-20", "2027-01-01"), ("b", "2026-12-16", "2026-12-29")])

    def test_a_deadline_whose_weekday_disagrees_is_no_deadline(self):
        self.assertIsNone(board.notices(page(item("x", deadline="Monday, Dec 29, 2026"))[1])[0]["closes"])
        self.assertIsNone(board.notices(page(item("x", deadline="Monday, Feb 30, 2026"))[1])[0]["closes"])
        self.assertIsNone(board.notices(page(item("x", deadline=None))[1])[0]["closes"])

    def test_a_notice_without_a_title_is_counted_not_emitted(self):
        self.assertEqual(board.notices(page(item("x", title=" "), lead("y", title=""))[1]), [None, None])
        self.assertEqual(board.notices('<article class="nl-card nl-card--lead"><p>no link</p></article>'), [None])
        self.assertEqual(board.notices(page(item("x").replace('<h5 class="mt-0">', "<h6>"))[1]), [None])

    def test_a_day_that_is_not_a_date(self):
        self.assertIsNone(board.notices(page(item("x", posted="2026-13-40"))[1])[0]["posted"])
        self.assertIsNone(board.notices(page(lead("x", when="soon"))[1])[0]["posted"])


class TheWalk(unittest.TestCase):
    def test_open_closed_and_undated(self):
        p1 = page(lead("lead-open"), item("open"), item("past", deadline="Sunday, Dec 20, 2026"),
                  item("today", deadline="Monday, Dec 21, 2026"), item("undated-new", deadline=None, posted="2026-12-01"),
                  item("undated-old", deadline=None, posted="2026-10-01"))
        code, rows, err, sent = run({V: p1, f"{V}?page=2": page()})
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in rows], ["lead-open", "open", "today", "undated-new"])
        self.assertEqual(sent, [V, f"{V}?page=2"])
        self.assertIn("1 past their deadline, 1 without one and older than 60 days", err)
        self.assertIn("page 2, which holds no notice", err)

    def test_a_notice_with_neither_a_day_nor_a_deadline_is_set_aside(self):
        code, rows, err, _ = run({V: page(item("new"), item("nodate", posted="2026-13-40", deadline=None))}, pages=1)
        self.assertEqual([r["id"] for r in rows], ["new"])
        self.assertIn("1 without one", err)

    def test_the_day_is_nepal_s(self):
        self.assertEqual(board.NEPAL.utcoffset(None), datetime.timedelta(hours=5, minutes=45))

    def test_an_old_dated_notice_still_open_is_kept(self):
        code, rows, _, _ = run({V: page(item("long", posted="2026-09-01", deadline="Friday, Jan 1, 2027"),
                                        item("new"))})
        self.assertEqual([r["id"] for r in rows], ["long", "new"])

    def test_a_page_of_old_notices_ends_the_walk(self):
        old = page(item("o1", posted="2026-10-01", deadline=None), item("o2", posted="2026-10-02", deadline=None))
        code, rows, err, sent = run({V: page(item("new")), f"{V}?page=2": old, f"{V}?page=3": page(item("never"))})
        self.assertEqual((code, [r["id"] for r in rows], len(sent)), (0, ["new"], 2))
        self.assertIn("page 2, whose every notice was posted before 2026-10-22", err)

    def test_the_page_cap(self):
        code, rows, err, sent = run({V: page(item("a")), f"{V}?page=2": page(item("b"))}, pages=1)
        self.assertEqual((code, len(rows), sent), (0, 1, [V]))
        self.assertIn("the page cap", err)

    def test_no_notice_on_the_first_page_is_a_misreading(self):
        for ans in ((200, "<html></html>"), (503, ""), (403, page(item("a"))[1])):
            code, rows, err, _ = run({V: ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_a_refused_later_page_is_partial(self):
        code, rows, err, _ = run({V: page(item("a")), f"{V}?page=2": (502, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("page 2, HTTP 502", err)

    def test_a_notice_that_does_not_read_is_partial(self):
        code, rows, _, _ = run({V: page(item("a"), item("b", title=""))}, pages=1)
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))

    def test_a_notice_met_twice(self):
        code, rows, err, _ = run({V: page(lead("same"), item("same"))}, pages=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_query(self):
        code, rows, err, sent = run({V: page(item("a", title="Staff Nurse Vacancy"), item("b", title="Accountant"))},
                                    query=["nurse"])
        self.assertEqual([r["id"] for r in rows], ["a"])
        self.assertIn("1 not carrying the words asked for", err)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({V: page(item("a"))}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({V: page(*(item(f"n{i}") for i in range(5)))}, limit=2, pages=1)
        self.assertEqual((code, len(rows)), (0, 2))

    def test_the_addresses(self):
        self.assertEqual((board.page_url(1), board.page_url(3)), (V, f"{V}?page=3"))
        self.assertEqual(board.READER.host, "www.collegenp.com")


if __name__ == "__main__":
    unittest.main()
