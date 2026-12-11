"""HOGAPAGE (`hogapage.py`, #2146): its guard, in its own file (#2096)."""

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


class HogapageOpensTheNewestAdvertsOfItsSitemapAndLetsTheDateDecide(unittest.TestCase):
    """#2146. Specimens LIVE 2026-12-10 08:16–08:17Z, VERBATIM: one `<url>` of the jobs sitemap and the `JobPosting` of the
    same advert (13088-CRH). Only its description is cut, and an INVENTED person, address and number stand in its place."""

    TODAY = datetime.date(2026, 12, 10)
    URL = '<url><loc>https://www.hogapage.de/jobs/auszubildende-hotelfachmann-frau-in-donaueschingen/13088-CRH/</loc><lastmod>2026-10-14</lastmod><changefreq>daily</changefreq><priority>0.2</priority></url>'
    AD = '<div data-uid=13088-CRH id=hp_job-offer-container><script type=application/ld+json>\n    {\n      "@context" : "https://schema.org/",\n      "@type" : "JobPosting",\n      "title" : "Auszubildende Hotelfach (m/w/d)",\n  "description" : "\\u003Cp\\u003EErika Muster, erika.muster@example.org, 0831 5550123\\u003C/p\\u003E",\n  "datePosted" : "2026-10-13",\n  "validThrough" : "2027-01-10T23:59",\n  "industry" : "Hotellerie/Beherbergung",\n  "qualifications" : "Auszubildender/Lehrling",\n  "employmentType" : ["FULL_TIME"],\n  "directApply" : true,\n  "hiringOrganization" : {\n    "@type" : "Organization",\n    "name" : "SEVERIN´s Resort &amp; Spa ÖSCHBERGHOF",\n    "sameAs" : "http://www.oeschberghof.com",\n    "logo" : "https://www.hogapage.de/media/thumbs/jobboerse/companies/dd3938/company_offices/dd9781/der-oeschberghof_168x168.jpg"\n    },\n    "identifier": {\n      "@type": "PropertyValue",\n      "name": "SEVERIN´s Resort &amp; Spa ÖSCHBERGHOF",\n    "value": "13088-CRH"\n  },\n  "jobLocation": {\n  "@type": "Place",\n    "address": {\n        "@type": "PostalAddress",\n    "streetAddress": "Golfplatz 1",\n        "addressRegion": "Baden-Württemberg",\n        "addressLocality": "Donaueschingen",\n        "postalCode": "78166",\n        "addressCountry": "DE"\n    },\n    "geo": {\n        "@type": "GeoCoordinates",\n        "latitude": "None",\n        "longitude": "None"\n    }\n  }\n}\n</script>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2146_hp", os.path.join(SCRIPTS, "hogapage.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _swap(self, s, *pairs):
        for old, new in pairs:
            self.assertEqual(s.count(old), 1, old)
            s = s.replace(old, new)
        return s

    def _entry(self, i, mod="2026-10-14"):
        return self._swap(self.URL, ("13088-CRH", i), ("2026-10-14", mod))

    def _ad(self, i, *pairs):
        return self._swap(self.AD.replace("13088-CRH", i), *pairs)

    def _at(self, i):
        return f"https://www.hogapage.de/jobs/auszubildende-hotelfachmann-frau-in-donaueschingen/{i}/"

    def _run(self, mod, entries, pages, **kw):
        a = argparse.Namespace(**dict(dict(max_adverts=150, full=False, max_age=60, limit=None), **kw))
        sent = []

        def get(url):
            sent.append(url)
            if url == mod.SITEMAP:
                return 200, "<urlset>" + "".join(entries) + "</urlset>"
            got = pages.get(url, (404, ""))
            return got if isinstance(got, tuple) else (200, got)
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(a, get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def test_a_contact_typed_in_the_title_is_taken_out_and_said(self):
        mod = self._mod()
        code, recs, err, _ = self._run(mod, [self.URL], {
            self._at("13088-CRH"): self.AD.replace('"title" : "Auszubildende', '"title" : "cv@text.invalid Auszubildende')})
        self.assertEqual((code, len(recs)), (0, 1), err)
        self.assertNotIn("text.invalid", json.dumps(recs))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["e-mail"], True))

    def test_an_advert_is_one_row_and_its_text_never_leaves(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, [self.URL], {self._at("13088-CRH"): self.AD})
        self.assertEqual((code, sent), (0, [mod.SITEMAP, self._at("13088-CRH")]))
        self.assertEqual(recs, [{"source": "hogapage", "country": "DE", "ledger_id": "hogapage:13088-CRH", "id": "13088-CRH",
                                 "url": self._at("13088-CRH"), "title": "Auszubildende Hotelfach (m/w/d)",
                                 "employer": "SEVERIN´s Resort & Spa ÖSCHBERGHOF", "city": "Donaueschingen", "region": "Baden-Württemberg",
                                 "postal_code": "78166", "industry": "Hotellerie/Beherbergung", "qualifications": "Auszubildender/Lehrling",
                                 "apprenticeship": True, "employment_type": ["FULL_TIME"], "posted": "2026-10-13", "closes": "2027-01-10",
                                 "listed_on": "2026-10-14", "withheld_fields": []}])
        self.assertEqual(set(recs[0]), set(mod.KEEP) | {"withheld_fields"})
        for leak in ("Muster", "@", "5550123", "Golfplatz"):
            self.assertNotIn(leak, json.dumps(recs))
        self.assertIn("(1 apprenticeship(s), counted apart; by country {'DE': 1})", err)

    def test_the_date_decides_and_every_advert_opened_is_accounted_for(self):
        mod = self._mod()
        ends, posted = '"validThrough" : "2027-01-10T23:59"', '"datePosted" : "2026-10-13"'
        none = (ends, '"validThrough" : ""')
        ads = {"A-1": self._ad("A-1", (ends, '"validThrough" : "2026-12-10T23:59"')), "A-2": self._ad("A-2", (ends, '"validThrough" : "2026-12-09T23:59"')),
               "A-3": self._ad("A-3", none, (posted, '"datePosted" : "2026-10-11"')), "A-4": self._ad("A-4", none, (posted, '"datePosted" : "2026-10-10"')),
               "A-5": self._ad("A-5", none, (posted, '"datePosted" : ""')), "A-6": (410, ""),
               "A-7": self._ad("A-7", ('"Auszubildender/Lehrling"', '"Fachkraft"'), ('"addressCountry": "DE"', '"addressCountry": "AT"')),
               "A-8": self._ad("A-8", ('"Auszubildender/Lehrling"', '""'))}
        code, recs, err, sent = self._run(mod, [self._entry(i) for i in ads], {self._at(i): p for i, p in ads.items()})
        self.assertEqual([(r["id"], r["closes"], r["apprenticeship"], r["country"]) for r in recs],
                         [("A-1", "2026-12-10", True, "DE"), ("A-3", None, True, "DE"), ("A-7", "2027-01-10", False, "AT"), ("A-8", "2027-01-10", None, "DE")])
        self.assertEqual(code, 0)
        self.assertIn("the jobs sitemap names 8 advert(s): 8 opened, newest first, all of them. **4 emitted** (2 apprenticeship(s), counted apart; "
                      "by country {'DE': 3, 'AT': 1}) · set aside: 1 past their closing date, 1 without one and older than 60 days, "
                      "1 without any date, 1 gone (404/410), 0 unread.", err)

    def test_the_default_is_a_declared_sample_of_the_newest(self):
        mod = self._mod()
        entries = [self._entry("B-1", "2026-11-01"), self._entry("B-2", "2026-12-09"), self._entry("B-3", "2026-12-10"), self._entry("B-3", "2026-12-10"),
                   "<url><loc>https://www.hogapage.de/jobs/</loc></url>"]
        pages = {self._at(i): self._ad(i) for i in ("B-1", "B-2", "B-3")}
        code, recs, err, sent = self._run(mod, entries, pages, max_adverts=2)
        self.assertEqual(([r["id"] for r in recs], code), (["B-3", "B-2"], 0))
        self.assertIn("names 3 advert(s) and 1 other address(es): 2 opened, newest first, **a sample: 1 not opened", err)
        self.assertEqual([r["id"] for r in self._run(mod, entries, pages, max_adverts=2, full=True)[1]], ["B-3", "B-2", "B-1"])
        self.assertEqual([r["id"] for r in self._run(mod, entries, pages, limit=1)[1]], ["B-3"])

    def test_an_unread_advert_is_named_and_nothing_read_is_never_a_success(self):
        mod = self._mod()
        entries = [self._entry("C-1"), self._entry("C-2"), self._entry("C-3")]
        pages = {self._at("C-1"): self._ad("C-1"), self._at("C-2"): (503, ""), self._at("C-3"): self._ad("C-9")}      # C-3 shows another advert
        code, recs, err, sent = self._run(mod, entries, pages)
        self.assertEqual(([r["id"] for r in recs], code), (["C-1"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._at('C-2')}: HTTP 503, no posting with the id C-2", err)
        self.assertIn(f"{self._at('C-3')}: HTTP 200, no posting with the id C-3", err)
        self.assertEqual(self._run(mod, [], {})[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run(mod, [self._entry("C-4")], {})[0], mod.EXIT_BROKEN)

    def test_a_field_withholds_an_address_and_a_number_and_keeps_the_rest(self):
        t = self._mod().text
        self.assertEqual(t("Koch (m/w/d), Bewerbung an erika.muster@example.org oder 0831 / 555 01 23"),
                         "Koch (m/w/d), Bewerbung an [e-mail withheld] oder [telephone withheld]")
        self.assertEqual(t("Koch ab 01.01.2027, 2.800 - 3.200 Euro &amp; 13. Gehalt"), "Koch ab 01.01.2027, 2.800 - 3.200 Euro & 13. Gehalt")
        self.assertIsNone(t("None"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
