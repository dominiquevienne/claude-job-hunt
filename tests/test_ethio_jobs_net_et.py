"""Ethio-jobs.net.et (#2283). No request leaves: the pages have the shape read on 2026-12-10, with invented names and numbers."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import ethiojobsnetet as m  # noqa: E402

U = "https://ethio-jobs.net.et/vacancy-list.php?page="


def card(n, title="Nurse", closes="Jan 04, 2027", posted="Dec 03, 2026"):
    return (f'<a href="vacancy-detail.php?id={n}" class="text-primary"><h4 class="ml-2">{title}</h4></a><span>Published on {posted}</span> '
            f'<span class="text-danger">Deadline {closes}</span><span class="btn btn-light ml-2">Full time</span><hr><p><span>'
            f'<i class="fa fa-map-marker ml-1" aria-hidden="true"></i>&nbsp;Adama<br><i class="fa fa-building-o ml-1" aria-hidden="true"></i>&nbsp;Example &amp; Co</p>'
            f'<a href="vacancy-detail.php?id={n}" class="btn">View Job Detail</a>')


def page(*cards, total=4):
    return f"<span>featuring over <strong>{total}</strong> active job listings.</span>" + "".join(cards)


def run(web, pages=0):
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url):
        asked.append(url)
        return (200, web[url]) if url in web else (403, "")
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            m.cmd_list(argparse.Namespace(pages=pages, max_age=60), get=get, today=datetime.date(2026, 12, 10))
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked


class TheListAloneIsRead(unittest.TestCase):
    def test_every_page_and_no_advert(self):
        got, err, code, asked = run({U + "1": page(card(1), card(2, closes="Dec 09, 2026"), total=3), U + "2": page(card(2), card(3), total=3)})
        self.assertEqual(([r["id"] for r in got], code, asked), (["1", "3"], 0, [U + "1", U + "2"]))
        r = got[0]
        self.assertEqual((r["title"], r["employer"], r["location"], r["employment_type"], r["posted"], r["closes"]),
                         ("Nurse", "Example & Co", "Adama", "Full time", "2026-12-03", "2027-01-04"))
        self.assertIn("2 of 2 page(s) read, 3 advert(s) of the 3 the site states", err)
        self.assertIn("1 seen twice", err)
        self.assertIn("1 closed by", err)

    def test_a_refused_page_stops_the_list(self):
        got, err, code, asked = run({U + "1": page(card(1), total=5)})
        self.assertEqual((len(got), code, len(asked)), (1, 6, 2))
        self.assertIn("page 2 (HTTP 403); the pages after it were not asked", err)

    def test_a_card_without_its_deadline_makes_a_part(self):
        self.assertEqual(run({U + "1": page(card(1), card(2, closes="soon"), total=2)})[2], 6)
        self.assertEqual(run({U + "1": "<p>x</p>"})[::2], ([], 6))

    def test_a_tender_is_not_a_post_and_a_post_about_tenders_is(self):
        for t in ("Request for Quotation", "INVITATION TO BID Supply of laptops", "CALL FOR PROPOSALS", "Procurement of Office Furniture", "Fully funded scholarship"):
            self.assertTrue(m.not_a_job(t), t)
        for t in ("Tender Officer", "Senior Bid Expert", "Quantity Surveyor (Tender & Estimation)", "Junior Sales & Tender Pharmacist", "Call Center Agent", "Procurement Trainee"):
            self.assertFalse(m.not_a_job(t), t)
        got, err, _, _ = run({U + "1": page(card(1), card(2, "Invitations for Bid"), total=2)})
        self.assertEqual(len(got), 1)
        self.assertIn("1 tender(s)", err)


if __name__ == "__main__":
    unittest.main()
