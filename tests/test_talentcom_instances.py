"""`talentcom.py`: one host per country (#2054). No test here reaches the network."""
import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class EachCountryReadsItsOwnHostAndFranceIsUnchanged(unittest.TestCase):
    """Addresses and JobPosting in the shape read live on sn.talent.com and ao.talent.com, 2026-12-10.

    Mutated (`-B`, detached copy): Angola given `view-fr` -> the Angola case; the country stamped from the host ->
    the Angola case; the 60 days dropped on sn -> the age case; the 60 days applied to fr -> the France case; a
    «TEST» employer dropped -> the Angola case; the closed test removed -> the age case."""

    TODAY = datetime.date(2026, 12, 10)

    def _run(self, country, ads, max_age=None):
        mod = load("talentcom")
        host, fam = mod.INSTANCES[country][:2]
        asked = []

        def fetch(url):
            asked.append(url)
            if url == f"https://{host}/sitemaps/{fam}/sitemap.xml":
                return 200, f"<sitemapindex><sitemap><loc>https://{host}/sitemaps/{fam}-1/sitemap.xml</loc></sitemap></sitemapindex>"
            if url == f"https://{host}/sitemaps/{fam}-1/sitemap.xml":
                return 200, "<urlset>" + "".join(f"<url><loc>https://{host}/view?id={i}</loc><lastmod>2026-12-09</lastmod></url>" for i in ads) \
                    + "<url><loc>https://other.talent.com/view?id=999999999</loc></url></urlset>"
            i = url.split("id=")[1]
            return 200, '<script type="application/ld+json">' + json.dumps({"@graph": [ads[i]]}) + "</script>"
        mod.fetch = fetch
        ns = argparse.Namespace(since=None, files=None, limit=None, today=self.TODAY, max_age=max_age)
        if country != "fr":
            ns.country = country
        return (*run(mod.cmd_search, ns), asked)

    @staticmethod
    def _ad(posted, country="sn", city="Dakar", employer="Locafrique", closes=None):
        d = {"@type": "JobPosting", "title": "Gestionnaire", "datePosted": posted, "description": "<p>Texte</p>",
             "hiringOrganization": {"name": employer, "logo": "https://cdn-logos.talent.com/v1/logo/image?feedcode=locafrique&company_name=x"},
             "jobLocation": {"address": {"addressCountry": country, "addressLocality": city}}}
        if closes:
            d["validThrough"] = closes
        return d

    def test_senegal_sets_aside_the_old_and_the_closed_and_prints_the_dates(self):
        rows, err, code, asked = self._run("sn", {"100001": self._ad("2026-10-11"), "100002": self._ad("2026-10-10"),
                                                  "100003": self._ad("2025-10-06", closes="2026-12-10"), "100004": self._ad("2026-12-01", closes="2026-12-09")})
        self.assertEqual([(r["id"], r["country"], r["aggregated_from"]) for r in rows], [("100001", "SN", "locafrique"), ("100003", "SN", "locafrique")])
        self.assertEqual(code, 0)
        self.assertIn("1 past their validThrough, 1 with no validThrough and posted more than 60 days ago", err)
        self.assertIn("datePosted of the 4 dated advert(s) read: 2025-10-06 to 2026-12-01", err)
        self.assertFalse([u for u in asked if "sn.talent.com" not in u])

    def test_angola_reads_view_pt_keeps_and_counts_the_test_employer_and_never_stamps_the_country(self):
        rows, err, _, asked = self._run("ao", {"100001": self._ad("2026-12-01", "ao", "Luanda", "TEST ANGOLA"),
                                               "100002": self._ad("2026-12-01", "us", "Midland", "Latest Testers")})
        self.assertEqual([(r["country"], r["employer_says_test"]) for r in rows], [("AO", True), ("US", False)])
        self.assertIn("employer named «TEST…»: 1 (counted, flagged, not dropped)", err)
        self.assertIn("AO / Luanda: 1, US / Midland: 1", err)
        self.assertIn("https://ao.talent.com/sitemaps/view-pt/sitemap.xml", asked)

    def test_the_run_says_when_one_employer_repeats_its_titles(self):
        """Mutated: the line removed -> this case."""
        ads = {f"10000{i}": self._ad("2026-12-01", "ao", town, "Clubshop | US") for i, town in enumerate(("Luanda", "Uige", "Soyo"))}
        ads["200001"] = self._ad("2026-12-01", "ao", "Luanda", "BOURBON")
        rows, err, _, _ = self._run("ao", ads)
        self.assertEqual(len(rows), 4)
        self.assertIn("2 of the 4 emitted repeat the title and employer of another", err)
        self.assertIn("«Clubshop | US», has 3 row(s) for 1 title(s)", err)
        self.assertNotIn("repeat the title", self._run("ao", {"1": ads["100000"], "2": ads["200001"]})[1])

    def test_france_is_the_default_and_keeps_no_age_limit(self):
        rows, err, code, asked = self._run("fr", {"100001": self._ad("2024-01-01", "fr", "Lyon")})
        self.assertEqual([(r["country"], r["url"]) for r in rows], [("FR", "https://fr.talent.com/view?id=100001")])
        self.assertNotIn("--max-age", err)
        self.assertEqual(self._run("fr", {"100001": self._ad("2024-01-01", "fr", "Lyon")}, max_age=60)[0], [])


if __name__ == "__main__":
    unittest.main()
