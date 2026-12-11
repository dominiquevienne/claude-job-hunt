import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import studentski_poslovi as P  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
B = "https://studentski-poslovi.hr"
# The `JobPosting` of advert 90247, VERBATIM from 2026-12-10, its description apart.
AD = {"@context": "https://schema.org/", "@type": "JobPosting", "title": "3D Design Wind ofshore & Chemical plants",
      "description": "Javite se na ivo@primjer.hr", "datePosted": "2026-12-02T06:19:55+00:00", "employmentType": "PART_TIME",
      "hiringOrganization": {"@type": "Organization", "name": "BPlantDesign d.o.o"},
      "validThrough": "2026-12-12T06:19:55+00:00",
      "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "Ulica 2", "addressLocality": "Zagreb",
                                                     "addressRegion": "Zagreb", "addressCountry": "HR"}},
      "baseSalary": {"@type": "MonetaryAmount", "currency": "EUR",
                     "value": {"@type": "QuantitativeValue", "unitText": "HOUR", "minValue": 8, "maxValue": 12}}}


def sitemap(*adverts, towns=("zagreb", "zadar", "slavonski-brod", "brod", "dakovo")):
    locs = [f"{B}/poslovi/{t}" for t in towns] + [f"{B}/poslovi/zupanija/istarska"] + [f"{B}/posao/{a}" for a in adverts]
    return "<urlset>" + "".join(f"<url>\n  <loc>{u}</loc>\n</url>" for u in locs) + "</urlset>"


def page(**k):
    return '<script type="application/ld+json">' + json.dumps({**AD, **k}) + "</script>"


class TheSitemapIsFilteredBeforeAnythingIsOpened(unittest.TestCase):
    """#2252: the search is refused in writing and the site asks for 10 s between requests."""

    def run_(self, smap, pages=None, **k):
        asked = []

        def get(url):
            asked.append(url)
            if url == P.SITEMAP:
                return smap if isinstance(smap, tuple) else (200, smap)
            r = (pages or {}).get(url.rsplit("-", 1)[1], page())
            return r if isinstance(r, tuple) else (200, r)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                P.cmd_list(argparse.Namespace(**{"town": None, "word": None, "max_adverts": 60, **k}), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_record_and_nothing_of_the_text(self):
        rows, *_ = self.run_(sitemap("3d-design-zagreb-90247"))
        self.assertEqual(rows, [{"source": "studentski_poslovi", "country": "HR", "ledger_id": "studentski_poslovi:90247",
                                 "id": "90247", "url": B + "/posao/3d-design-zagreb-90247",
                                 "title": "3D Design Wind ofshore & Chemical plants", "employer": "BPlantDesign d.o.o",
                                 "city": "Zagreb", "contract": "student", "posted": "2026-12-02", "closes": "2026-12-12",
                                 "pay_min": 8, "pay_max": 12, "pay_currency": "EUR", "pay_per": "HOUR", "description_chars": 27}])

    def test_one_single_pay_fills_both_bounds_and_no_pay_fills_none(self):
        one = {"currency": "EUR", "value": {"unitText": "HOUR", "value": 7.06}}
        rows, *_ = self.run_(sitemap("a-zagreb-2", "b-zagreb-1"), {"2": page(baseSalary=one), "1": page(baseSalary=None)})
        self.assertEqual([(r["pay_min"], r["pay_max"], r["pay_currency"]) for r in rows], [(7.06, 7.06, "EUR"), (None, None, None)])

    def test_a_town_opens_its_own_adverts_and_those_that_name_none(self):
        smap = sitemap("a-zagreb-5", "b-zadar-4", "c-slavonski-brod-3", "kreativni-asistent-2", "d-brod-1")
        there = {"addressLocality": "Slavonski Brod", "addressCountry": "HR"}
        rows, line, _, asked = self.run_(smap, {"3": page(jobLocation={"address": there})}, town="Slavonski Brod")
        self.assertEqual([u.rsplit("-", 1)[1] for u in asked[1:]], ["3", "2"])
        self.assertEqual([r["id"] for r in rows], ["3"])
        self.assertIn("1 whose address names no town", line)
        self.assertIn("1 in another town", line)

    def test_an_unknown_town_is_refused_and_nothing_is_opened(self):
        _, line, code, asked = self.run_(sitemap("a-zagreb-5"), town="Istarska")
        self.assertEqual((code, asked), (P.EXIT_BROKEN, [P.SITEMAP]))
        self.assertIn("no such town", line)

    def test_a_letter_of_the_language_is_written_as_the_site_writes_it(self):
        self.assertEqual([P.slug(x) for x in ("Đakovo", "Čakovec", "Slavonski Brod")], ["dakovo", "cakovec", "slavonski-brod"])

    def test_a_word_filters_the_addresses_and_the_newest_come_first(self):
        _, _, _, asked = self.run_(sitemap("konobar-zadar-7", "vozac-zadar-8", "konobar-zagreb-10"), word="Konobar")
        self.assertEqual([u.rsplit("-", 1)[1] for u in asked[1:]], ["10", "7"])

    def test_closed_stale_gone_and_unread_are_told_apart(self):
        rows, line, code, _ = self.run_(
            sitemap("a-zagreb-6", "a-zagreb-5", "a-zagreb-4", "a-zagreb-3", "a-zagreb-2"),
            {"6": page(validThrough="2026-12-09T10:00:00+00:00"), "5": page(validThrough=None, datePosted="2026-10-01"),
             "4": (404, ""), "3": "<html></html>", "2": page(validThrough="2026-12-10T23:00:00+00:00")})
        self.assertEqual(([r["id"] for r in rows], code), (["2"], P.EXIT_PARTIAL))
        for s in ("1 past their last day", "1 undated and older", "1 no longer there", "1 advert(s) unread"):
            self.assertIn(s, line)

    def test_the_ceiling_is_announced(self):
        rows, line, *_ = self.run_(sitemap("a-zagreb-3", "a-zagreb-2", "a-zagreb-1"), max_adverts=1)
        self.assertEqual([r["id"] for r in rows], ["3"])
        self.assertIn("2 not opened", line)

    def test_a_sitemap_with_no_advert_is_not_an_empty_board(self):
        self.assertEqual(self.run_(sitemap())[2], P.EXIT_PARTIAL)
        self.assertEqual(self.run_((503, ""))[2], P.EXIT_PARTIAL)

    def test_the_sites_own_delay_is_kept_even_if_its_rules_cannot_be_read(self):
        self.assertEqual(P._PACE.own, 10.0)


if __name__ == "__main__":
    unittest.main()
