"""ResearchJobs.cz (`researchjobs_cz.py`, #2124): its guard, in its own file (#2096)."""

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


class ResearchJobsReadsItsSitemapAndCountsThesesAndInternshipsApart(unittest.TestCase):
    """#2124. Specimen LIVE 2026-12-10 08:2xZ, VERBATIM pieces of one advert (25243): its heading, its `<article>` tag, its fields and
    its `JobPosting`, whose `identifier` names ANOTHER advert. Only the description is replaced: the person in it is INVENTED."""

    TODAY = datetime.date(2026, 12, 10)
    AD = '<h1 class="page-title">(Un)Structural Biology of Wnt Signaling</h1>\n<h2 class="page-subtitle">\n<ul>\n<li class="job-type full-time">Plný úvazek</li>\n<li class="job-company">\nCEITEC MU\t\t\t</li>\n<li class="job-location"><i class="icon-location"></i> <a class="google_map_link" href="https://maps.google.com/maps?q=Jihomoravsk%C3%BD%20kraj&#038;zoom=14&#038;size=512x512&#038;maptype=roadmap&#038;sensor=false" target="_blank">Jihomoravský kraj</a></li>\n</ul>\n</h2>\n<article id="post-25243" class="post-25243 job_listing type-job_listing status-publish has-post-thumbnail hentry job_listing_region-jihomoravsky-kraj job_listing_category-e job_listing_type-full-time job_listing_type-dizertace job_listing_employer-vysoka-skola job_listing_institute-ceitec-mu job_listing_tag-euraxess">\n<div class="job_listing-categories">\n<a href="https://www.researchjobs.cz/kategorie práce/e/"><i class="icon-book-open"></i> E - Biovědy</a>\n</div>\n<script type="application/ld+json">{"@context":"http:\\/\\/schema.org\\/","@type":"JobPosting","datePosted":"2026-11-30T15:58:09+01:00","validThrough":"2027-02-28T23:59:59+01:00","title":"(Un)Structural Biology of Wnt Signaling","description":"Contact: Jana Vymy\\u0161len\\u00e1, jana.vymyslena@example.org, +420 601 234 567","hiringOrganization":{"@type":"Organization","name":"CEITEC MU","sameAs":"https:\\/\\/www.ceitec.eu\\/ls-mm-phd\\/","url":"https:\\/\\/www.ceitec.eu\\/ls-mm-phd\\/","logo":"https:\\/\\/www.researchjobs.cz\\/wp-content\\/uploads\\/2019\\/05\\/ceitec4-e1558302911765.jpg"},"identifier":{"@type":"PropertyValue","name":"CEITEC MU","value":"https:\\/\\/www.researchjobs.cz\\/job\\/dishevelled-internal-affairs-in-wnt-signaling\\/"},"jobLocation":{"@type":"Place","address":"Jihomoravsk\\u00fd kraj"}}</script>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2124_rj", os.path.join(SCRIPTS, "researchjobs_cz.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _swap(self, s, *pairs):
        for old, new, times in pairs:
            self.assertEqual(s.count(old), times, old)
            s = s.replace(old, new)
        return s

    def _ad(self, i, *pairs):
        return self._swap(self.AD.replace("25243", i), *pairs)

    def _at(self, i):
        return f"https://www.researchjobs.cz/job/{i}/"

    def _run(self, mod, pages, part=None, **kw):
        a = argparse.Namespace(**dict(dict(max_adverts=None, max_age=60, limit=None), **kw))
        one_, two = "https://www.researchjobs.cz/sitemap-1.xml", "https://www.researchjobs.cz/image-sitemap-1.xml"
        sent = []
        urls = ["https://www.researchjobs.cz/kontakt/"] + [self._at(i) for i in pages]
        base = {mod.INDEX: f"<sitemap><loc>{one_}</loc></sitemap><sitemap><loc>{two}</loc></sitemap>",
                one_: "".join(f"<url><loc>{u}</loc></url>" for u in urls) if part is None else part}

        def get(url):
            sent.append(url)
            got = base.get(url) or pages.get(url.split("/")[-2], (404, ""))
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
        code, recs, err, _ = self._run(mod, {"a": self.AD.replace("CEITEC MU", "CEITEC cv@text.invalid")})
        self.assertEqual((code, len(recs)), (0, 1), err)
        self.assertNotIn("text.invalid", json.dumps(recs))
        self.assertEqual((recs[0]["withheld_fields"], recs[0]["contacts_withheld"]), (["e-mail"], True))

    def test_an_advert_is_one_row_under_its_own_id_and_its_text_never_leaves(self):
        mod = self._mod()
        code, recs, err, sent = self._run(mod, {"a": self.AD})
        self.assertEqual((code, sent), (0, [mod.INDEX, "https://www.researchjobs.cz/sitemap-1.xml", self._at("a")]))
        self.assertEqual(recs, [{"source": "researchjobs", "country": "CZ", "ledger_id": "researchjobs:25243", "id": "25243", "url": self._at("a"),
                                 "title": "(Un)Structural Biology of Wnt Signaling", "employer": "CEITEC MU", "region": "Jihomoravský kraj",
                                 "fields": ["E - Biovědy"], "employment_as_shown": "Plný úvazek", "kind": "doctoral",
                                 "posted": "2026-11-30", "closes": "2027-02-28", "withheld_fields": []}])
        self.assertEqual(set(recs[0]), set(mod.KEEP) | {"withheld_fields"})
        for leak in ("Vymy", "@", "601 234"):
            self.assertNotIn(leak, json.dumps(recs, ensure_ascii=False))

    def test_the_date_decides_and_the_kinds_are_counted_apart(self):
        mod = self._mod()
        ends, thesis = '"validThrough":"2027-02-28T23:59:59+01:00",', " job_listing_type-dizertace"
        name = "(Un)Structural Biology of Wnt Signaling"
        posted = '"datePosted":"2026-11-30T15:58:09+01:00"'
        pages = {"a": self._ad("1", (ends, '"validThrough":"2026-12-10T23:59:59+01:00",', 1), (thesis, "", 1)),
                 "b": self._ad("2", (ends, '"validThrough":"2026-12-09T23:59:59+01:00",', 1)),
                 "c": self._ad("3", (ends, "", 1), (posted, '"datePosted":"2026-10-11"', 1), (thesis, " job_listing_type-staz", 1)),
                 "d": self._ad("4", (ends, "", 1), (posted, '"datePosted":"2016-11-04"', 1)), "e": self._ad("5", (ends, "", 1), (posted, '"x":""', 1)),
                 "f": (410, ""), "g": self._ad("6", ('"title":"' + name, '"title":"PhD position &amp;#8211; Wnt', 1), (name, "PhD position &#8211; Wnt", 1), (thesis, "", 1)),
                 "h": self._ad("7", (name, "Postdoktorand / Postdoc", 2), (thesis, "", 1)), "i": self._ad("7")}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual([(r["id"], r["kind"], r["closes"]) for r in recs],
                         [("1", "post", "2026-12-10"), ("3", "internship", None), ("6", "doctoral", "2027-02-28"), ("7", "post", "2027-02-28")])
        self.assertEqual((code, recs[2]["title"]), (0, "PhD position – Wnt"))
        self.assertIn("the sitemap names 9 advert(s), closed ones included: 9 opened. **4 emitted**, by kind {'post': 2, 'internship': 1, "
                      "'doctoral': 1}, 1 without a closing date · set aside: 1 past their closing date, 1 without one and older than 60 days, "
                      "1 without any date, 1 shown twice, 1 gone (404/410), 0 unread.", err)

    def test_what_is_not_read_is_named_and_a_bound_is_declared(self):
        mod = self._mod()
        other = self._ad("2", ('<h1 class="page-title">(Un)Structural', '<h1 class="page-title">Structural', 1))      # the posting is another advert's
        code, recs, err, sent = self._run(mod, {"a": self._ad("1"), "b": other, "c": (503, "")})
        self.assertEqual(([r["id"] for r in recs], code), (["1"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._at('b')}: HTTP 200, no posting of its own", err)
        self.assertIn(f"{self._at('c')}: HTTP 503, no posting of its own", err)
        for bound in ({"max_adverts": 1}, {"limit": 1}):
            code, recs, err, sent = self._run(mod, {"a": self._ad("1"), "b": self._ad("2")}, **bound)
            self.assertEqual((code, [r["id"] for r in recs], len(sent)), (0, ["1"], 3))
            self.assertIn("1 opened, **1 not opened (--max-adverts/--limit)**", err)
        self.assertEqual(self._run(mod, {}, part="<urlset></urlset>")[0], mod.EXIT_PARTIAL)
        self.assertEqual(self._run(mod, {"a": (404, "")})[0], mod.EXIT_BROKEN)

    def test_the_country_is_read_from_the_region_and_a_field_withholds_a_contact(self):
        mod = self._mod()
        abroad = self._ad("1", ("Jihomoravsk\\u00fd kraj", "Slovensko", 1))
        self.assertEqual([(r["country"], r["region"]) for r in self._run(mod, {"a": abroad})[1]], [(None, "Slovensko")])
        self.assertEqual(len(mod.REGIONS), 14)
        self.assertEqual(mod.text("Postdoc, jana.vymyslena@example.org, +420 601 234 567, 2026/8"),
                         "Postdoc, [e-mail withheld], [telephone withheld], 2026/8")


if __name__ == "__main__":
    unittest.main(verbosity=2)
