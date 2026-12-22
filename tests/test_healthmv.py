"""healthmv.py reads the Maldives Ministry of Health's open posts from `/en/jobs` (#2724).

Measured LIVE 2026-12-22: `?expiry_status=active`, four server-rendered cards a page, the href
unquoted; an open post shows a stopwatch and «21 hours from now», results and sheets show none.
Cards below are INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

L1 = "https://health.gov.mv/en/jobs?expiry_status=active"
TODAY = datetime.date(2026, 12, 22)


def card(slug, day="17 December 2026", left="21 hours from now", title=None, ref="(IUL)23-HRD(LR)/23/2026/432",
         quoted=False):
    href = f'"https://health.gov.mv/en/jobs/{slug}"' if quoted else f"https://health.gov.mv/en/jobs/{slug}"
    clock = (f'<i class="ps-3 fal fa-stopwatch me-1 ms-1 "></i> <span class="">{left}</span>' if left else "")
    head = f'<span class="fs-6">{day}</span>' if day else ""
    name = f'<p class="m-0 fs-5 fw-bold">{title if title is not None else slug.upper()}</p>'
    return (f'<a class="text-decoration-none col-lg-12" href={href}> <div class="card bg-white shadow-sm">'
            f'<h6 class="fs-5 fw-normal"> {head} <i class="fas fa-circle"></i> <span class="ps-3">{ref}</span> '
            f'<i class="fas fa-circle"></i> {clock} </h6> {name} </div> </a>')


def page(cards, nxt=None):
    more = f'<a href="https://health.gov.mv/en/jobs?expiry_status=active&amp;page={nxt}">{nxt}</a>' if nxt else ""
    return (200, '<form><select class="form-control" id="expiry_status" name="expiry_status">'
                 '<option value="active" selected="selected">Active</option></select></form>'
            + "".join(cards) + more)


def load():
    spec = importlib.util.spec_from_file_location("_t2724_healthmv", os.path.join(SCRIPTS, "healthmv.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(m, pages, limit=None, days=90):
    asked = []

    def get(url):
        asked.append(url)
        return pages[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(limit=limit, days=days), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


def url(n):
    return L1 if n == 1 else f"{L1}&page={n}"


class List(unittest.TestCase):

    def test_an_open_post_is_kept_and_a_result_is_set_aside(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([card("officer"), card("results", left=None)])})
        self.assertEqual(code, 0)
        self.assertEqual([r["id"] for r in rows], ["officer"])
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["posted"], r["closes_in"], r["reference"], r["title"]),
                         ("healthmv:officer", "2026-12-17", "21 hours from now", "(IUL)23-HRD(LR)/23/2026/432", "OFFICER"))
        self.assertEqual(r["url"], "https://health.gov.mv/en/jobs/officer")
        self.assertIn("1 card(s) without a running deadline set aside", err)
        self.assertIn("Partial by design", err)

    def test_a_countdown_that_is_not_in_the_future_is_set_aside(self):
        m = load()
        code, rows, err, _ = run(m, {L1: page([card("gone", left="2 days ago")])})
        self.assertEqual((code, rows), (0, []))
        self.assertIn("1 card(s) without a running deadline", err)

    def test_a_quoted_href_reads_too(self):
        m = load()
        _, rows, _, _ = run(m, {L1: page([card("quoted", quoted=True)])})
        self.assertEqual([r["id"] for r in rows], ["quoted"])

    def test_the_walk_follows_the_next_page_and_stops_past_the_window(self):
        m = load()
        old = "01 August 2026"
        code, rows, err, asked = run(m, {
            url(1): page([card("a")], nxt=2),
            url(2): page([card("b", day="01 December 2026")], nxt=3),
            url(3): page([card("c", day=old, left=None), card("d", day=old, left=None)], nxt=4),
        })
        self.assertEqual(code, 0)
        self.assertEqual(asked, [url(1), url(2), url(3)])
        self.assertEqual([r["id"] for r in rows], ["a", "b"])
        self.assertIn("back to 2026-09-23 (90 days)", err)

    def test_one_recent_card_on_a_page_keeps_the_walk_going(self):
        m = load()
        old = "01 August 2026"
        _, _, _, asked = run(m, {url(1): page([card("a", day=old), card("b")], nxt=2),
                                 url(2): page([card("c", day=old)])})
        self.assertEqual(asked, [url(1), url(2)])

    def test_an_open_post_older_than_the_window_is_still_kept_on_a_page_that_is_read(self):
        m = load()
        _, rows, _, _ = run(m, {url(1): page([card("late", day="01 August 2026"), card("new")])})
        self.assertEqual([r["id"] for r in rows], ["late", "new"])

    def test_days_moves_the_window(self):
        m = load()
        _, _, err, asked = run(m, {url(1): page([card("a", day="01 December 2026")], nxt=2),
                                   url(2): page([card("b")])}, days=10)
        self.assertEqual(asked, [url(1)])
        self.assertIn("back to 2026-12-12 (10 days)", err)

    def test_a_page_without_a_next_link_ends_the_walk(self):
        m = load()
        _, _, _, asked = run(m, {url(1): page([card("a")])})
        self.assertEqual(asked, [url(1)])

    def test_an_empty_later_page_ends_the_walk(self):
        m = load()
        code, rows, _, _ = run(m, {url(1): page([card("a")], nxt=2), url(2): page([])})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["a"]))

    def test_the_same_post_twice_is_printed_once(self):
        m = load()
        _, rows, _, _ = run(m, {url(1): page([card("a")], nxt=2), url(2): page([card("a")])})
        self.assertEqual(len(rows), 1)

    def test_limit_prints_fewer_and_says_so(self):
        m = load()
        _, rows, err, _ = run(m, {L1: page([card("a"), card("b")])}, limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("(1 printed under --limit)", err)
        self.assertIn("2 open post(s)", err)

    def test_a_card_without_a_title_or_date_is_counted_and_partial(self):
        m = load()
        for bad in (card("x", title=""), card("y", day=None), card("z", day="Someday 2026")):
            with self.subTest(bad=bad[:60]):
                code, rows, err, _ = run(m, {L1: page([card("ok"), bad])})
                self.assertEqual(code, m.EXIT_PARTIAL)
                self.assertEqual([r["id"] for r in rows], ["ok"])
                self.assertIn("1 card(s) did not read", err)

    def test_the_page_bound_is_said_and_partial(self):
        m = load()
        with mock.patch.object(m, "MAX_PAGES", 2):
            code, _, err, asked = run(m, {url(1): page([card("a")], nxt=2), url(2): page([card("b")], nxt=3)})
        self.assertEqual((code, asked), (m.EXIT_PARTIAL, [url(1), url(2)]))
        self.assertIn("2-page bound", err)


class Refusals(unittest.TestCase):

    def test_a_first_page_without_cards_is_broken(self):
        m = load()
        code, _, err, _ = run(m, {L1: page([])})
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertIn("shows no card", err)

    def test_a_page_without_the_status_filter_is_broken(self):
        m = load()
        code, _, err, _ = run(m, {L1: (200, card("a"))})
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertIn("not the jobs list", err)

    def test_an_http_error_is_broken(self):
        m = load()
        code, _, err, _ = run(m, {L1: (503, "")})
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertIn("HTTP 503", err)

    def test_fetch_asks_for_no_other_address(self):
        m = load()
        for bad in ("https://health.gov.mv/en/jobs", "https://health.gov.mv/en/jobs/officer",
                    L1 + "&page=1", L1 + "&page=1000", L1 + "&category=4", "https://evil.example/en/jobs?expiry_status=active"):
            with self.subTest(bad=bad), mock.patch.object(m, "gate", side_effect=AssertionError("gated")), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(bad)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED)

    def test_fetch_asks_the_rules_and_sends_nothing_when_they_refuse(self):
        m = load()
        sent = []
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with mock.patch.object(m._gated, "urlopen", lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(url(2))
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))

    def test_an_unreadable_rules_answer_is_unknown(self):
        m = load()
        m.robots_allowed = lambda host, path: {"allowed": None, "reason": "timeout"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.gate(L1)
        self.assertEqual(e.exception.code, m.EXIT_UNKNOWN)

    def test_the_pages_it_asks_for_are_the_ones_it_accepts(self):
        m = load()
        for n in (1, 2, 9, 10, 80):
            self.assertTrue(m.PAGE_URL.fullmatch(m.page_url(n)), n)


if __name__ == "__main__":
    unittest.main()
