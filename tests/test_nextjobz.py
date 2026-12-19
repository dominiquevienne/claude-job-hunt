"""nextjobz.py reads NextJobz's sitemap and each advert's JobPosting, off by default (#2175).

Measured LIVE 2026-12-19 (a single read lifted by the pilote): `sitemap-job-details.xml` listed
1 071 adverts under `/jobs/` with a `lastmod` and 100 under `/gov-jobs/` without one; each advert
page carried one `JobPosting`. The oldest open `/jobs/` advert was published by «Test». The
fixtures are INVENTED on that shape: no title or employer is copied.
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
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

SITEMAP = "https://nextjobz.com.bd/sitemap-job-details.xml"
AD = "https://nextjobz.com.bd/jobs/"
GOV = "https://nextjobz.com.bd/gov-jobs/"
NOW = datetime.datetime(2026, 12, 19, 16, 0, tzinfo=datetime.timezone.utc)


def sitemap(rows, gov=()):
    urls = "".join(f"<url><loc>{AD}{slug}</loc><lastmod>{lm}</lastmod><changefreq>daily</changefreq></url>"
                   for slug, lm in rows)
    urls += "".join(f"<url><loc>{GOV}{slug}</loc><changefreq>daily</changefreq></url>" for slug in gov)
    return f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'


def advert(title="Example Officer", ident="9001", posted="2026-12-13T05:00:00.000Z",
           until="2027-01-11T18:00:00.000Z", org="Example Company Ltd", place="Dhaka"):
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "description": "<p>x</p>",
          "identifier": {"@type": "PropertyValue", "name": org, "value": ident},
          "datePosted": posted, "validThrough": until,
          "hiringOrganization": {"@type": "Organization", "name": org},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": place}}}
    return f'<html><head><script type="application/ld+json">{json.dumps(jp)}</script></head><body></body></html>'


class Workspace:
    """A config.yml with the board's key written (or not), read through the one door."""

    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  nextjobz:\n    terms_acknowledged: true\n" if acknowledged else ""))

    def __enter__(self):
        self.p = mock.patch.dict(os.environ, {"JOB_HUNT_HOME": self.d.name})
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()
        self.d.cleanup()


class NextJobz(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2175_nextjobz", os.path.join(SCRIPTS, "nextjobz.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None, max_ads=None, max_gov=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit, max_ads=max_ads, max_gov=max_gov), get, now=NOW)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_without_the_key_nothing_is_sent_and_the_clause_is_said(self):
        m = self._m()
        sent = []

        def transport(*a, **k):
            sent.append(a)
            raise AssertionError("a request left without the key")
        with Workspace(False), mock.patch.object(m._gated, "urlopen", transport):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
                m.cmd_jobs(argparse.Namespace(limit=None, max_ads=None, max_gov=None))
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)
        self.assertEqual(sent, [])
        self.assertIn("boards.nextjobz.terms_acknowledged: true", err.getvalue())
        self.assertIn("Use automated scraping tools", err.getvalue())

    def test_with_the_key_the_gate_lets_the_request_through(self):
        m = self._m()

        class Sent(Exception):
            pass

        def transport(*a, **k):
            raise Sent()
        with Workspace(True), mock.patch.object(m, "robots_allowed", lambda h, p: {"allowed": True, "reason": "x"}), \
                mock.patch.object(m._PACE, "wait", lambda: None), mock.patch.object(m._gated, "urlopen", transport):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(Sent):
                m.fetch(SITEMAP)
        self.assertIn("WRITTEN REFUSAL ACKNOWLEDGED", err.getvalue())

    def test_newest_first_one_record_per_advert_and_the_dhaka_deadline(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("old-a", "2026-11-07T21:05:43.000Z"), ("new-b", "2026-12-19T12:00:40.000Z")])),
                 AD + "old-a": (200, advert(ident="11", until="2026-12-20T00:00:00.000Z", place="Chittagong")),
                 AD + "new-b": (200, advert(ident="12"))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [SITEMAP, AD + "new-b", AD + "old-a"])
        self.assertEqual([(r["ledger_id"], r["url"], r["posted"], r["closes"], r["location"], r["country"]) for r in recs], [
            ("nextjobz:12", AD + "new-b", "2026-12-13", "2027-01-11", "Dhaka", "BD"),
            ("nextjobz:11", AD + "old-a", "2026-12-13", "2026-12-20", "Chittagong", "BD")])

    def test_an_advert_whose_instant_has_passed_is_not_emitted(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T10:00:00Z"), ("b", "2026-12-18T10:00:00Z")])),
                 AD + "a": (200, advert(ident="11", until="2026-12-19T15:59:59Z")),
                 AD + "b": (200, advert(ident="12", until="2026-12-19T18:00:00Z"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["closes"]) for r in recs], [("nextjobz:12", "2026-12-19")])
        self.assertIn("1 past their", err)

    def test_the_cap_is_a_selection_said_in_the_summary(self):
        m = self._m()
        rows = [(f"s{i}", f"2026-12-{10 + i:02d}T00:00:00Z") for i in range(5)]
        pages = {SITEMAP: (200, sitemap(rows))}
        pages.update({AD + s: (200, advert(ident=s)) for s, _ in rows})
        rc, recs, err, asked = self._run(m, pages, max_ads=2)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [SITEMAP, AD + "s4", AD + "s3"])
        self.assertIn("5 under /jobs/, of which the 2 newest selected", err)
        self.assertIn("3 left unread by that choice", err)

    def test_the_default_cap(self):
        m = self._m()
        self.assertEqual((m.MAX_ADS, m.MAX_GOV), (60, 20), "the card announces 60 and 20 pages: change both together")
        rows = [(f"s{i}", "2026-12-10T00:00:00Z") for i in range(m.MAX_ADS + 3)]
        pages = {SITEMAP: (200, sitemap(rows))}
        pages.update({AD + s: (200, advert(ident=s)) for s, _ in rows})
        _, recs, _, asked = self._run(m, pages)
        self.assertEqual(len(asked), 1 + m.MAX_ADS)
        self.assertEqual(len(recs), m.MAX_ADS)

    def test_a_failed_or_unreadable_advert_is_partial_and_the_rest_is_emitted(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T03:00:00Z"), ("b", "2026-12-19T02:00:00Z"),
                                          ("c", "2026-12-19T01:00:00Z")])),
                 AD + "a": (500, ""), AD + "b": (200, "<html>nothing</html>"), AD + "c": (200, advert(ident="13"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["ledger_id"] for r in recs], ["nextjobz:13"])
        self.assertIn("1 advert page(s) did not answer 200", err)
        self.assertIn("1 advert page(s) with no readable JobPosting", err)

    def test_a_sitemap_with_no_advert_is_a_misreading_and_a_failed_one_is_broken(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {SITEMAP: (200, sitemap([]))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)
        rc, _, _, _ = self._run(m, {SITEMAP: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T00:00:00Z")])),
                 AD + "a": (200, advert(title="Officer — call 01711-000000", ident="11"))}
        _, recs, _, _ = self._run(m, pages)
        self.assertNotIn("01711", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_limit_stops_reading_advert_pages(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T02:00:00Z"), ("b", "2026-12-19T01:00:00Z")])),
                 AD + "a": (200, advert(ident="11")), AD + "b": (200, advert(ident="12"))}
        _, recs, _, asked = self._run(m, pages, limit=1)
        self.assertEqual(len(recs), 1)
        self.assertNotIn(AD + "b", asked)

    def test_government_adverts_have_no_date_and_are_read_in_the_sitemaps_order_under_their_own_cap(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T02:00:00Z")], gov=["g1", "g2", "g3"])),
                 AD + "a": (200, advert(ident="11"))}
        pages.update({GOV + g: (200, advert(ident=g.upper(), org="Example Directorate", place="Rajshahi")) for g in ("g1", "g2", "g3")})
        rc, recs, err, asked = self._run(m, pages, max_gov=2)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [SITEMAP, AD + "a", GOV + "g1", GOV + "g2"])
        self.assertEqual([r["url"] for r in recs], [AD + "a", GOV + "g1", GOV + "g2"])
        self.assertIn("3 under /gov-jobs/, of which the first 2 selected", err)

    def test_a_test_posting_is_counted_and_not_emitted(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T02:00:00Z"), ("b", "2026-12-19T01:00:00Z")])),
                 AD + "a": (200, advert(ident="11", org="Test")), AD + "b": (200, advert(ident="12", org="Testing Labs Ltd"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["ledger_id"] for r in recs], ["nextjobz:12"])
        self.assertIn("1 test posting(s) not emitted", err)


if __name__ == "__main__":
    unittest.main()
