"""sineidt.py reads IDT/SINE Ceará's public list of available vacancies (#2486).

Measured LIVE 2026-12-19: `vagas.idt.org.br/api/vagas` (the call in the page's own `js/app.js`)
answered 837 rows, `total: 837`, `ultima_atualizacao: 18/12/2026`; each row also carries the
unit's staff (a person's name, a mobile, an e-mail). The fixtures are INVENTED on that shape: no
row, name or number is copied. The staff fields carry invented values so that a leak is seen.
"""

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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

STAFF_NAME = "FULANA DE TAL EXEMPLO"
STAFF_MOBILE = "85 90000-0000"
STAFF_MAIL = "vagas.exemplo@idt.example"


def row(i, occ="Promotor de vendas", pcd="inclusiva", salary="", posts=2, town="Maranguape"):
    return {"id": i, "identificacao_vagas": str(9000000 + i), "data": "17/12/2026",
            "data_disponibilidade": "18/12/2026", "ocupacao": occ, "codigo_cbo": "521115",
            "qtde_vagas": posts, "pcd": pcd, "unidade": "P.A. Exemplo", "posto_atendimento": "0000000-0",
            "municipio": town, "latitude": -3.9, "longitude": -38.7, "empresa": "EMPRESA EXEMPLO LTDA",
            "responsavel": "Consultar posto de atendimento", "responsavel_unidade": STAFF_NAME,
            "telefone": "Consultar posto de atendimento", "telefone_unidade": "(85) 3000.0000",
            "celular_responsavel": STAFF_MOBILE, "email_contato": STAFF_MAIL,
            "endereco": "Rua Exemplo, 1", "bairro": "Centro", "tipo_contratacao": "Permanente",
            "escolaridade": "Médio Completo", "experiencia": "Com Experiência", "municipio_trabalho": town,
            "origem_local_trabalho": "Posto", "salario": salary, "regional": "Grande Fortaleza",
            "observacao": "Sine Exemplo", "gestao": "IDT", "edicao_postagem": "Tarde",
            "data_consulta": "18/12/2026", "dias_ofertadas": 5}


def answer(rows, total=None, date="18/12/2026"):
    return json.dumps({"vagas": rows, "total": len(rows) if total is None else total,
                       "ultima_atualizacao": date, "edicao_postagem": "Tarde",
                       "atualizado_em": "2026-12-19T12:07:31+00:00"}, ensure_ascii=False)


class SineIdt(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2486_sineidt", os.path.join(SCRIPTS, "sineidt.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, today="2026-12-19", code=200):
        asked = []

        def get(url):
            asked.append(url)
            return code, body
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue(), [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_one_request_one_record_per_row_with_the_sites_own_link(self):
        m = self._m()
        rc, _, recs, err, asked = self._run(m, answer([row(1), row(2, occ="Vigilante", posts=3)]))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, ["https://vagas.idt.org.br/api/vagas"])
        self.assertEqual([(r["id"], r["title"], r["posts"], r["url"]) for r in recs], [
            ("1", "Promotor de vendas", 2, "https://vagas.idt.org.br/mapa.html?vaga=1"),
            ("2", "Vigilante", 3, "https://vagas.idt.org.br/mapa.html?vaga=2")])
        self.assertEqual((recs[0]["employer"], recs[0]["location"], recs[0]["posted"], recs[0]["list_date"],
                          recs[0]["open_by"]),
                         ("EMPRESA EXEMPLO LTDA", "Maranguape, CE", "2026-12-17", "2026-12-18", "listed"))
        self.assertNotIn("closes", recs[0])
        self.assertIn("2 row(s) against total 2, 5 post(s)", err)

    def test_the_staffs_name_mobile_and_email_never_leave(self):
        m = self._m()
        _, out, recs, _, _ = self._run(m, answer([row(1), row(2)]))
        for value in (STAFF_NAME, STAFF_MOBILE, STAFF_MAIL, "3000.0000", "Rua Exemplo", "-38.7"):
            self.assertNotIn(value, out)
        self.assertFalse(any(k in recs[0] for k in ("responsavel_unidade", "celular_responsavel", "email_contato",
                                                    "telefone_unidade", "endereco", "latitude")))

    def test_a_contact_inside_an_emitted_field_is_withheld_and_declared(self):
        m = self._m()
        _, out, recs, _, _ = self._run(m, answer([row(1, occ="Vendedor (85) 98888-7777 vendas@x.example")]))
        self.assertEqual(recs[0]["title"], "Vendedor [telephone withheld] [e-mail withheld]")
        self.assertEqual(recs[0].get("contacts_withheld"), True)
        self.assertNotIn("98888", out)

    def test_rows_that_miss_the_total_make_the_run_partial(self):
        m = self._m()
        rc, _, recs, err, _ = self._run(m, answer([row(1), row(2)], total=3))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 2)
        self.assertIn("2 row(s) against total 3", err)

    def test_a_duplicate_id_or_an_unreadable_row_is_partial(self):
        m = self._m()
        rc, _, recs, err, _ = self._run(m, answer([row(1), row(1)]))
        self.assertEqual((rc, len(recs)), (m.EXIT_PARTIAL, 1))
        self.assertIn("1 duplicate id(s)", err)
        rc, _, recs, err, _ = self._run(m, answer([row(1), row(2, occ="")]))
        self.assertEqual((rc, len(recs)), (m.EXIT_PARTIAL, 1))
        self.assertIn("1 unreadable", err)

    def test_a_stale_list_emits_nothing_and_is_partial(self):
        m = self._m()
        rc, _, recs, _, _ = self._run(m, answer([row(1)]), today="2026-12-25")
        self.assertEqual((rc, len(recs)), (None, 1))
        rc, _, recs, err, _ = self._run(m, answer([row(1)]), today="2026-12-26")
        self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []))
        self.assertIn("last updated 2026-12-18, 8 days before today", err)

    def test_the_pcd_status_is_said_in_words(self):
        m = self._m()
        _, _, recs, _, _ = self._run(m, answer([row(1, pcd="regular"), row(2, pcd="inclusiva"),
                                                row(3, pcd="exclusiva")]))
        self.assertEqual([r["pcd"] for r in recs], [None, "open to all, accessible to people with disabilities",
                                                    "reserved for people with disabilities"])

    def test_an_empty_salary_is_null_and_a_given_one_is_kept(self):
        m = self._m()
        _, _, recs, _, _ = self._run(m, answer([row(1), row(2, salary="R$ 1.621,00")]))
        self.assertEqual([r["salary"] for r in recs], [None, "R$ 1.621,00"])

    def test_a_changed_answer_is_a_misreading_not_an_empty_list(self):
        m = self._m()
        for body in ("<html>", json.dumps({"items": []}), json.dumps({"vagas": [], "total": 0}), answer([])):
            rc, _, recs, _, _ = self._run(m, body)
            self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []), body)
        rc, _, _, _, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_today_is_fortalezas_day(self):
        m = self._m()
        utc = datetime.timezone.utc
        self.assertEqual(m.local_today(datetime.datetime(2026, 12, 26, 2, 59, tzinfo=utc)), "2026-12-25")
        self.assertEqual(m.local_today(datetime.datetime(2026, 12, 26, 3, 0, tzinfo=utc)), "2026-12-26")


if __name__ == "__main__":
    unittest.main()
