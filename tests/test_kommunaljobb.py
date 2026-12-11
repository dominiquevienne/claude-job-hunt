"""Kommunaljobb (`kommunaljobb.py`, #2150): its guard, in its own file (#2096)."""

import _offline  # noqa: F401 — first: no test leaves the machine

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


def _mod():
    spec = importlib.util.spec_from_file_location("kommunaljobb_under_test", os.path.join(SCRIPTS, "kommunaljobb.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def _run(mod, pages, today, **args):
    """(exit code, records, stderr, the URLs asked) of one run over `pages`, with no network."""
    sent = []

    def get(url):
        sent.append(url)
        return (200, pages[url]) if url in pages else (404, "")
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(argparse.Namespace(**dict({"limit": None}, **args)), get=get, today=today)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent


# Specimens LIVE 2026-12-10 08:16Z, VERBATIM but for the advert's text: advert 13617 and the list's own total.
LD = ('<script type="application/ld+json">{"@context":"https:\\/\\/schema.org","@type":"JobPosting","datePosted":"2026-12-09T14:2'
    '9:39+01:00","validThrough":"2027-01-20T00:00:00+01:00","description":"<p>Teksten.</p>","employmentType":["OTHER"],"title'
    '":"Samferdsel, Utbygging - Byggeleder","url":"https:\\/\\/www.kommunaljobb.no\\/job\\/13617\\/samferdsel-utbygging-byggeleder'
    '\\/","hiringOrganization":{"@type":"Organization","name":"Innlandet fylkeskommune","logo":"https:\\/\\/www.kommunaljobb.no\\'
    '/files\\/pictures\\/innlandetfk-logo.jpg","sameAs":"https:\\/\\/www.innlandetfylke.no\\/"},"occupationalCategory":["Bygg og a'
    'nlegg","Ledelse"],"industry":"Bygg og anlegg, Ledelse","directApply":false,"jobLocation":{"@type":"Place","address":{"ad'
    'dressLocality":"","addressRegion":"Innlandet","addressCountry":"Norge","postalCode":"","streetAddress":""}}}</script>')
DEADLINE = ('<h3 class="details-body__title">Søknadsfrist</h3>\n                                <div class="details-body__content cont'
    'ent-text">19.01.2027</div>')
TOTAL = ('<h1 class="search-results-subtitle">\n                        <span>84 ledige stillinger funnet med søkeord &quot;&quot;<'
    '/span>\n\t\t\t\t\t</h1>')
TODAY = datetime.date(2026, 12, 10)


class KommunaljobbReadsTheTwoClosingDatesAndSaysWhenTheyDiffer(unittest.TestCase):
    """#2150."""

    def _ad(self, typed="19.01.2027", valid="2027-01-20T00:00:00+01:00", posted="2026-12-09T14:29:39+01:00"):
        page = DEADLINE.replace("19.01.2027", typed) + LD.replace("2027-01-20T00:00:00+01:00", valid).replace("2026-12-09T14:29:39+01:00", posted)
        self.assertTrue(typed in page and valid in page and posted in page)
        return page

    def _url(self, i):
        return f"https://www.kommunaljobb.no/job/{i}/samferdsel-utbygging-byggeleder/"

    def _pages(self, mod, ads):
        locs = "".join(f"<url><loc>{self._url(i)}</loc><lastmod>2026-12-09</lastmod></url>" for i in ads)
        pages = {mod.SITEMAP: "<urlset><url><loc>https://www.kommunaljobb.no/company/7/</loc></url>" + locs + "</urlset>", mod.LIST: TOTAL}
        return dict(pages, **{self._url(i): a for i, a in ads.items() if a})

    def test_an_advert_is_one_row_with_its_own_fields_and_no_text(self):
        mod = _mod()
        code, recs, err, sent = _run(mod, self._pages(mod, {"13617": self._ad()}), TODAY)
        self.assertEqual(sent, [mod.SITEMAP, mod.LIST, self._url("13617")])
        self.assertEqual(recs, [{"source": "kommunaljobb", "country": "NO", "ledger_id": "kommunaljobb:13617", "id": "13617",
                                 "url": self._url("13617"), "title": "Samferdsel, Utbygging - Byggeleder", "employer": "Innlandet fylkeskommune",
                                 "place": None, "region": "Innlandet", "categories": ["Bygg og anlegg", "Ledelse"], "posted": "2026-12-09",
                                 "closes": "2027-01-19", "deadline_as_written": "19.01.2027", "valid_through": "2027-01-20T00:00:00+01:00",
                                 "deadline_conflict": False}])
        self.assertIn("the sitemap names 1 advert(s), the list states 84: **1 emitted**, 0 past their closing date", err)
        self.assertNotIn("differ", err)
        self.assertEqual(code, 0)

    def test_the_date_decides_and_the_last_day_is_still_open(self):
        mod = _mod()
        ads = {"1": self._ad("09.12.2026", "2026-12-10T14:28:33+01:00"), "2": self._ad("10.12.2026", "2026-12-11T00:00:00+01:00"),
               "3": self._ad("Snarast", "2026-12-10T12:30:57+01:00"), "4": self._ad("Løpende", "2026-12-11T09:00:00+01:00")}
        code, recs, err, _ = _run(mod, self._pages(mod, ads), TODAY)
        self.assertEqual([(r["id"], r["closes"], r["deadline_as_written"], r["deadline_conflict"]) for r in recs],
                         [("4", "2026-12-10", "Løpende", False), ("2", "2026-12-10", "10.12.2026", False)])
        self.assertIn("**2 emitted**, 2 past their closing date and set aside", err)

    def test_two_dates_that_differ_are_both_said_and_the_later_stands(self):
        mod = _mod()
        ads = {"1": self._ad("17.01.2026", "2026-12-18T15:11:37+01:00"), "2": self._ad("06.12.2026", "2026-12-11T00:00:00+01:00", "2026-11-26T10:00:00+01:00"),
               "3": self._ad("13.12.2026", "2026-12-12T12:23:52+01:00", "2026-10-05T10:00:00+02:00")}
        code, recs, err, _ = _run(mod, self._pages(mod, ads), TODAY)
        self.assertEqual([(r["id"], r["closes"], r["deadline_conflict"]) for r in recs],
                         [("3", "2026-12-13", True), ("2", "2026-12-10", True), ("1", "2026-12-17", True)])
        self.assertIn("3 advert(s) whose two closing dates differ", err)
        self.assertIn("1 (typed 17.01.2026, validThrough 2026-12-18T15:11:37+01:00)", err)

    def test_an_unread_advert_is_named_and_an_empty_sitemap_is_not_an_empty_board(self):
        mod = _mod()
        code, recs, err, _ = _run(mod, self._pages(mod, {"1": self._ad(), "2": None, "3": "<h1>x</h1>"}), TODAY)
        self.assertEqual(([r["id"] for r in recs], code), (["1"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._url('2')}: HTTP 404, no JobPosting", err)
        self.assertIn("2 unread", err)
        self.assertEqual(_run(mod, {mod.SITEMAP: "<urlset/>"}, TODAY)[0], mod.EXIT_PARTIAL)
        closed = self._pages(mod, {"1": self._ad("01.12.2026", "2026-12-02T00:00:00+01:00", "2026-11-01T00:00:00+01:00")})
        self.assertEqual(_run(mod, closed, TODAY)[:2], (mod.EXIT_BROKEN, []))

    def test_a_limit_is_counted(self):
        mod = _mod()
        code, recs, err, sent = _run(mod, self._pages(mod, {"1": self._ad(), "2": self._ad()}), TODAY, limit=1)
        self.assertEqual(([r["id"] for r in recs], len(sent), code), (["2"], 3, 0))
        self.assertIn("1 not opened (--limit)", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
