"""ninetyninejobs.py reads the first page of 99jobs' public search (#2916).

Measured 2026-12-26 on the one page: `count_opportunities` 3 877, 25 `<a class="opportunity-card">`
(a featured block repeats offers of the main list), 20 distinct offers at
`https://<company>.99jobs.com/vagas/<id>-<slug>?utm_…`, `<h1>` title cut with «...», level and
mode labels, place, company `<h2>`. The fixtures are INVENTED on that shape.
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


def card(n, title="Analista de exemplo", place="Cidade Exemplo, SP", company="Empresa Exemplo",
         host="exemplo.99jobs.com"):
    return (f'<a class="opportunity-card" href="https://{host}/vagas/{n}-analista-de-exemplo?utm_source=x&amp;utm_id=001">'
            f' <div class="opportunity-card-content"> <h1>{title}</h1> <div class="opportunity-labels"> '
            f'<span class="opportunity-label opportunity-label-level"> Analista </span> '
            f'<span class="opportunity-label opportunity-label-acting-mode">Remota</span> </div> '
            f'<div class="opportunity-address"> <img alt="" /> <p> {place} </p> </div> '
            f'<div class="opportunity-company"> <div class="opportunity-company-infos"> <h2> {company} </h2> '
            f'<span class="company-score">3.9</span> </div> </div> <button class="btn">Eu quero!</button> </div> </a>')


def page(featured, main, total=None):
    n = len(set(featured) | set(main)) if total is None else total
    return (f'<html><body><div class="featured">{"".join(card(i) for i in featured)}</div>'
            f'<div class="opportunities-list"> <input type="hidden" name="count_opportunities" value="{n}"> '
            f'{"".join(card(i) for i in main)} </div><button>Ver Mais</button></body></html>')


class NinetyNineJobs(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2916_99", os.path.join(SCRIPTS, "ninetyninejobs.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, code=200, limit=None):
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), lambda url: (code, body))
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue()

    def test_every_offer_once_without_its_tracking_query(self):
        m = self._m()
        rc, recs, err = self._run(m, page([501], [501, 502], total=3877))
        self.assertIsNone(rc, err)
        self.assertEqual([r["ledger_id"] for r in recs], ["99jobs:501", "99jobs:502"])
        r = recs[0]
        self.assertEqual((r["url"], r["employer"], r["location"], r["country"], r["level"], r["workplace"]),
                         ("https://exemplo.99jobs.com/vagas/501-analista-de-exemplo", "Empresa Exemplo",
                          "Cidade Exemplo, SP", "BR", "Analista", "Remota"))
        self.assertIn("2 distinct on the first page of 3877 stated — a declared sample", err)

    def test_a_cut_title_is_flagged(self):
        m = self._m()
        _, recs, _ = self._run(m, f'<html><body>{card(501, title="ATENDENTE DE EXEMPLO - SEM EXPERIÊNC...")}</body></html>')
        self.assertTrue(recs[0]["title_truncated"])

    def test_a_place_outside_brazil_leaves_the_country_null(self):
        m = self._m()
        _, recs, _ = self._run(m, f'<html><body>{card(501, place="Ciudad Ejemplo, Mendoza")}</body></html>')
        self.assertIsNone(recs[0]["country"])

    def test_a_card_off_the_99jobs_hosts_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, f'<html><body>{card(501, host="elsewhere.example")}{card(502)}</body></html>')
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["502"])
        self.assertIn("1 card(s) with no 99jobs offer address", err)

    def test_a_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, _, err = self._run(m, "<html><body>Nada</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _ = self._run(m, f'<html><body>{card(501, title="Vendedor rh@example.org")}</body></html>')
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _ = self._run(m, page([], [501]))
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([], [501, 502]), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
