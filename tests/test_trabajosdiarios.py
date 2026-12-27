"""trabajosdiarios.py reads Trabajos Diarios Honduras (#2944).

Measured 2026-12-26 on the one list page: «Ofertas de Empleo: 1 - 12 de 77 resultados», 12
`<div class="card shadow-sm border-0 mb-3">` with `/trabajo/<id>/<slug>`, `<h3>` title, `<p>`
company, a contract badge whose tag breaks across lines, place and DD/MM/YYYY date; links to
`?page=2..7`. The fixtures are INVENTED on that shape.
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

LIST = "https://hn.trabajosdiarios.com/ofertas-trabajo"


def card(n, title="Asesor de ejemplo", company="Empresa Ejemplo", link=True):
    a = f'<a href="/trabajo/{n}/asesor-de-ejemplo" data-enlace-oferta="1" class="x">' if link else '<div>'
    return (f'<div class="card shadow-sm border-0 mb-3"> <div class="card-body"> {a} <div class="d-flex"> '
            f'<img alt="Logo"> <div> <h3 class="fw-bold">{title}</h3> <p class="text-secondary">{company}</p> '
            f'</div> </div> <p class="font_4">Extracto …</p> <div class="d-flex"> <span\n      '
            f'class="badge badge_celeste_suave rounded-3 font_5">\n   Tiempo Completo\n  </span> </div> '
            f'<div class="row"> <div class="col"> <span class="text-dark">Ciudad Ejemplo, Depto</span> </div> '
            f'<div class="col"> <span class="text-dark"> 18/12/2026 </span> </div> </div> </a> </div> </div>')


def page(cards, total, next_n=None):
    nxt = f'<a href="{LIST}?page={next_n}">{next_n}</a>' if next_n else ""
    return (f'<html><body><h2><span class="texto_celeste"> Ofertas de Empleo: 1 - {len(cards)} de {total} resultados '
            f'</span></h2>{"".join(cards)}<nav>{nxt}</nav></body></html>')


class TrabajosDiarios(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2944_td", os.path.join(SCRIPTS, "trabajosdiarios.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None):
        out, err, asked = io.StringIO(), io.StringIO(), []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_every_card_becomes_a_record(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([card(101), card(102)], 2))})
        self.assertIsNone(rc, err)
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["url"], r["employer"], r["location"], r["contract"], r["posted"], r["country"]),
                         ("trabajosdiarios:101", "https://hn.trabajosdiarios.com/trabajo/101/asesor-de-ejemplo",
                          "Empresa Ejemplo", "Ciudad Ejemplo, Depto", "Tiempo Completo", "2026-12-18", "HN"))

    def test_the_linked_pages_are_followed(self):
        m = self._m()
        p2 = f"{LIST}?page=2"
        rc, recs, err, asked = self._run(m, {LIST: (200, page([card(101)], 2, next_n=2)), p2: (200, page([card(102)], 2))})
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, p2])
        self.assertIn("2 read on 2 page(s) against 2 stated", err)

    def test_a_pager_that_links_a_far_page_first_still_leads_to_the_next(self):
        m = self._m()
        p2 = f"{LIST}?page=2"
        first = page([card(101)], 2, next_n=2).replace("<nav>", f'<nav><a href="{LIST}?page=7">7</a>')
        _, _, _, asked = self._run(m, {LIST: (200, first), p2: (200, page([card(102)], 2))})
        self.assertEqual(asked, [LIST, p2])

    def test_fewer_offers_than_stated_is_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, page([card(101)], 77))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 offer(s) read against 77 stated", err)

    def test_a_linked_page_that_fails_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([card(101)], 2, next_n=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("page 2", err)

    def test_the_page_cap_is_partial(self):
        m = self._m()
        pages = {LIST: (200, page([card(1)], 999, next_n=2))}
        for n in range(2, m.PAGE_CAP + 2):
            pages[f"{LIST}?page={n}"] = (200, page([card(n)], 999, next_n=n + 1))
        rc, _, err, asked = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(asked), m.PAGE_CAP)
        self.assertIn("page cap", err)

    def test_a_card_with_no_link_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([card(101, link=False), card(102)], 1))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["102"])

    def test_a_first_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, "<html><body>Nada</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_company_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101, company="Empresa — rh@example.org")], 1))})
        self.assertNotIn("rh@example.org", recs[0]["employer"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101)], 1))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([card(101), card(102)], 2))}, limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
