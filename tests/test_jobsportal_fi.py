"""Jobs Portal (#2132): the declared sitemap instead of a refused pager, and closing dates the site computes."""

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

import jobsportal_fi as board  # noqa: E402

TODAY = datetime.date(2026, 12, 10)


def address(i, slug="postdoctoral-researcher-biochemistry-enzymes"):
    return f"https://www.jobsportal.fi/jobs/{i}-{slug}/"


def advert(**over):
    """The JobPosting of advert 34023 as served on 2026-12-10 at 20:33:34Z, its text shortened."""
    d = dict({"@context": "https://schema.org/", "@type": "JobPosting", "title": "Postdoctoral Researcher, Biochemistry / Enzymes",
              "description": "Texte", "datePosted": "2026-12-10", "hiringOrganization": {"@type": "Organization", "name": "Aalto University"},
              "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Espoo", "addressCountry": "FI"}},
              "employmentType": "FULL_TIME", "validThrough": "2027-01-09", "baseSalary": {"@type": "MonetaryAmount", "currency": "EUR",
              "value": {"@type": "QuantitativeValue", "minValue": 4100, "maxValue": 4300, "unitText": "MONTH"}}}, **over)
    return f'<script type="application/ld+json">{json.dumps(d)}</script>'


def run(ads, sitemap=None, **over):
    """`ads`: [(id, slug, lastmod, page)]."""
    sent, table = [], {address(i, s): page for i, s, _d, page in ads}
    body = "<urlset><url><loc>https://www.jobsportal.fi/companies/1-aalto/</loc></url>" + "".join(
        f"<url><loc>{address(i, s)}</loc><lastmod>{d}</lastmod><priority>0.8</priority></url>" for i, s, d, _p in ads) + "</urlset>"

    def get(url):
        sent.append(url)
        if url == board.SITEMAP:
            return sitemap if sitemap is not None else (200, body)
        return (200, table[url]) if isinstance(table[url], str) else (table[url], "")

    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            board.cmd_list(argparse.Namespace(**dict({"query": [], "max_ads": 60, "full": False, "max_age": 60, "limit": None}, **over)),
                           get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


class TheSitemapGivesTheAdverts(unittest.TestCase):

    def test_the_served_advert_reads(self):
        code, rows, err, sent = run([(34023, "postdoctoral-researcher", "2026-12-10", advert())])
        self.assertEqual((code, sent), (0, [board.SITEMAP, address(34023, "postdoctoral-researcher")]), err)
        r = {k: v for k, v in rows[0].items() if v not in (None, [], False)}
        self.assertEqual(r, {"source": "jobsportal_fi", "country": "FI", "ledger_id": "jobsportal_fi:34023", "id": "34023",
                             "url": address(34023, "postdoctoral-researcher"), "title": "Postdoctoral Researcher, Biochemistry / Enzymes",
                             "employer": "Aalto University", "place": "Espoo", "posted": "2026-12-10", "employment_type": ["FULL_TIME"],
                             "salary_min": 4100, "salary_max": 4300, "salary_currency": "EUR", "salary_unit": "MONTH", "description_chars": 5})

    def test_an_old_advert_is_not_opened_whatever_its_closing_date_says(self):
        code, rows, err, sent = run([(2, "a", "2026-12-01", advert(datePosted="2026-12-01")), (1, "b", "2026-09-10", advert(datePosted="2026-09-10")),
                                     (3, "c", "2026-10-11", advert(datePosted="2026-10-11"))])
        self.assertEqual((code, [r["id"] for r in rows], len(sent)), (0, ["3", "2"], 3), err)
        self.assertIn("3 advert(s) listed, 1 of them posted more than 60 days ago and not opened", err)

    def test_a_query_and_a_cap_narrow_what_is_opened(self):
        ads = [(i, s, "2026-12-01", advert()) for i, s in ((1, "cleaner"), (2, "senior-engineer"), (3, "engineer"))]
        self.assertEqual([r["id"] for r in run(ads, query=["engineer"])[1]], ["3", "2"])
        _c, rows, err, sent = run(ads, max_ads=1)
        self.assertEqual(([r["id"] for r in rows], len(sent)), (["3"], 2))
        self.assertIn("2 NOT opened", err)
        self.assertEqual(len(run(ads, max_ads=1, full=True)[1]), 3)

    def test_a_sitemap_not_read_is_never_an_empty_board(self):
        for bad in ((500, ""), (200, "<html></html>"), (200, "<urlset></urlset>")):
            code, rows, err, _s = run([], sitemap=bad)
            self.assertEqual((code, rows), (2, []))
            self.assertIn("not an empty board", err)


class AComputedClosingDateIsNotAClosingDate(unittest.TestCase):

    def closes(self, posted, closes):
        code, rows, err, _s = run([(1, "a", posted, advert(datePosted=posted, validThrough=closes))])
        self.assertEqual(code, 0, err)
        return rows[0]["closes"] if rows else "not emitted"

    def test_the_two_computed_forms_are_dropped_and_any_other_date_is_kept(self):
        self.assertIsNone(self.closes("2026-10-23", "2027-01-09"))         # the day of the visit plus 30
        self.assertIsNone(self.closes("2026-10-23", "2027-01-10"))         # the same, a day ahead of our clock
        self.assertIsNone(self.closes("2026-11-05", "2026-12-20"))         # the posting date plus 45
        self.assertEqual(self.closes("2026-11-05", "2026-12-21"), "2026-12-21")
        self.assertEqual(self.closes("2026-12-01", "2026-12-10"), "2026-12-10")
        self.assertEqual(self.closes("2026-12-01", "2026-12-09"), "not emitted")

    def test_a_remote_advert_has_no_country(self):
        _c, rows, _e, _s = run([(1, "a", "2026-12-10", advert(jobLocationType="TELECOMMUTE"))])
        self.assertEqual((rows[0]["kind"], rows[0]["country"]), ("Remote", None))


if __name__ == "__main__":
    unittest.main()
