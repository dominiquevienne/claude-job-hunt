"""Lebakonect (#1586): the «Search All Jobs» page, one request, the closed cards set aside."""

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

import lebakonect as board  # noqa: E402

TODAY = datetime.date(2026, 12, 18)


def card(slug, title, company="au-bon-marche-limited", employer="Au Bon Marche Limited", posted="Posted 30 days ago",
         status="Apply before: 1/2/2027 4:00:00 PM", salary="VUV  - ", province="Shefa", field="Accounting"):
    """The shape of a card of `/search` on 2026-12-18 (`status` is «Application closed» or «Apply before: …»)."""
    said = (f'<h5 style="color: red; margin-top: 10px; margin-bottom: 10px"><strong>{status}</strong></h5>'
            if status else "")
    return f'''
                        <div class="single-post d-flex flex-row">
                            <div class="thumb" style="align-items:center">
                                <a href="/company/{company}"><img src="/images/employers/x.jpg" alt="employer image"></a>
                                <ul class="tags">
                                    <!-- Province -->
                                    <li><strong><a href="/job?slug=shefa" style="color: black"><span class="lnr lnr-map-marker"></span> {province}</a></strong></li>
                                </ul>
                                <ul class="tags">
                                    <!-- Skill -->
                                        <li><strong><a href="/job?slug=x&#xD;&#xA;" style="color: black">{field}&#xD;&#xA;</a></strong></li>
                                </ul>
                            </div>
                            <div class="details">
                                <div class="title d-flex flex-row justify-content-between">
                                    <div class="titles">
                                        <a href="/job/{slug}"><h4>{title}</h4></a>
                                        <h5 style="color: gray"><span class="lnr lnr-hourglass"></span> {posted}</h5>
                                            {said}
                                        <h5><strong>From: <a href="/company/{company}">{employer}</a></strong></h5>
                                    </div>
                                </div>
                                <p><p>Contact Mr Kalo on +678 555 1234 or kalo@example.vu</p></p>
                                <div><h5><strong>Job Nature: Full time</strong></h5>
                                     <h5 style="color: green"><strong>{salary}</strong></h5></div>
                                <ul class="btns"><li><a href="/job/{slug}">View more</a></li></ul>
                            </div>
                        </div>'''


def page(*cards):
    return "<html><body><!--Job list-->" + "".join(cards) + "</body></html>"


def run(body, code=200, **over):
    """`(exit code, rows, stderr, addresses asked)`."""
    sent = []

    def get(url):
        sent.append(url)
        return code, body

    args = dict(query=[], max_age=60, limit=None)
    args.update(over)
    out, err, rc = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            board.cmd_list(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        rc = e.code or 0
    return rc, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


class TheRoute(unittest.TestCase):
    def test_one_request_to_the_search_page_and_no_advert_page(self):
        rc, rows, _, sent = run(page(card("accountant", "ACCOUNTANT"), card("store-manager", "STORE MANAGER")))
        self.assertEqual(sent, ["https://lebakonect.gov.vu/search"])
        self.assertEqual(rc, 0)
        self.assertEqual([r["url"] for r in rows], ["https://lebakonect.gov.vu/job/accountant",
                                                    "https://lebakonect.gov.vu/job/store-manager"])

    def test_a_row_carries_the_card_facts_and_not_its_text(self):
        _, rows, _, _ = run(page(card("construction-engineer", "Construction Engineer", salary="VUV 120000 - 200000",
                                      posted="Posted 15 days ago")))
        r = rows[0]
        self.assertEqual((r["title"], r["employer"], r["region"], r["country"], r["field"], r["employment_type"]),
                         ("Construction Engineer", "Au Bon Marche Limited", "Shefa", "VU", "Accounting", "Full time"))
        self.assertEqual((r["posted"], r["closes"]), ("2026-12-03", "2027-01-02"))
        self.assertEqual((r["salary_min"], r["salary_max"], r["salary_currency"]), (120000, 200000, "VUV"))
        self.assertNotIn("kalo", json.dumps(r).lower())
        self.assertNotIn("said_closed", r)

    def test_the_empty_salary_is_no_salary(self):
        _, rows, _, _ = run(page(card("accountant", "ACCOUNTANT")))
        self.assertEqual((rows[0]["salary_min"], rows[0]["salary_max"], rows[0]["salary_currency"]), (None, None, None))


class ClosedCards(unittest.TestCase):
    def test_application_closed_is_not_emitted(self):
        rc, rows, err, _ = run(page(card("cashier", "Cashier", status="Application closed"),
                                    card("accountant", "ACCOUNTANT")))
        self.assertEqual([r["title"] for r in rows], ["ACCOUNTANT"])
        self.assertIn("1 said «Application closed»", err)
        self.assertEqual(rc, 0)

    def test_a_past_apply_before_date_is_not_emitted_and_today_is_open(self):
        _, rows, err, _ = run(page(card("a", "Past", status="Apply before: 12/17/2026 4:00:00 PM"),
                                   card("b", "Today", status="Apply before: 12/18/2026 4:00:00 PM")))
        self.assertEqual([r["title"] for r in rows], ["Today"])
        self.assertIn("1 past their «Apply before» date", err)

    def test_without_a_status_an_old_card_is_set_aside_and_a_recent_one_kept(self):
        _, rows, err, _ = run(page(card("old", "Old", status=None, posted="Posted 61 days ago"),
                                   card("new", "New", status=None, posted="Posted 60 days ago")))
        self.assertEqual([(r["title"], r["closes"]) for r in rows], [("New", None)])
        self.assertIn("1 without one and posted more than 60 days ago", err)


class Identity(unittest.TestCase):
    def test_two_employers_sharing_an_address_are_two_rows(self):
        _, rows, _, _ = run(page(card("cashier", "Cashier"),
                                 card("cashier", "Cashier", company="head-hunter", employer="Head Hunter")))
        self.assertEqual([r["ledger_id"] for r in rows],
                         ["lebakonect:au-bon-marche-limited/cashier", "lebakonect:head-hunter/cashier"])

    def test_the_same_card_twice_is_one_row(self):
        _, rows, err, _ = run(page(card("cashier", "Cashier"), card("cashier", "Cashier")))
        self.assertEqual(len(rows), 1)
        self.assertIn("2 card(s)", err)
        self.assertIn("1 distinct", err)

    def test_an_address_with_entities_and_a_title_in_bold_letters_read(self):
        bold = "&#x1D5D8;&#x1D5E6;&#x1D5E4;&#x1D5D4;&#x1D5DF;"           # «𝗘𝗦𝗤𝗔𝗟»
        rc, rows, _, _ = run(page(card("labour-mobility-officer-&#x2013;-training", "Labour Mobility Officer &#x2013; Training"),
                                  card(f"{bold}-une-caissiere", f"{bold} recherche une caissière")))
        self.assertEqual(rc, 0)
        self.assertEqual([r["title"] for r in rows], ["Labour Mobility Officer – Training", "ESQAL recherche une caissière"])
        self.assertEqual(rows[0]["url"], "https://lebakonect.gov.vu/job/labour-mobility-officer-–-training")


class Misreading(unittest.TestCase):
    def test_a_page_without_cards_is_a_misreading_not_an_empty_board(self):
        rc, rows, err, _ = run("<html><body>Leba Konect</body></html>")
        self.assertEqual((rc, rows), (2, []))
        self.assertIn("a misreading, not an empty board", err)

    def test_an_error_page_is_a_misreading(self):
        rc, rows, err, _ = run(page(card("accountant", "ACCOUNTANT")), code=500)
        self.assertEqual((rc, rows), (2, []))
        self.assertIn("HTTP 500", err)

    def test_a_card_that_does_not_read_makes_the_run_partial(self):
        broken = card("accountant", "ACCOUNTANT").replace('<a href="/job/accountant"><h4>', '<a href="/job/accountant"><h3>')
        rc, rows, err, _ = run(page(broken, card("store-manager", "STORE MANAGER")))
        self.assertEqual((rc, [r["title"] for r in rows]), (6, ["STORE MANAGER"]))
        self.assertIn("1 card(s) that do not read", err)


class Options(unittest.TestCase):
    def test_query_keeps_the_cards_carrying_the_words(self):
        _, rows, err, _ = run(page(card("accountant", "ACCOUNTANT"), card("porter", "Porter", field="Hospitality")),
                              query=["hospitality"])
        self.assertEqual([r["title"] for r in rows], ["Porter"])
        self.assertIn("1 not carrying the words asked for", err)

    def test_limit_stops_the_rows(self):
        _, rows, _, _ = run(page(card("a", "A"), card("b", "B"), card("c", "C")), limit=2)
        self.assertEqual([r["title"] for r in rows], ["A", "B"])


if __name__ == "__main__":
    unittest.main()
