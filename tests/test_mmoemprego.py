"""`mmoemprego.py` (#2643): invented rules, sitemap and pages in the site's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_mmoemprego", os.path.join(SCRIPTS, "mmoemprego.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = "https://emprego.mmo.co.mz"
SM = f"{B}/job_listing-sitemap.xml"
RULES = f"User-agent: *\nDisallow: /wp-admin/\nSitemap: {B}/sitemap.xml\nSitemap: {SM}\n"


def vaga(slug):
    return f"{B}/vaga/{slug}/"


def sitemap(urls):
    blocks = "".join(f"<url><loc>{u}</loc><lastmod>2026-12-20T10:00:00+00:00</lastmod>"
                     f"<image:image><image:loc>{B}/logo.png</image:loc></image:image></url>" for u in urls)
    return f'<?xml version="1.0"?><urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">{blocks}</urlset>'


def page(title="Contabilista inventado", country="MZ", posting=True):
    if not posting:
        return "<html><body><h1>Vaga</h1></body></html>"
    d = {"@context": "https://schema.org/", "@type": "JobPosting", "title": title,
         "datePosted": "2026-12-20T08:00:00+02:00", "validThrough": "2026-12-31T23:59:59+02:00",
         "employmentType": ["FULL_TIME"], "description": "<p>Texto da vaga que nunca é guardado.</p>",
         "hiringOrganization": {"@type": "Organization", "name": "Empresa Inventada"},
         "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Beira",
                                                        "addressCountry": country}}}
    return f'<html><head><script type="application/ld+json">{json.dumps(d)}</script></head><body></body></html>'


class Run:
    def __init__(self, mod, pages):
        self.mod, self.pages, self.asked = mod, pages, []

    def __call__(self, url):
        self.asked.append(url)
        if url not in self.pages:
            raise AssertionError(f"composed or unexpected request: {url}")
        return self.pages[url]

    def go(self, *argv):
        self.mod.request = self
        sys.argv = ["mmoemprego.py", "list", *argv]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.main()
            except SystemExit as e:
                code = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code


class MmoEmpregoReadsTheDeclaredSitemapAndEachJobPosting(unittest.TestCase):
    def setUp(self):
        self.mod = load()

    def test_every_vacancy_is_emitted_with_its_fields_and_no_ad_text(self):
        r = Run(self.mod, {self.mod.ROBOTS: (200, RULES), SM: (200, sitemap([f"{B}/vagas/", vaga("a-um"), vaga("b-dois")])),
                           vaga("a-um"): (200, page()), vaga("b-dois"): (200, page("Motorista"))})
        recs, err, code = r.go()
        self.assertEqual(code, 0, err)
        self.assertEqual([x["id"] for x in recs], ["a-um", "b-dois"])
        x = recs[0]
        self.assertEqual((x["title"], x["employer"], x["place"], x["country"]),
                         ("Contabilista inventado", "Empresa Inventada", "Beira", "MZ"))
        self.assertEqual(x["ledger_id"], "mmoemprego:a-um")
        self.assertNotIn("description", x)
        self.assertNotIn("nunca", json.dumps(recs))
        self.assertIn("2 vacancy page(s), 1 other set aside", err)

    def test_the_image_loc_is_never_counted_as_an_address(self):
        got = self.mod.entries(sitemap([vaga("a-um")]))
        self.assertEqual([u for u, _ in got], [vaga("a-um")])

    def test_the_sitemap_comes_from_the_rules_and_is_never_composed(self):
        r = Run(self.mod, {self.mod.ROBOTS: (200, "User-agent: *\nDisallow:\n")})
        recs, err, code = r.go()
        self.assertEqual((recs, code), ([], 6))
        self.assertEqual(r.asked, [self.mod.ROBOTS])
        self.assertIn("nothing composed", err)

    def test_a_sitemap_declared_on_another_host_is_not_taken(self):
        self.assertIsNone(self.mod.declared_sitemap("Sitemap: https://outro.example/job_listing-sitemap.xml\n"))
        self.assertEqual(self.mod.declared_sitemap(RULES), SM)

    def test_a_page_without_jobposting_makes_the_run_partial(self):
        r = Run(self.mod, {self.mod.ROBOTS: (200, RULES), SM: (200, sitemap([vaga("a-um"), vaga("b-dois")])),
                           vaga("a-um"): (200, page()), vaga("b-dois"): (200, page(posting=False))})
        recs, err, code = r.go()
        self.assertEqual(code, 6)
        self.assertEqual([x["id"] for x in recs], ["a-um"])
        self.assertIn("b-dois", err)

    def test_a_page_that_is_not_200_makes_the_run_partial(self):
        r = Run(self.mod, {self.mod.ROBOTS: (200, RULES), SM: (200, sitemap([vaga("a-um")])), vaga("a-um"): (404, "")})
        recs, err, code = r.go()
        self.assertEqual((recs, code), ([], 6))
        self.assertIn("HTTP 404", err)

    def test_a_sitemap_with_no_vacancy_is_not_an_empty_board(self):
        r = Run(self.mod, {self.mod.ROBOTS: (200, RULES), SM: (200, sitemap([f"{B}/vagas/"]))})
        recs, err, code = r.go()
        self.assertEqual((recs, code), ([], 6))
        self.assertIn("cannot tell", err)

    def test_a_url_block_without_loc_is_skipped(self):
        got = self.mod.entries(f"<urlset><url><lastmod>2026-12-20</lastmod></url><url><loc>{vaga('a-um')}</loc></url></urlset>")
        self.assertEqual(got, [(vaga("a-um"), None)])

    def test_a_jobposting_without_a_title_is_unreadable(self):
        rec, why = self.mod.record(vaga("a-um"), None, page(title=""))
        self.assertIsNone(rec)
        self.assertIn("without a title", why)

    def test_a_country_that_is_not_a_code_is_null(self):
        rec, why = self.mod.record(vaga("a-um"), None, page(country="Moçambique"))
        self.assertIsNone(why)
        self.assertIsNone(rec["country"])

    def test_limit_reads_only_that_many_pages(self):
        r = Run(self.mod, {self.mod.ROBOTS: (200, RULES), SM: (200, sitemap([vaga("a-um"), vaga("b-dois")])),
                           vaga("a-um"): (200, page())})
        recs, err, code = r.go("--limit", "1")
        self.assertEqual((len(recs), code), (1, 0))
        self.assertNotIn(vaga("b-dois"), r.asked)


if __name__ == "__main__":
    unittest.main()
