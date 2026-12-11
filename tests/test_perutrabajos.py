"""PerúTrabajos (`perutrabajos.py`, #2022): its guard, in its own file (#2096)."""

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


def setUpModule():
    """#2273: an adapter whose publisher refuses in words stops before its guard. These tests are about what is
    behind that stop, so it is lifted for this file; `test_written_refusal.py` tests the stop itself."""
    import _refusal
    unittest.addModuleCleanup(setattr, _refusal, "stop", _refusal.stop)
    _refusal.stop = lambda *a, **k: None


class PeruTrabajosEmitsOneRowPerOpenPostOfTheCallsItsHomePageLists(unittest.TestCase):
    """#2022. Specimens LIVE 2026-12-10 04:00–04:16Z, VERBATIM: a home card (call 79819) and one post block of
    each template — «Plazas disponibles … finaliza el» (384458) and «Vacantes … Plazo para postular» (380853,
    cut before «¿Cómo postular?», whose text can hold an address)."""

    TODAY = datetime.date(2026, 12, 10)
    CARD = '<article class="post">\n                    <div class="post__content">\n                        <section class="post__header">\n                            <figure class="imagen">\n                                <a href="https://www.perutrabajos.com/convocatoria-empleos-minsa-movil-5-puestos-de-trabajo-diciembre-2026-79819.html" title=" Empleos MINSA MÓVIL" target="_blank"><img src=" organizaciones/trabajos-UNIDAD-EJECUTORA-151-MINSA-MOVIL.png" alt=" Empleos MINSA MÓVIL" /></a>\n                            </figure>\n                            <p>MINSA MÓVIL</p>\n                        </section>\n                        <section class="post__detalle">\n                            <ul>\n                                <li>\n                                    <i class="icon-calendario"></i> <strong>Finaliza el 23/12/2026</strong>\n                                </li>\n                                <li>\n                                    <i class="icon-location"></i> <strong>Lima</strong>\n                                </li>\n                                <li>\n                                    <i class="icon-school"></i> <strong>Administración, Contabilidad, Economía, Enfermería, Ingeniería económica, Ingeniería industrial, Medicina humana, Químico farmacéutico</strong>\n                                </li>\n                            </ul>\n                            <a href="https://www.perutrabajos.com/convocatoria-empleos-minsa-movil-5-puestos-de-trabajo-diciembre-2026-79819.html" target="_blank">Ver convocatoria</a>\n                        </section>\n                    </div>\n                </article>'
    POST_A = '<article class="info-conv">\n    <h4><a href="empleos-para-administracion-contabilidad-economia-ingenieria-industrial-minsa-movil-diciembre-2026-384458.html" target="_blank"> COORDINADOR DE LA OFICINA DE ADMINISTRACIÓN </a></h4>\n    <p><strong>Plazas disponibles:</strong> 1 </p>\n    <p><strong>Nivel Académico:</strong> Título Profesional de Administración o Contabilidad o Economía o Ingeniería Industrial. </p>\n    <p><strong>Departamento:</strong> Lima </p>\n    <p><strong>Salario:</strong> S/. 14000 Soles </p>\n    <p><strong>Esta oferta finaliza el:</strong> 23 de diciembre del 2026 </p>\n    <p class="btn"> <a href="empleos-para-administracion-contabilidad-economia-ingenieria-industrial-minsa-movil-diciembre-2026-384458.html" class="as__btn--theme" target="_blank">Más información</a> </p>\n</article>'
    POST_B = '<article class="info-conv"><h4><a href="empleos-para-trabajador-servicio-ugel-anta-diciembre-2026-380853.html" target="_blank">TRABAJADOR DE SERVICIO I</a></h4><div class="requisitos">  \n<p><span>Vacantes:</span> 9 </p>\n<p><span>Nivel de Estudios:</span> Educación secundaria completa.  </p>\n<p> <span>Experiencia:</span> No Aplica. </p>\n</div>\n<br>        <br>\n<div class="condiciones-contrato"> \n<p><span>Lugar de trabajo:</span> INSTITUCIÓN EDUCATIVA: <br>\n50115 DAVID SAMANEZ OCAMPO <br>\n50109 DE HUAYLLACCOCHA <br>\n50111 DE LIMATAMBO <br>\n50099 SAGRADO CORAZON DE JESUS <br>\n50140 DE PARCOTICCA <br>\n50124 JOAQUIN MESEGUER <br>\nJOSE CARLOS MARIATEGUI <br>\n50115 DAVID SAMANEZ OCAMPO <br>\n678 JOSE ANTONIO SILVA ANAMARIA  </p>\n</div>\n<div class="como-postular"> \n<p><span>Plazo para postular:</span> El 07, 10 y 11 de diciembre de 2026</p>\n</div></article>'

    def _mod(self):
        spec = importlib.util.spec_from_file_location("_t2022_pt", os.path.join(SCRIPTS, "perutrabajos.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.gate = lambda url: None
        return mod

    def _run(self, mod, pages, max_calls=None, limit=None):
        sent = []
        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                mod.cmd_list(argparse.Namespace(max_calls=max_calls, limit=limit), get=get, today=self.TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), sent

    def _card(self, i, ends="23/12/2026"):
        c = self.CARD.replace("79819", i).replace("23/12/2026", ends)
        self.assertIn(ends, c)
        return c

    def _url(self, i):
        return f"https://www.perutrabajos.com/convocatoria-empleos-minsa-movil-5-puestos-de-trabajo-diciembre-2026-{i}.html"

    def _a(self, i, ends="23 de diciembre del 2026"):
        return self.POST_A.replace("384458", i).replace("23 de diciembre del 2026", ends)

    def test_each_post_is_a_row_closed_by_its_own_date_and_positions_never_multiply(self):
        mod = self._mod()
        pages = {mod.HOME: self._card("79819") + "<!-- " + self._card("36704") + " -->" + self._card("79001", "09/12/2026"),
                 self._url("79819"): self._a("1") + self._a("2", "10 de diciembre del 2026") + self._a("3", "9 de diciembre del 2026")
                 + self._a("4", "por confirmar") + self.POST_B + self._a("5")}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual(sent, [mod.HOME, self._url("79819")])     # the commented-out call and the closed one are never opened
        self.assertEqual([r["id"] for r in recs], ["1", "2", "4", "380853"])      # 2 closes today; 3 closed yesterday; 5 is 1 again
        one, _, four, b = recs
        self.assertEqual((one["title"], one["employer"], one["place"], one["positions"], one["salary_as_shown"], one["closes"], one["closes_from"]),
                         ("COORDINADOR DE LA OFICINA DE ADMINISTRACIÓN", "MINSA MÓVIL", "Lima", 2, "S/. 14000 Soles", "2026-12-23", "post"))
        self.assertEqual((one["identical_posts"], b["identical_posts"], one["academic_profile"]),
                         (2, 1, "Título Profesional de Administración o Contabilidad o Economía o Ingeniería Industrial."))
        self.assertEqual((four["closes"], four["closes_from"], four["closes_as_written"]), ("2026-12-23", "call", "23/12/2026"))
        self.assertEqual((b["title"], b["positions"], b["closes"], b["closes_as_written"]),
                         ("TRABAJADOR DE SERVICIO I", 9, "2026-12-11", "El 07, 10 y 11 de diciembre de 2026"))
        self.assertEqual(b["url"], "https://www.perutrabajos.com/empleos-para-trabajador-servicio-ugel-anta-diciembre-2026-380853.html")
        self.assertEqual(set(one), set(mod.KEEP))
        self.assertIn("the home page lists 2 call(s), the only list the site writes: 1 opened, 1 already closed and not opened", err)
        self.assertIn("**4 profile(s) emitted from 1 call(s)** (5 block(s), 1 identical to another and folded) · 1 block(s) closed, set aside · "
                      "13 position(s) declared; 1 take the call's date", err)
        self.assertEqual(code, 0)

    def test_two_academic_profiles_are_two_rows(self):
        mod = self._mod()
        other = self._a("2").replace("Título Profesional de Administración o Contabilidad o Economía o Ingeniería Industrial.", "Título de Turismo.")
        code, recs, err, sent = self._run(mod, {mod.HOME: self._card("1"), self._url("1"): self._a("1") + other})
        self.assertEqual([(r["id"], r["academic_profile"], r["positions"]) for r in recs],
                         [("1", "Título Profesional de Administración o Contabilidad o Economía o Ingeniería Industrial.", 1), ("2", "Título de Turismo.", 1)])

    def test_an_unread_call_is_named_and_a_bound_is_counted(self):
        mod = self._mod()
        pages = {mod.HOME: self._card("1") + self._card("2") + self._card("3"), self._url("2"): self._a("20"), self._url("3"): self._a("30")}
        code, recs, err, sent = self._run(mod, pages)
        self.assertEqual(([r["id"] for r in recs], code), (["20", "30"], mod.EXIT_PARTIAL))
        self.assertIn(f"{self._url('1')}: HTTP 404, no post", err)
        code, recs, err, sent = self._run(mod, pages, max_calls=2)
        self.assertEqual(([r["id"] for r in recs], len(sent)), (["20"], 3))
        self.assertIn("1 not opened (--max-calls/--limit)", err)
        self.assertEqual(self._run(mod, {mod.HOME: "<p>x</p>"})[0], mod.EXIT_PARTIAL)

    def test_the_last_day_written_is_the_closing_date(self):
        d = self._mod().a_date
        self.assertEqual(d("Del 30 de noviembre de 2026 al 4 de setiembre del 2027"), datetime.date(2027, 9, 4))
        self.assertEqual(d("23/12/2026"), datetime.date(2026, 12, 23))
        self.assertIsNone(d("31 de febrero del 2026"))
        self.assertIsNone(d("por confirmar"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
