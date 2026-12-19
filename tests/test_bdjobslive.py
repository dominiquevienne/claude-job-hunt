"""bdjobslive.py reads BDJobs Live's sitemap and each advert's JobPosting, off by default (#2176).

Measured LIVE 2026-12-19 (a single read lifted by the pilote): `sitemap-jobs.xml` listed 559
adverts under `/bdjobs-details/`; each advert page carried one `JobPosting` whose `validThrough`
is `18:00:00Z`, midnight in Dhaka. The fixtures are INVENTED on that shape: no title or employer
is copied.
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

SITEMAP = "https://www.bdjobslive.com/sitemap-jobs.xml"
AD = "https://www.bdjobslive.com/bdjobs-details/"
NOW = datetime.datetime(2026, 12, 19, 16, 0, tzinfo=datetime.timezone.utc)


def sitemap(rows):
    urls = "".join(f"<url><loc>{AD}{slug}</loc><lastmod>{lm}</lastmod><changefreq>daily</changefreq></url>"
                   for slug, lm in rows)
    return f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'


def advert(title="Example Officer", ident="9001", posted="2026-12-13T05:00:00.000Z",
           until="2027-01-11T18:00:00.000Z", org="Example Company Ltd", place="Dhaka"):
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "description": "<p>x</p>",
          "identifier": {"@type": "PropertyValue", "name": "BDJobs Live", "value": ident},
          "datePosted": posted, "validThrough": until,
          "hiringOrganization": {"@type": "Organization", "name": org},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": place}}}
    return f'<html><head><script type="application/ld+json">{json.dumps(jp)}</script></head><body></body></html>'


class Workspace:
    """A config.yml with the board's key written (or not), read through the one door."""

    def __init__(self, acknowledged):
        self.d = tempfile.TemporaryDirectory()
        with open(os.path.join(self.d.name, "config.yml"), "w", encoding="utf-8") as fh:
            fh.write("boards:\n" + ("  bdjobslive:\n    terms_acknowledged: true\n" if acknowledged else ""))

    def __enter__(self):
        self.p = mock.patch.dict(os.environ, {"JOB_HUNT_HOME": self.d.name})
        self.p.start()
        return self

    def __exit__(self, *exc):
        self.p.stop()
        self.d.cleanup()


class BdJobsLive(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2176_bdjobslive", os.path.join(SCRIPTS, "bdjobslive.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None, max_ads=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit, max_ads=max_ads), get, now=NOW)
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
                m.cmd_jobs(argparse.Namespace(limit=None, max_ads=None))
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)
        self.assertEqual(sent, [])
        self.assertIn("boards.bdjobslive.terms_acknowledged: true", err.getvalue())
        self.assertIn("Use any automated means", err.getvalue())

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
            ("bdjobslive:12", AD + "new-b", "2026-12-13", "2027-01-11", "Dhaka", "BD"),
            ("bdjobslive:11", AD + "old-a", "2026-12-13", "2026-12-20", "Chittagong", "BD")])

    def test_an_advert_whose_instant_has_passed_is_not_emitted(self):
        m = self._m()
        pages = {SITEMAP: (200, sitemap([("a", "2026-12-19T10:00:00Z"), ("b", "2026-12-18T10:00:00Z")])),
                 AD + "a": (200, advert(ident="11", until="2026-12-19T15:59:59Z")),
                 AD + "b": (200, advert(ident="12", until="2026-12-19T18:00:00Z"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["closes"]) for r in recs], [("bdjobslive:12", "2026-12-19")])
        self.assertIn("1 past their", err)

    def test_the_cap_is_a_selection_said_in_the_summary(self):
        m = self._m()
        rows = [(f"s{i}", f"2026-12-{10 + i:02d}T00:00:00Z") for i in range(5)]
        pages = {SITEMAP: (200, sitemap(rows))}
        pages.update({AD + s: (200, advert(ident=s)) for s, _ in rows})
        rc, recs, err, asked = self._run(m, pages, max_ads=2)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [SITEMAP, AD + "s4", AD + "s3"])
        self.assertIn("5 in the sitemap, the 2 newest selected", err)
        self.assertIn("3 left unread by that choice", err)

    def test_the_default_cap(self):
        m = self._m()
        self.assertEqual(m.MAX_ADS, 60, "the card announces 60 pages of about 1 MB: change both together")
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
        self.assertEqual([r["ledger_id"] for r in recs], ["bdjobslive:13"])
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


if __name__ == "__main__":
    unittest.main()
