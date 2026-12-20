"""Ricebowl (#2172): off until the user's line; the list's `<mkrb-job-card>` attributes, page by page."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import html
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

import ricebowl as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)
NOON = 1797652800000  # 2026-12-19 12:00 in Kuala Lumpur
DAY = 86400000


def card(ident="GUa3Se2y4b", title="Kitchen Lead Assistant", company="Concord Food Sdn. Bhd.",
         salary="MYR2,600 - MYR2,800 Per Month", places=("Puchong", "Selangor"), kinds=("Full Time",), when=NOON,
         priority=False, href=None):
    """One card as the site writes it (2026-12-20): JSON in attributes, HTML-escaped."""
    def lab(xs):
        return html.escape(json.dumps([{"label": x, "href": "/jobsearch/x"} for x in xs]), quote=True)
    return (f'<div id="{ident}"><mkrb-job-card id="website_search-{ident}" locale="en" platform="rb" job-id="{ident}" '
            f'href="{href or f"/job/{ident}-kitchen-lead-assistant"}" job-title="{html.escape(title)}" '
            f'company="{html.escape(company)}" company-href="/company/x" verified="true" logo="https://x/y.png" '
            f'salary="{salary}" job-types="{lab(kinds)}" locations="{lab(places)}" highlight="h" '
            f'posted-at="{when}" apply="apply" similar-label="See Similar Jobs"'
            + (' priority="true"' if priority else "") + ' style="display:block;" data-v-d773ab1e><template></template>'
            '</mkrb-job-card></div>')


def page(*cards):
    return (200, "<html><body>" + "".join(cards) + "</body></html>")


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=1, max_age=60, limit=None)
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
            fh.write("boards:\n" + ("  ricebowl:\n    terms_acknowledged: true\n" if acknowledged else ""))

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
                board.cmd_list(argparse.Namespace(query=[], pages=1, max_age=60, limit=None))
        self.assertEqual((e.exception.code, sent), (board._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.ricebowl.terms_acknowledged: true", err.getvalue())
        self.assertIn("Scrape, crawl, or systematically extract data", err.getvalue())

    def test_the_refusal_is_said_before_the_query_is_even_looked_at(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
            board.cmd_list(argparse.Namespace(query=["--"], pages=1, max_age=60, limit=None), get=lambda u: (200, ""))
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)

    def test_every_request_of_the_reader_passes_the_refusal_first(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
            board.READER.gate(board.LIST)
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)


class TheCards(unittest.TestCase):
    def test_a_card_reads_whole(self):
        code, rows, _, _ = run({board.LIST: page(card(priority=True))})
        self.assertEqual(code, 0)
        r = rows[0]
        self.assertEqual((r["source"], r["country"], r["id"], r["ledger_id"], r["url"]),
                         ("ricebowl", "MY", "GUa3Se2y4b", "ricebowl:GUa3Se2y4b",
                          "https://www.ricebowl.my/job/GUa3Se2y4b-kitchen-lead-assistant"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["employment_type"], r["posted"], r["tags"]),
                         ("Kitchen Lead Assistant", "Concord Food Sdn. Bhd.", "Puchong, Selangor", "Full Time",
                          "2026-12-19", ["promoted"]))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (2600, 2800, "MYR", "MONTH"))

    def test_pay_as_the_site_writes_it(self):
        for said, want in (("Up to MYR1,700 Monthly", (None, 1700)), ("MYR3,000 Per Month", (3000, None)),
                           ("Undisclosed", (None, None)), ("MYR120 - MYR150 Per Day", (None, None))):
            with self.subTest(said):
                _, rows, _, _ = run({board.LIST: page(card(salary=said))})
                self.assertEqual((rows[0]["salary_min"], rows[0]["salary_max"]), want)
                self.assertEqual(rows[0]["salary_currency"], "MYR" if any(want) else None)

    def test_the_day_is_kuala_lumpurs(self):
        _, rows, _, _ = run({board.LIST: page(card(when=NOON - 11 * 3600000))})  # 2026-12-18 17:00 UTC
        self.assertEqual(rows[0]["posted"], "2026-12-19")

    def test_a_card_in_singapore_is_singapores(self):
        _, rows, _, _ = run({board.LIST: page(card(places=("Singapore",)))})
        self.assertEqual(rows[0]["country"], "SG")

    def test_an_unpromoted_card_carries_no_tag(self):
        _, rows, _, _ = run({board.LIST: page(card())})
        self.assertIsNone(rows[0]["tags"])

    def test_a_card_that_does_not_read_is_counted_not_emitted(self):
        bad = (card("BadHref001", href="/company/x"), card("NoDate0001", when="soon"), card("x/y"),
               card("Mismatch01", href="/job/Other00001-x"), card("NoTitle001", title=" "),
               card("BadJson001").replace('locations="', 'locations="[{'),
               card("NotList001", places=()).replace('locations="[]"', 'locations="{}"'))
        code, rows, err, _ = run({board.LIST: page(card(), *bad)})
        self.assertEqual(([r["id"] for r in rows], code), (["GUa3Se2y4b"], board._adverts.EXIT_PARTIAL))
        self.assertIn(f"{len(bad)} card(s) or page(s) that do not read", err)

    def test_an_old_card_is_set_aside(self):
        _, rows, err, _ = run({board.LIST: page(card("Old0000001", when=NOON - 90 * DAY), card())})
        self.assertEqual([r["id"] for r in rows], ["GUa3Se2y4b"])
        self.assertIn("1 posted before 2026-10-21", err)


class ThePages(unittest.TestCase):
    def test_pages_are_read_to_the_cap_whatever_the_dates(self):
        answers = {board.page_url(1): page(card("A000000001", when=NOON - 90 * DAY)),
                   board.page_url(2): page(card("B000000001"))}
        _, rows, _, sent = run(answers, pages=2)
        self.assertEqual(sent, [board.LIST, f"{board.LIST}?page=2"])
        self.assertEqual([r["id"] for r in rows], ["B000000001"])

    def test_a_page_without_cards_is_the_end_of_the_list(self):
        code, rows, err, sent = run({board.LIST: page(card()), board.page_url(2): page()}, pages=5)
        self.assertEqual((code, len(rows), len(sent)), (0, 1, 2))
        self.assertIn("the end of the list", err)

    def test_a_refused_page_makes_the_run_partial_whatever_its_body(self):
        code, rows, err, _ = run({board.LIST: page(card()), board.page_url(2): (403, page(card("C000000001"))[1])},
                                 pages=5)
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("HTTP 403", err)

    def test_no_card_on_the_first_page_is_a_misreading(self):
        code, rows, err, _ = run({board.LIST: (200, "<html>Just a moment...</html>")})
        self.assertEqual((code, rows), (board._adverts.EXIT_BROKEN, []))
        self.assertIn("a misreading, not an empty board", err)

    def test_a_refused_first_page_is_a_misreading_whatever_its_body(self):
        code, _, _, _ = run({board.LIST: (403, page(card())[1])})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)

    def test_a_card_met_twice_is_emitted_once(self):
        answers = {board.page_url(1): page(card()), board.page_url(2): page(card(), card("D000000001"))}
        _, rows, err, _ = run(answers, pages=2)
        self.assertEqual([r["id"] for r in rows], ["GUa3Se2y4b", "D000000001"])
        self.assertIn("1 met twice", err)

    def test_limit_stops_the_emission(self):
        _, rows, _, _ = run({board.LIST: page(card("E000000001"), card("E000000002"), card("E000000003"))}, limit=2)
        self.assertEqual(len(rows), 2)


class TheQuery(unittest.TestCase):
    def test_the_words_are_looked_for_in_the_title_the_employer_and_the_place(self):
        p = page(card("Q000000001", title="Barista"), card("Q000000002", title="Cook", company="Barista Hub"),
                 card("Q000000003", title="Cook", places=("Kuching", "Sarawak")))
        _, rows, err, _ = run({board.LIST: p}, query=["barista"])
        self.assertEqual([r["id"] for r in rows], ["Q000000001", "Q000000002"])
        _, rows, _, _ = run({board.LIST: p}, query=["sarawak"])
        self.assertEqual([r["id"] for r in rows], ["Q000000003"])

    def test_an_empty_query_is_refused_before_any_request(self):
        code, _, _, sent = run({}, query=["--"])
        self.assertEqual((code, sent), (board._adverts.EXIT_BROKEN, []))


if __name__ == "__main__":
    unittest.main()
