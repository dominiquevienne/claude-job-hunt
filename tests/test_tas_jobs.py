"""Tasmanian State Service Careers (#2562): `/jobs/search?page=<n>`, 30 a page, to the stated count (`_careerpages.py`)."""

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

import tas_jobs as board  # noqa: E402

TODAY = datetime.date(2026, 12, 20)


def li(label, value):
    lab = f' aria-hidden="true" aria-label="{label}" title="{label}"' if label else ' aria-hidden="true"'
    return f'<li>\n    <i class="fas fa-asterisk"{lab}></i>\n    <span id="x_1">\n      {value}\n</span></li>\n'


def card(slug="lead-epidemiologist-511867-south-tas-australia", title="Lead Epidemiologist (511867)",
         agency="Department of Health", kind="Fixed-term, full-time", places=("South",),
         cats=("Health/Hospital", "Professional"), closes="10 Jan 2027 - 11:55pm AEDT",
         scale="Allied Health Professional, Level 4", salary="$131,122 to $138,984 per annum", band="$120k - $149k"):
    """One card as the site writes it (2026-12-20)."""
    parts = [li("Location", p) for p in places] + [li("Category", c) for c in cats]
    parts += [li("Employment type", kind)]
    if closes:
        parts.append(li(None, f"Closing at: {closes}"))
    for lab, v in (("Pay scale", scale), ("Agencies", agency), ("Salary", salary), ("Salary Range", band)):
        if v:
            parts.append(li(lab, v))
    return (f'<article class="col-12 job-search-results-card-col" aria-labelledby="t">\n'
            f'<h3 class="card-title job-search-results-card-title">\n'
            f'            <a id="link_job_title_1_0_1" href="https://careers.jobs.tas.gov.au/jobs/{slug}">{title}</a>\n'
            f'</h3><ul>{"".join(parts)}</ul>\n</article>')


def page(cards, first=1, total=None):
    head = ("" if total is None else
            f'<p> Displaying <b>{first}&nbsp;-&nbsp;{first + len(cards) - 1}</b> of <b>{total}</b> in total </p>')
    return 200, f"<html>{head}{''.join(cards)}</html>"


def many(a, b):
    return [card(slug=f"job-{i}") for i in range(a, b)]


P1, P2 = board.LIST, f"{board.LIST}?page=2"


def run(answers, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return answers.get(url, (404, ""))

    a = dict(query=[], pages=20, limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheCard(unittest.TestCase):

    def test_a_full_card(self):
        r = board.row_of(card(places=("South", "North", "South")))
        slug = "lead-epidemiologist-511867-south-tas-australia"
        self.assertEqual((r["id"], r["ledger_id"], r["url"]),
                         (slug, f"tas_jobs:{slug}", f"https://careers.jobs.tas.gov.au/jobs/{slug}"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"], r["field"], r["employment_type"]),
                         ("Lead Epidemiologist (511867)", "Department of Health", "South, North", "Tasmania",
                          "Health/Hospital", "Fixed-term, full-time"))
        self.assertEqual((r["closes"], r["posted"], r["tags"]),
                         ("2027-01-10", None, ["Allied Health Professional, Level 4", "Professional"]))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"], r["salary_unit"]),
                         (131122, 138984, "AUD", "YEAR"))

    def test_an_empty_fact_is_no_fact(self):
        r = board.row_of(card(agency=" ", kind=" "))
        self.assertEqual((r["employer"], r["employment_type"]), (None, None))

    def test_pro_rata_is_still_a_yearly_range(self):
        r = board.row_of(card(salary="$81,010 to $87,431 pro rata, per annum"))
        self.assertEqual((r["salary_min"], r["salary_max"]), (81010, 87431))

    def test_the_band_and_odd_forms_give_no_pay(self):
        for s in (None, "$120k - $149k", "$9,000 to $9,500 per annum", "$90,000 to $80,000 per annum",
                  "$90,000 to $95,000 per hour", "From $90,000",
                  "about $90,000 to $95,000 per annum", "$90,000 to $95,000 per annum plus super"):
            r = board.row_of(card(salary=s))
            self.assertEqual((r["salary_min"], r["salary_max"], r["salary_unit"]), (None, None, None), s)

    def test_the_closing_day_either_way_round(self):
        self.assertEqual(board.closing("Closing at: 6 Jan 2027 - 11:55pm AEDT"), "2027-01-06")
        self.assertEqual(board.closing("Closing at: Jan 6 2027 - 16:00 AWST"), "2027-01-06")
        for s in ("Closing at: 31 Feb 2027 - 11:55pm AEDT", "Closes 6 Jan 2027", "Closing at: 6 January 2027", None,
                  "Not Closing at: 6 Jan 2027"):
            self.assertIsNone(board.closing(s), s)

    def test_a_card_without_address_title_or_closing_day_does_not_read(self):
        self.assertIsNone(board.row_of(card(slug="../admin")))
        self.assertIsNone(board.row_of(card().replace("careers.jobs.tas.gov.au", "search.jobs.wa.gov.au")))
        self.assertIsNone(board.row_of(card(title=" ")))
        self.assertIsNone(board.row_of(card().replace("careers.jobs.tas.gov.au", "careersXjobs.tas.gov.au")))
        self.assertIsNone(board.row_of(card(closes=None)))

    def test_the_count_and_the_pages(self):
        self.assertEqual(board.total_of(page([], total="1,158")[1]), 1158)
        self.assertEqual((board.page_url(1), board.page_url(3)),
                         ("https://careers.jobs.tas.gov.au/jobs/search", "https://careers.jobs.tas.gov.au/jobs/search?page=3"))


class TheRun(unittest.TestCase):

    def test_it_reads_to_the_stated_count_thirty_a_page(self):
        code, rows, err, sent = run({P1: page(many(0, 30), 1, 35), P2: page(many(30, 35), 31, 35)})
        self.assertEqual(code, 0, err)
        self.assertEqual((sent, len(rows)), ([P1, P2], 35))
        self.assertIn("page(s) of 30 read", err)

    def test_a_count_that_ends_on_a_full_page_asks_no_more(self):
        code, rows, _, sent = run({P1: page(many(0, 30), 1, 30)})
        self.assertEqual((code, len(rows), sent), (0, 30, [P1]))

    def test_a_card_that_does_not_read_is_partial_and_named(self):
        code, rows, err, _ = run({P1: page(many(0, 2) + [card(slug="job-x", closes=None)], 1, 3)})
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 2))
        self.assertIn("/jobs/job-x", err)

    def test_the_query_is_kept_here_and_never_sent(self):
        cards = [card(slug="a", title="Registered Nurse"), card(slug="b", title="Analyst", agency="Department of Justice",
                                                                cats=("Legal",))]
        code, rows, err, sent = run({P1: page(cards, 1, 2)}, query=["justice"])
        self.assertEqual((code, [r["id"] for r in rows], sent), (0, ["b"], [P1]))
        code, rows, _, _ = run({P1: page(cards, 1, 2)}, query=["hospital"])
        self.assertEqual([r["id"] for r in rows], ["a"])

    def test_a_first_page_unread_dies(self):
        code, rows, err, _ = run({P1: (503, "")})
        self.assertEqual((code, rows), (2, []))
        self.assertIn("no page of the list read", err)


class TheGuard(unittest.TestCase):

    def test_every_request_goes_through_the_readers_guard_on_this_host(self):
        self.assertEqual(board.READER.host, "careers.jobs.tas.gov.au")
        seen = []
        with mock.patch.object(board._adverts.Reader, "gate", lambda self, url: seen.append(url) or {"allowed": True}):
            board.READER.gate(board.LIST)
        self.assertEqual(seen, [board.LIST])


if __name__ == "__main__":
    unittest.main()
