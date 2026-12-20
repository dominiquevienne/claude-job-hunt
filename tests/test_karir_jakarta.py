"""KarirJakarta (#2538): off until the user's line; `/jobs`, then the «load more» batches by their cursor."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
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

import karir_jakarta as board  # noqa: E402


def card(slug, title="Staff Akunting", employer="PT Akira Kanaik Indah", kind="Full Time", new=True):
    """One card as the site writes it (2026-12-20), whitespace included."""
    badge = ('<span\n class="tw-text-[12px] tw-leading-[12px] tw-font-semibold tw-px-2 tw-py-1 tw-rounded-[3px]"\n'
             ' style="background-color:#FFF1EC; color:#FF6636;">Baru</span>\n') if new else ""
    return (f'<div class="col-xl-4"><div class="tw-relative tw-h-full">\n'
            f'        <a href="https://karir.jakarta.go.id/job/{slug}"\n'
            f'            class="tw-h-full card tw-card tw-block jobcardStyle1 ">\n'
            f'<div class="tw-mb-1.5">\n <span class="tw-text-[#18191C] tw-text-lg tw-font-medium">\n'
            f'                            {title}\n                        </span>\n</div>\n{badge}'
            f'<span\n class="tw-text-[#0BA02C] tw-text-[12px] tw-leading-[12px] tw-font-semibold tw-bg-[#E7F6EA] '
            f'tw-px-2 tw-py-1 tw-rounded-[3px]">\n                            {kind}\n                        </span>\n'
            f'<span class="tw-text-sm tw-text-[#767F8C]">\n Gaji:\n Competitive\n </span>\n'
            f'<span\n class="tw-text-base tw-font-medium tw-text-[#18191C] tw-card-title">{employer}</span>\n'
            f'<span class="tw-location">Indonesia</span>\n        </a>\n</div></div>\n')


def first(*cards, page=1, ident=3953):
    return (200, "<html>" + "".join(cards) + f'<div id="mix-job" class="row"></div>\n\n'
            f'   <button id="load-more-button" data-page="{page}" data-id="{ident}"\n class="newsButton">Muat</button>')


def batch(*cards, page=1, ident=3931):
    return (200, "".join(cards) + f'\n    <button id="get-id-page" data-page="{page}"\n        data-id=" {ident} "\n'
            '        class="newsButton btn hidden">Load id</button>\n')


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=5, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(board._refusal, "stop", lambda r, host=None: None):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class Workspace:
    """A config.yml with the board's key written (or not)."""

    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  karir-jakarta:\n    terms_acknowledged: true\n" if acknowledged else ""))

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
                board.cmd_list(argparse.Namespace(query=[], pages=5, limit=None))
        self.assertEqual((e.exception.code, sent), (board._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.karir-jakarta.terms_acknowledged: true", err.getvalue())
        self.assertIn("net crawlers, spiders", err.getvalue())

    def test_the_refusal_is_said_before_the_query_is_even_looked_at(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()) as err:
            board.cmd_list(argparse.Namespace(query=["--"], pages=5, limit=None), get=lambda u: (200, ""))
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)
        self.assertIn("net crawlers, spiders", err.getvalue())

    def test_every_request_of_the_reader_passes_the_refusal_first(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
            board.READER.gate(board.FIRST)
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)

    def test_with_the_key_the_gate_goes_on_to_the_rules(self):
        seen = []
        with Workspace(True), contextlib.redirect_stderr(io.StringIO()) as err, \
                mock.patch.object(board._adverts.Reader, "gate", lambda self, url: seen.append(url) or {"allowed": True}):
            board.READER.gate(board.FIRST)
        self.assertEqual(seen, [board.FIRST])
        self.assertIn("WRITTEN REFUSAL ACKNOWLEDGED", err.getvalue())


class TheCards(unittest.TestCase):
    def test_a_card_reads_whole(self):
        code, rows, _, _ = run({board.FIRST: first(card("staff-akunting", kind="Kontraktual"))}, pages=1)
        self.assertEqual(code, 0)
        r = rows[0]
        self.assertEqual((r["source"], r["country"], r["id"], r["ledger_id"], r["url"]),
                         ("karir-jakarta", "ID", "staff-akunting", "karir-jakarta:staff-akunting",
                          "https://karir.jakarta.go.id/job/staff-akunting"))
        self.assertEqual((r["title"], r["employer"], r["employment_type"], r["training"], r["posted"], r["region"]),
                         ("Staff Akunting", "PT Akira Kanaik Indah", "Kontraktual", False, None, None))

    def test_the_new_badge_is_not_the_contract(self):
        _, rows, _, _ = run({board.FIRST: first(card("a", kind="Part Time", new=True))}, pages=1)
        self.assertEqual(rows[0]["employment_type"], "Part Time")

    def test_an_empty_contract_label_is_no_contract(self):
        _, rows, _, _ = run({board.FIRST: first(card("a", kind=" "))}, pages=1)
        self.assertIsNone(rows[0]["employment_type"])

    def test_magang_is_an_internship(self):
        _, rows, _, _ = run({board.FIRST: first(card("intern", title="Business Administration", kind="Magang"))},
                            pages=1)
        self.assertEqual(rows[0]["training"], True)

    def test_a_card_without_a_title_is_counted_not_emitted(self):
        code, rows, err, _ = run({board.FIRST: first(card("a"), card("b", title=" "))}, pages=1)
        self.assertEqual(([r["id"] for r in rows], code), (["a"], board._adverts.EXIT_PARTIAL))
        self.assertIn("1 card(s) or batch(es) that do not read", err)

    def test_no_card_on_the_first_page_is_a_misreading(self):
        code, rows, err, _ = run({board.FIRST: (200, "<html>maintenance</html>")})
        self.assertEqual((code, rows), (board._adverts.EXIT_BROKEN, []))
        self.assertIn("a misreading, not an empty board", err)

    def test_a_refused_first_page_is_a_misreading_whatever_its_body_holds(self):
        code, _, err, _ = run({board.FIRST: (403, first(card("a"))[1])})
        self.assertEqual(code, board._adverts.EXIT_BROKEN)
        self.assertIn("HTTP 403", err)


class TheWalk(unittest.TestCase):
    def test_the_cursor_of_each_batch_asks_the_next(self):
        answers = {board.FIRST: first(card("a")), board.more_url(1, 3953): batch(card("b"), ident=3931),
                   board.more_url(1, 3931): batch(card("c"), ident=3900)}
        code, rows, _, sent = run(answers, pages=3)
        self.assertEqual(sent, [board.FIRST, board.more_url(1, 3953), board.more_url(1, 3931)])
        self.assertEqual(([r["id"] for r in rows], code), (["a", "b", "c"], 0))

    def test_a_cursor_of_zero_turns_the_page(self):
        answers = {board.FIRST: first(card("a")), board.more_url(1, 3953): batch(card("b"), ident=0),
                   board.more_url(2, 3953): batch(card("c"), ident=10)}
        _, rows, _, sent = run(answers, pages=3)
        self.assertEqual(sent[-1], board.more_url(2, 3953))
        self.assertEqual(len(rows), 3)

    def test_the_page_cap_stops_the_walk(self):
        _, _, err, sent = run({board.FIRST: first(card("a"))}, pages=1)
        self.assertEqual(sent, [board.FIRST])
        self.assertIn("stopped at the page cap", err)

    def test_an_empty_batch_is_the_end_of_the_list(self):
        code, rows, err, _ = run({board.FIRST: first(card("a")), board.more_url(1, 3953): batch()})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("the end of the list", err)

    def test_a_refused_batch_makes_the_run_partial(self):
        code, rows, err, _ = run({board.FIRST: first(card("a")), board.more_url(1, 3953): (403, batch(card("b"))[1])})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("HTTP 403", err)

    def test_a_page_without_a_cursor_makes_the_run_partial(self):
        code, _, err, sent = run({board.FIRST: (200, card("a"))})
        self.assertEqual((code, sent), (board._adverts.EXIT_PARTIAL, [board.FIRST]))
        self.assertIn("whose next batch is not said", err)

    def test_a_card_met_twice_is_emitted_once(self):
        answers = {board.FIRST: first(card("a")), board.more_url(1, 3953): batch(card("a"), card("b"), ident=3900)}
        _, rows, err, _ = run(answers, pages=2)
        self.assertEqual([r["id"] for r in rows], ["a", "b"])
        self.assertIn("1 met twice", err)

    def test_limit_stops_the_emission(self):
        _, rows, _, _ = run({board.FIRST: first(card("a"), card("b"), card("c"))}, pages=1, limit=2)
        self.assertEqual(len(rows), 2)


class TheQuery(unittest.TestCase):
    def test_the_words_are_looked_for_in_the_title_and_the_employer(self):
        page = first(card("a", title="Staff Akunting"), card("b", title="Driver", employer="PT Akuntansi Jaya"),
                     card("c", title="Driver", employer="PT Bluebird"))
        _, rows, err, _ = run({board.FIRST: page}, pages=1, query=["akunt"])
        self.assertEqual([r["id"] for r in rows], ["a", "b"])
        self.assertIn("1 not carrying the words asked for", err)

    def test_an_empty_query_is_refused_before_any_request(self):
        code, _, _, sent = run({}, query=["--"])
        self.assertEqual((code, sent), (board._adverts.EXIT_BROKEN, []))


if __name__ == "__main__":
    unittest.main()
