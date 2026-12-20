"""WA Government Jobs (#2555): off until the user's line; `/jobs/search?page=<n>`, 20 a page, to the stated count."""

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

import wa_jobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)


def li(label, value, icon="fas fa-asterisk"):
    lab = f' aria-hidden="true" aria-label="{label}" title="{label}"' if label else ' aria-hidden="true"'
    return (f'<li class="job-component-icon-and-text">\n    <i class="{icon}"{lab}></i>\n'
            f'    <span id="x_icon_text_1_2">\n      {value}\n</span></li>\n')


def card(slug="bushfire-spatial-analyst-perth-metropolitan-western-australia-australia",
         title="Bushfire Spatial Analyst", dept="Department of Fire &amp; Emergency Services",
         kinds=("Fixed Term - Full Time",), closes="Jan 1 2027 - 16:00 AWST", level="Level  5",
         branch="Office Bushfire Risk Management", salary="From $100,000", place="Cockburn Central",
         field="Architects, Planners and Surveyors"):
    """One card as the site writes it (2026-12-20)."""
    parts = [li("Department", dept, "fas fa-user-friends")]
    parts += [li("Employment type", k, "far fa-clock") for k in kinds]
    if closes:
        parts.append(li(None, f"Closing at: {closes}", "fas fa-calendar-times"))
    for lab, v in (("Level", level), ("Branch", branch), ("Salary range", salary),
                   ("Location Description", place), ("Occupation", field)):
        if v:
            parts.append(li(lab, v))
    return (f'<article class="col-12 job-search-results-card-col" aria-labelledby="t">\n'
            f'<div class="card"><div class="card-body">\n<h3 class="card-title job-search-results-card-title">\n'
            f'            <a id="link_job_title_1_0_18" href="https://search.jobs.wa.gov.au/jobs/{slug}">{title}</a>\n'
            f'</h3><ul>{"".join(parts)}</ul></div>\n<div class="card-footer"><a href="https://search.jobs.wa.gov.au/jobs/'
            f'{slug}">Read more</a></div></div>\n</article>')


def page(cards, first=1, total=None):
    head = ("" if total is None else
            f'<p> Displaying <b>{first}&nbsp;-&nbsp;{first + len(cards) - 1}</b> of <b>{total}</b> in total </p>')
    return 200, f"<html>{head}{''.join(cards)}{head}</html>"


def many(a, b):
    return [card(slug=f"job-{i}") for i in range(a, b)]


P1, P2, P3 = board.LIST, f"{board.LIST}?page=2", f"{board.LIST}?page=3"


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=40, limit=None)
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
            fh.write("boards:\n" + ("  wa-jobs:\n    terms_acknowledged: true\n" if acknowledged else ""))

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
                board.cmd_list(argparse.Namespace(query=[], pages=40, limit=None))
        self.assertEqual((e.exception.code, sent), (board._refusal.EXIT_REFUSED, []))
        self.assertIn("boards.wa-jobs.terms_acknowledged: true", err.getvalue())
        self.assertIn("using automated means", err.getvalue())

    def test_the_refusal_is_said_before_the_query_is_even_looked_at(self):
        with Workspace(False), self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()) as err:
            board.cmd_list(argparse.Namespace(query=["--"], pages=40, limit=None), get=lambda u: (200, ""))
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)
        self.assertIn("artificial intelligence", err.getvalue())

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


class TheCard(unittest.TestCase):

    def test_a_full_card(self):
        r = board.row_of(card(kinds=("Fixed Term - Full Time", "Permanent - Full Time", "Fixed Term - Full Time")))
        slug = "bushfire-spatial-analyst-perth-metropolitan-western-australia-australia"
        self.assertEqual((r["id"], r["ledger_id"], r["url"]),
                         (slug, f"wa_jobs:{slug}", f"https://search.jobs.wa.gov.au/jobs/{slug}"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"], r["field"]),
                         ("Bushfire Spatial Analyst", "Department of Fire & Emergency Services", "Cockburn Central",
                          "Western Australia", "Architects, Planners and Surveyors"))
        self.assertEqual((r["employment_type"], r["closes"], r["posted"], r["tags"]),
                         ("Fixed Term - Full Time, Permanent - Full Time", "2027-01-01", None,
                          ["Level 5", "Office Bushfire Risk Management"]))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (100000, None, "AUD", "YEAR"))

    def test_the_salary_band_gives_its_floor_only(self):
        self.assertEqual(board.row_of(card(salary="Over $160,000"))["salary_min"], 160000)
        for s in ("From $9,000", "$90,000 - $100,000", "From $", "", None):
            r = board.row_of(card(salary=s))
            self.assertEqual((r["salary_min"], r["salary_currency"], r["salary_unit"]), (None, None, None), s)

    def test_the_closing_day(self):
        self.assertEqual(board.closing("Closing at: Dec 23 2026 - 16:30 AWST"), "2026-12-23")
        for s in ("Closing at: Feb 30 2027 - 16:00 AWST", "Closes Jan 1 2027", "Closing at: January 1 2027", None):
            self.assertIsNone(board.closing(s), s)

    def test_a_card_without_address_title_or_closing_day_does_not_read(self):
        self.assertIsNone(board.row_of(card(slug="../admin")))
        self.assertIsNone(board.row_of(card().replace("https://search.jobs.wa.gov.au/jobs/", "https://evil.example/jobs/")))
        self.assertIsNone(board.row_of(card(title=" ")))
        self.assertIsNone(board.row_of(card(closes=None)))

    def test_the_count(self):
        self.assertEqual(board.total_of(page([], total="1,583")[1]), 1583)
        self.assertIsNone(board.total_of("<html/>"))

    def test_the_pages(self):
        self.assertEqual((board.page_url(1), board.page_url(2)),
                         ("https://search.jobs.wa.gov.au/jobs/search", "https://search.jobs.wa.gov.au/jobs/search?page=2"))


class TheRun(unittest.TestCase):

    def test_it_reads_to_the_stated_count(self):
        code, rows, err, sent = run({P1: page(many(0, 20), 1, 25), P2: page(many(20, 25), 21, 25)})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([P1, P2], 25))
        self.assertIn("the site states 25;", err)
        self.assertIn("the stated count", err)

    def test_a_count_that_ends_on_a_full_page_asks_no_more(self):
        code, rows, _, sent = run({P1: page(many(0, 20), 1, 40), P2: page(many(20, 40), 21, 40)})
        self.assertEqual((code, len(rows), sent), (0, 40, [P1, P2]))

    def test_the_count_is_the_first_pages_even_when_a_later_page_states_none(self):
        code, rows, err, sent = run({P1: page(many(0, 20), 1, 40), P2: page(many(20, 40))})
        self.assertEqual((code, len(rows), sent), (0, 40, [P1, P2]), err)

    def test_an_empty_page_ends_the_pass(self):
        code, rows, err, _ = run({P1: page(many(0, 20), 1, 99), P2: page([], 21, 99)})
        self.assertEqual((code, len(rows)), (0, 20))
        self.assertIn("a page without a job", err)

    def test_the_page_cap_holds(self):
        code, rows, err, sent = run({P1: page(many(0, 20), 1, 900), P2: page(many(20, 40), 21, 900)}, pages=2)
        self.assertEqual((code, len(rows), sent), (0, 40, [P1, P2]))
        self.assertIn("the page cap", err)

    def test_a_first_page_unread_dies(self):
        for answer in ((503, ""), (200, "<html>maintenance</html>")):
            code, rows, err, _ = run({P1: answer})
            self.assertEqual((code, rows), (2, []), answer)
            self.assertIn("no page of the list read", err)

    def test_a_stated_zero_is_an_empty_list(self):
        code, rows, err, _ = run({P1: page([], 1, 0)})
        self.assertEqual((code, rows), (0, []), err)

    def test_a_later_page_unread_is_partial(self):
        code, rows, err, _ = run({P1: page(many(0, 20), 1, 60), P2: (500, "")})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 20))
        self.assertIn("page 2, HTTP 500", err)

    def test_a_card_that_does_not_read_is_partial_and_named(self):
        code, rows, err, _ = run({P1: page(many(0, 2) + [card(slug="job-x", closes=None)], 1, 3)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 2))
        self.assertIn("/jobs/job-x", err)

    def test_a_closed_job_is_set_aside(self):
        cards = [card(slug="a", closes="Dec 19 2026 - 16:00 AWST"), card(slug="b", closes="Dec 20 2026 - 16:00 AWST")]
        code, rows, err, _ = run({P1: page(cards, 1, 2)})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["b"]))
        self.assertIn("1 closed", err)

    def test_a_job_met_twice_is_emitted_once(self):
        code, rows, err, _ = run({P1: page(many(0, 20), 1, 30), P2: page(many(19, 29), 21, 30)})
        self.assertEqual((code, len(rows)), (0, 29))
        self.assertIn("1 met twice", err)

    def test_the_query_is_kept_here_and_never_sent(self):
        cards = [card(slug="a", title="Registered Nurse", dept="WA Country Health Service"),
                 card(slug="b", title="Analyst", field="Nursing Professionals"),
                 card(slug="c", title="Teacher", dept="Department of Education", field="School Teachers")]
        code, rows, err, sent = run({P1: page(cards, 1, 3)}, query=["nurs"])
        self.assertEqual((code, [r["id"] for r in rows], sent), (0, ["a", "b"], [P1]))
        self.assertIn("1 not carrying the words asked for", err)
        code, rows, _, _ = run({P1: page(cards, 1, 3)}, query=["education"])
        self.assertEqual([r["id"] for r in rows], ["c"])

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run({}, query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, rows, _, _ = run({P1: page(many(0, 5), 1, 5)}, limit=2)
        self.assertEqual((code, len(rows)), (0, 2))


if __name__ == "__main__":
    unittest.main()
