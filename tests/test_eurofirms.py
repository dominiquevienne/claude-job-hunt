"""eurofirms.py reads Eurofirms Spain's own job host (#1025).

Measured LIVE 2026-12-18: `jobs.eurofirms.com/sitemap_es-ES_offers.xml` lists 1 356
`/es/es/<town>/<slug>-<NNN>-<NNNNNN>` with a lastmod each; every advert carries a
JobPosting whose `identifier.value` repeats the address's id; the search page states
«1373 resultados». The fixtures are INVENTED on that shape: no advert text and no
personal data are copied. Both directions.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
B = "https://jobs.eurofirms.com"

SITEMAP = (
    "<urlset>"
    f"<url><loc>{B}/es/es/madrid/teleoperador-a-164-000001</loc><lastmod>2026-12-17</lastmod></url>"
    f"<url><loc>{B}/es/es/irun/conductor-a-camion-159-000002</loc><lastmod>2026-11-02</lastmod></url>"
    f"<url><loc>{B}/es/es/madrid/teleoperador-a-164-000001</loc><lastmod>2026-12-17</lastmod></url>"
    f"<url><loc>{B}/es/es/buscador-Ofertas-Empleo</loc></url>"
    f"<url><loc>{B}/es/es/madrid/teleoperador-a-164-000003?utm=x</loc></url>"
    f"<url><loc>https://jobs.eurofirms.com.evil.example/es/es/x/y-001-000004</loc></url>"
    f"<url><loc>{B}/ca/es/madrid/teleoperador-a-164-000005</loc></url>"
    "</urlset>")


def ad(ident="164-000001"):
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": "Teleoperador/a",
          "description": "<p>Llama al 600 000 000 o escribe a seleccion@example.es</p>",
          "datePosted": "2026-12-17T09:00:00", "validThrough": "2027-01-01T09:00:00",
          "hiringOrganization": {"@type": "Organization", "name": "EUROFIRMS GROUP"},
          "jobLocation": {"@type": "Place", "address": {"addressLocality": "Madrid", "addressRegion": "Madrid", "addressCountry": "ES"}},
          "employmentType": "TEMPORARY", "workHours": "Jornada completa",
          "identifier": {"@type": "PropertyValue", "name": "EUROFIRMS GROUP", "value": ident}}
    return f'<html><script type="application/ld+json">{json.dumps(jp)}</script></html>'


class EurofirmsReadsItsOffersSitemapThenEachJobPosting(unittest.TestCase):

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t1025_eu", os.path.join(SCRIPTS, "eurofirms.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def _run(self, fn, ns, pages=None):
        mod = self._mod()
        asked = []
        pages = pages or {}

        def fake(url):
            asked.append(url)
            if url in pages:
                return pages[url]
            if url.endswith("sitemap_es-ES_offers.xml"):
                return 200, SITEMAP
            if url.endswith("buscador-Ofertas-Empleo"):
                return 200, "<h1>1.373 resultados</h1>"
            return 200, ad(url.rsplit("-", 2)[-2] + "-" + url.rsplit("-", 1)[-1])
        mod.fetch = fake
        out, err = io.StringIO(), io.StringIO()
        rc = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                getattr(mod, fn)(ns)
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), rc, asked

    def test_discover_keeps_only_this_hosts_spanish_advert_addresses_once(self):
        rows, err, rc, asked = self._run("cmd_discover", argparse.Namespace(since=None))
        self.assertEqual([r["id"] for r in rows], ["164-000001", "159-000002"])
        self.assertEqual(asked, [f"{B}/sitemap_es-ES_offers.xml"])
        self.assertIn("2 distinct advert address(es)", err)
        self.assertEqual(rc, 0)

    def test_since_filters_on_the_lastmod_before_any_advert_is_read(self):
        rows, err, rc, asked = self._run("cmd_search", argparse.Namespace(since="2026-12-01", limit=None, no_site_total=True))
        self.assertEqual(([r["id"] for r in rows], rc), (["164-000001"], 0), err)
        self.assertEqual([u for u in asked if "/es/es/" in u], [f"{B}/es/es/madrid/teleoperador-a-164-000001"])

    def test_the_record_carries_the_jobposting_and_copies_no_contact(self):
        rows, err, rc, _ = self._run("cmd_search", argparse.Namespace(since=None, limit=1, no_site_total=True))
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["title"], r["employer"], r["location"], r["region"], r["country"],
                          r["posted"], r["closes"], r["contract"], r["reference"]),
                         ("eurofirms:164-000001", "Teleoperador/a", "EUROFIRMS GROUP", "Madrid", "Madrid", "ES",
                          "2026-12-17", "2027-01-01", "TEMPORARY", "164-000001"))
        blob = json.dumps(rows)
        self.assertNotIn("600 000 000", blob)
        self.assertNotIn("example.es", blob)
        self.assertGreater(r["description_chars"], 0)

    def test_the_sites_count_is_printed_beside_the_sitemaps(self):
        rows, err, rc, asked = self._run("cmd_search", argparse.Namespace(since="2026-12-01", limit=None, no_site_total=False))
        self.assertIn("2 in the sitemap, the site states 1373 resultados — 1371 more on the site", err)
        self.assertEqual(asked[-1], f"{B}/es/es/buscador-Ofertas-Empleo")

    def test_a_gone_advert_is_counted_and_the_run_goes_on(self):
        pages = {f"{B}/es/es/madrid/teleoperador-a-164-000001": (404, "")}
        rows, err, rc, _ = self._run("cmd_search", argparse.Namespace(since=None, limit=None, no_site_total=True), pages)
        self.assertEqual(([r["id"] for r in rows], rc), (["159-000002"], 0), err)
        self.assertIn("1 emitted, 1 gone (404/410)", err)

    def test_an_advert_without_jobposting_makes_the_run_partial(self):
        pages = {f"{B}/es/es/irun/conductor-a-camion-159-000002": (200, "<html>no data</html>")}
        rows, err, rc, _ = self._run("cmd_search", argparse.Namespace(since=None, limit=None, no_site_total=True), pages)
        self.assertEqual((len(rows), rc), (1, 6), err)

    def test_a_sitemap_without_any_advert_address_is_a_misreading_not_an_empty_board(self):
        mod = self._mod()
        mod.fetch = lambda url: (200, f"<urlset><url><loc>{B}/es/es/buscador-Ofertas-Empleo</loc></url></urlset>")
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as cm:
            mod.cmd_discover(argparse.Namespace(since=None))
        self.assertEqual(cm.exception.code, 6)
        self.assertIn("a misreading, not an empty board", err.getvalue())


if __name__ == "__main__":
    unittest.main()
