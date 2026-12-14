"""`empleamas_hn.py` (#2135, Q60): Emplea+'s public offers, read from the two requests the page sends itself.

Standalone: nothing here reaches the network. `get` is a function over a dictionary; `gate` is reached only with the
rules stubbed.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
import checked_run  # noqa: E402
import empleamas_hn as em  # noqa: E402

TODAY = datetime.date(2026, 12, 14)


def offer(n, age=3, closes="25/01/2027", active=True, employer="Plasticos Ejemplo", vac=1, title=None):
    """The served shape of 2026-12-14, with invented values. The contact fields are present, as served, and filled
    with placeholders: the test is that none of them leaves."""
    posted = TODAY - datetime.timedelta(days=age)
    return {"id": n, "idOferta": f"00000000-0000-4000-8000-{n:012d}", "tituloOferta": title or f"Puesto {n}",
            "departamentoOferta_Laboral": "Cortés", "departamentoEmpresa": "Cortés", "municipioEmpresa": "San Pedro Sula",
            "areasProfesiones": "Producción", "fechaCreacion": posted.strftime("%d/%m/%Y"), "fechaFinPostulacion": closes,
            "finalizacionOferta": None, "cantidadPostulantes": 0, "nombreEmpresa": employer,
            "nombreComercialEmpesa": employer, "emailEmpresa": "contacto@empresa.invalid",
            "telefonoEmpresa": "+504 9999-8877", "direccionEMpresa": "Calle Inventada 1", "logoEmpresa": None,
            "vacantes": vac, "experiencia": "Minimo 2 años", "municipioOferta": "San Pedro Sula",
            "departamenteoOferta": "Cortés", "nivelEstudio": "Secundaria", "ofertaActiva": active,
            "diastrascurridos": age, "moneda": "Lempira", "examen": None, "camaraComercio": None}


def run(count, pages, full=False, days=60):
    """`(exit code, records, stderr, the (url, page) asked, the launcher's class)` of one `list`."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def get(url, page):
        asked.append((url, page))
        if url == em.COUNT:
            return (200, count) if count is not None else (503, None)
        return (200, pages[page]) if page in pages else (500, None)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            em.cmd_list(argparse.Namespace(full=full, days=days), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    classe = checked_run.verdict(code, out.getvalue(), err.getvalue(), em.RUN_CONTRACT, True)[0]
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), asked, classe


class TheRequest(unittest.TestCase):

    def test_the_body_is_the_pages_own_and_only_the_page_number_moves(self):
        # read from assets/Offers_public_available.226c438d.js on 2026-12-14: `contar` and `Lista_oferta`, with the
        # page's initial values (every department, every profession, no keyword, every age, `page: 20`)
        self.assertEqual(em.body(0), {"depto": "0", "profesion": "Todos", "nombreofer": "0", "PageSize": 20,
                                      "PageNumber": 0, "cantdias": 0})
        self.assertEqual({k: v for k, v in em.body(5).items() if k != "PageNumber"},
                         {k: v for k, v in em.body(0).items() if k != "PageNumber"})

    def test_only_the_two_requests_of_the_page_are_sent(self):
        rules = {"allowed": True, "reason": "stub"}
        with mock.patch.object(em, "robots_allowed", return_value=rules):
            self.assertIs(em.gate(em.LIST), rules)
            self.assertIs(em.gate(em.COUNT), rules)
            for url in (em.BASE + "/GetOferta_LaboralByIdPublic/x", em.LIST + "?x=1", "https://app.fedecamarahn.org/api/OfertaLaboral/GetOfertasLaboralesPublic",
                        "https://evil.example/api/OfertaLaboral/GetOfertasLaboralesPublic"):
                with self.subTest(url=url), contextlib.redirect_stderr(io.StringIO()) as err, \
                        self.assertRaises(SystemExit) as cm:
                    em.gate(url)
                self.assertEqual(cm.exception.code, em.EXIT_BROKEN)
                self.assertIn("never sent", err.getvalue())

    def test_a_refusal_by_the_rules_is_refused_before_the_shape(self):
        with mock.patch.object(em, "robots_allowed", return_value={"allowed": False, "reason": "Disallow"}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            em.gate(em.LIST)
        self.assertEqual(cm.exception.code, em.EXIT_REFUSED)


class TheRecords(unittest.TestCase):

    def test_an_open_recent_offer_leaves_with_the_kept_keys_and_no_contact(self):
        code, recs, err, asked, classe = run(2, {1: [offer(1), offer(2, vac=10)]})
        self.assertEqual((code, classe), (0, None), err)
        self.assertEqual(asked, [(em.COUNT, 0), (em.LIST, 1)])
        self.assertEqual(set(recs[0]), set(em.KEEP))
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["url"]), ("empleamas_hn:00000000-0000-4000-8000-000000000001",
                         "https://app.fedecamarahn.org/offers_public_available/00000000-0000-4000-8000-000000000001"))
        self.assertEqual((r["location"], r["posted"], r["closes"], r["age_days"], recs[1]["vacancies"]),
                         ("San Pedro Sula, Cortés", "2026-12-11", "2027-01-25", 3, 10))
        out = json.dumps(recs)
        for leaked in ("contacto@empresa.invalid", "9999-8877", "Calle Inventada"):
            self.assertNotIn(leaked, out)

    def test_a_hidden_employer_is_null_and_said(self):
        code, recs, err, *_ = run(1, {1: [offer(1, employer=em.HIDDEN)]})
        self.assertIsNone(recs[0]["employer"])
        self.assertIn("1 emitted offer(s) hide the employer", err)

    def test_old_inactive_and_closed_offers_are_counted_apart(self):
        code, recs, err, *_ = run(5, {1: [offer(1), offer(2, age=60), offer(3, age=61), offer(4, active=False),
                                          offer(5, closes="13/12/2026"), ]}, full=True)
        self.assertEqual([r["id"][-1] for r in recs], ["1", "2"])        # 60 days old is still in
        self.assertIn("older than 60 days: 1 · inactive: 1 · closed: 1", err)

    def test_an_offer_that_does_not_read_is_partial(self):
        bad = offer(2); bad["fechaFinPostulacion"] = "pronto"
        code, recs, err, *_ = run(2, {1: [offer(1), bad]})
        self.assertEqual((code, len(recs)), (em.EXIT_PARTIAL, 1))
        self.assertIn("offers that do not read: 1", err)


class TheWalk(unittest.TestCase):

    PAGES = {1: [offer(i, age=i) for i in range(1, 21)], 2: [offer(20 + i, age=50 + i) for i in range(1, 21)],
             3: [offer(40 + i, age=70 + i) for i in range(1, 21)], 4: [offer(61, age=99)]}

    def test_the_walk_stops_after_the_first_page_with_an_older_offer_and_says_so(self):
        code, recs, err, asked, classe = run(61, self.PAGES)
        self.assertEqual((code, classe), (0, None), err)
        self.assertEqual([p for _, p in asked], [0, 1, 2])
        self.assertEqual(len(recs), 20 + 10)                # page 2: ages 51 to 70
        self.assertIn("stopped after page 2", err)
        self.assertIn("pages 3–4 are not read", err)

    def test_full_reads_every_page_the_count_gives_and_sets_it_against_the_count(self):
        code, recs, err, asked, _ = run(61, self.PAGES, full=True)
        self.assertEqual([p for _, p in asked], [0, 1, 2, 3, 4])
        self.assertIn("61 offer(s) read", err)
        self.assertNotIn("against 61 stated", err)
        code, recs, err, *_ = run(70, dict(self.PAGES), full=True)          # 4 pages, 61 read, 70 stated
        self.assertIn("read 61 offers against 70 stated", err)

    def test_an_offer_met_again_on_a_later_page_is_emitted_once(self):
        code, recs, err, asked, _ = run(21, {1: [offer(1)], 2: [offer(1)]}, full=True)   # 21 stated: two pages
        self.assertEqual([p for _, p in asked], [0, 1, 2])
        self.assertEqual(len(recs), 1)

    def test_no_count_or_no_first_page_is_partial_never_an_empty_board(self):
        for count, pages in ((None, {}), ("136", {}), (3, {})):
            with self.subTest(count=count):
                code, recs, err, *_ = run(count, pages)
                self.assertEqual(code, em.EXIT_PARTIAL)
                self.assertIn("this is not an empty board", err)

    def test_a_later_page_that_does_not_read_is_named_and_partial(self):
        code, recs, err, *_ = run(25, {1: [offer(i) for i in range(1, 21)]}, full=True)
        self.assertEqual((code, len(recs)), (em.EXIT_PARTIAL, 20))
        self.assertIn("page 2: HTTP 500", err)

    def test_a_board_that_states_zero_is_kept_zero(self):
        code, recs, err, asked, _ = run(0, {})
        self.assertEqual((code, recs, [p for _, p in asked]), (0, [], [0]))

    def test_every_offer_too_old_is_kept_zero_not_a_failure(self):
        code, recs, err, *_ = run(1, {1: [offer(1, age=200)]})
        self.assertEqual((code, recs), (0, []))


if __name__ == "__main__":
    unittest.main()
