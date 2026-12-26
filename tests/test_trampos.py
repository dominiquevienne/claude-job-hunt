"""trampos.py reads Trampos' offers from the declared sitemap, completed from the offers page (#2915).

Measured 2026-12-26: `/oportunidades` embeds `window.initialLoad = function(store) { return {
config: {...} } }` with `highlighted_opportunities` and `opportunity_groups[].opportunities`
(39 distinct, no address); `sitemaps/sitemap.xml.gz` lists 6 073 entries, 147 of them
`/oportunidades/<id>-<slug>`. Off by default. The fixtures are INVENTED on that shape.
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
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://trampos.co/oportunidades"
SITEMAP = "https://trampos.co/sitemaps/sitemap.xml.gz"


def hi(n, name="Analista de Exemplo", state="SP", home=False):
    o = {"id": n, "name": name, "type_name": "Emprego", "category_name": "Mídia", "company_name": "Empresa Exemplo",
         "published_at": "2026-12-25T11:20:05.000-03:00"}
    o.update({"home_office": True} if home else {"state": state, "city": "Cidade Exemplo"})
    return o


def grouped(n, name="analista de exemplo"):
    return {"id": n, "type_name": ["Estágio"], "name": name, "category_name": ["Atendimento"],
            "company_name": "Outra Empresa", "state": "RS", "city": "Porto Exemplo", "published_at": "2026-12-24T10:00:00Z"}


def page(highlights, groups=()):
    config = {"blog_feeds": [], "highlighted_opportunities": list(highlights),
              "opportunity_groups": [{"name": "mais recentes!", "opportunities": list(groups)}, {"name": "vazio", "opportunities": []}]}
    return ("<html><body><script>window.initialLoad = function(store) {\n        return {\n          config: "
            + json.dumps(config, ensure_ascii=False) + "\n        };\n      }\n  </script></body></html>")


def sitemap(*locs):
    return ("<urlset>" + "".join(f"<url><loc>{u}</loc><lastmod>2026-12-20T10:00:00-03:00</lastmod></url>" for u in locs)
            + "</urlset>")


def offer(n, slug="analista-de-exemplo"):
    return f"https://trampos.co/oportunidades/{n}-{slug}"


class Trampos(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2915_tr", os.path.join(SCRIPTS, "trampos.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None):
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), lambda url: pages.get(url, (404, "")))
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue()

    def test_sitemap_addresses_completed_from_the_page(self):
        m = self._m()
        pages = {LIST: (200, page([hi(11), hi(12, home=True)], [grouped(13), hi(11)])),
                 SITEMAP: (200, sitemap("https://trampos.co", "https://trampos.co/empresa-exemplo",
                                        offer(11), offer(12), offer(13), offer(14, "designer-grafico-2"), offer(11)))}
        rc, recs, err = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["ledger_id"] for r in recs], ["trampos:11", "trampos:12", "trampos:13", "trampos:14"])
        a, b, c, d = recs
        self.assertEqual((a["title"], a["employer"], a["location"], a["contract"], a["posted"], a["changed"], a["country"]),
                         ("Analista de Exemplo", "Empresa Exemplo", "Cidade Exemplo, SP", "Emprego", "2026-12-25",
                          "2026-12-20", "BR"))
        self.assertEqual(b["location"], "home office")
        self.assertEqual((c["contract"], c["category"]), ("Estágio", "Atendimento"))
        self.assertEqual((d["title"], d["title_from_address"], d["employer"]), ("designer grafico 2", True, None))
        self.assertFalse(a["title_from_address"])
        self.assertIn("4 offer addresses in the sitemap; 3 completed", err)

    def test_an_offer_of_the_page_absent_from_the_sitemap_is_counted_not_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, {LIST: (200, page([hi(11), hi(99)])), SITEMAP: (200, sitemap(offer(11)))})
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["11"])
        self.assertIn("1 offer(s) of the page not in the sitemap", err)

    def test_a_page_that_fails_is_partial_and_titles_come_from_addresses(self):
        m = self._m()
        rc, recs, err = self._run(m, {LIST: (503, ""), SITEMAP: (200, sitemap(offer(11)))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertTrue(recs[0]["title_from_address"])
        self.assertIn("no initialLoad", err)

    def test_a_page_with_no_initial_load_is_partial(self):
        m = self._m()
        rc, recs, _ = self._run(m, {LIST: (200, "<html>nada</html>"), SITEMAP: (200, sitemap(offer(11)))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)

    def test_a_sitemap_that_fails_is_broken(self):
        m = self._m()
        rc, _, _ = self._run(m, {LIST: (200, page([hi(11)]))})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_sitemap_with_no_offer_address_is_a_misreading(self):
        m = self._m()
        rc, _, err = self._run(m, {LIST: (200, page([hi(11)])), SITEMAP: (200, sitemap("https://trampos.co/empresa-exemplo"))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_contact_in_a_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _ = self._run(m, {LIST: (200, page([hi(11, name="Vendedor rh@example.org"), hi(12)])),
                                   SITEMAP: (200, sitemap(offer(11), offer(12)))})
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])
        self.assertNotIn("contacts_withheld", recs[1])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, {LIST: (200, page([])), SITEMAP: (200, sitemap(offer(11), offer(12)))}, limit=1)
        self.assertEqual(len(recs), 1)

    def test_off_by_default_nothing_is_sent(self):
        m = self._m()
        sent = []
        with mock.patch.object(m._refusal, "answer", return_value=(False, "trampos: off")), \
                mock.patch.object(m._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                m.fetch(LIST)
        self.assertEqual((e.exception.code, sent), (m.EXIT_REFUSED, []))
        self.assertIn("trampos: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
