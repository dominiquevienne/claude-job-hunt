"""empleonuevo.py reads the newest vacancies EmpleoNuevo's list page renders (#2924).

Measured 2026-12-26 on ONE page: `window.__NUXT__=(function(a,b,…){return {…}}(null,0,false,…))`
with `searchPublications.publications` (20, `skipAmount: 20`), each linked as
`/empleo/<state>/<city>/<slug>/<publication_id>`, a heading «<b>2275</b> empleos disponibles»,
and a `hide_vacancies_from_bots` flag on every publication. The fixtures are INVENTED on that
shape: no title, company, place or id is copied from the page.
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

LIST = "https://m.empleonuevo.com/empleos"


def pid(n):
    return f"{n:08x}-0000-4000-8000-000000000000"


def pub(n, title='"Analista de ejemplo"', city="d", company="j", bots="b", confidential="b", contract="g",
        date='"2026-12-20 10:00:00"'):
    return (f'{{publication_id:"{pid(n)}",publication_date:{date},city_publication:d,city_job:{city},'
            f'state_job:e,hide_vacancies_from_bots:{bots},vacancy:{{id:"v{n}",title:{title},'
            f'is_confidential:{confidential},contract:{contract},working_day:f,work_shift:h,'
            f'requirements:"\\u003Cp\\u003EEnvía tu CV a rh@example.org\\u003C\\u002Fp\\u003E",'
            f'description:"x"}},company:{{company_id:i,fiscal_name:{company},logo:k}},aspirant_data:c}}')


def page(pubs, total=99, link=None, args=None):
    names = "a,b,c,d,e,f,g,h,i,j,k"
    vals = args or 'null,0,false,"Ciudad Ejemplo","Estado Ejemplo","tiempoCompleto","permanente","diurno",7,' \
                   '"Empresa Ejemplo S.A.","logo.png"'
    linked = link if link is not None else [p for p in range(1, 100)]
    anchors = "".join(f'<a href="/empleo/estado/ciudad/vacante/{pid(n)}">x</a>' for n in linked)
    state = (f'window.__NUXT__=(function({names}){{return {{layout:"public",data:[{{h1Content:'
             f'"\\u003Cb\\u003E{total}\\u003C\\u002Fb\\u003E empleos disponibles"}}],state:{{auth:{{user:a}},'
             f'searchPublications:{{skipAmount:20,publications:[{",".join(pubs)}],other:[]}}}}}}}}({vals}));')
    return f"<html><body>{anchors}<script>{state}</script><script src=\"/_nuxt/x.js\"></script></body></html>"


class EmpleoNuevo(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2924_empleonuevo", os.path.join(SCRIPTS, "empleonuevo.py"))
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

    def test_publications_resolve_their_arguments(self):
        m = self._m()
        rc, recs, err = self._run(m, page([pub(1), pub(2, title='"Chofer"', company='"Otra Empresa"',
                                                       contract='"temporal"')], total=2275))
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["title"], r["employer"], r["location"], r["contract"], r["posted"])
                          for r in recs], [
            (f"empleonuevo:{pid(1)}", "Analista de ejemplo", "Empresa Ejemplo S.A.", "Ciudad Ejemplo, Estado Ejemplo",
             "permanente", "2026-12-20"),
            (f"empleonuevo:{pid(2)}", "Chofer", "Otra Empresa", "Ciudad Ejemplo, Estado Ejemplo", "temporal",
             "2026-12-20")])
        self.assertEqual(recs[0]["url"], f"https://m.empleonuevo.com/empleo/estado/ciudad/vacante/{pid(1)}")
        self.assertIn("against 2275 stated", err)
        self.assertIn("declared sample", err)

    def test_a_publication_flagged_for_bots_is_never_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([pub(1, bots="1"), pub(2, bots="true"), pub(3)]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], [pid(3)])
        self.assertIn("2 flagged `hide_vacancies_from_bots`", err)

    def test_a_confidential_vacancy_names_no_employer(self):
        m = self._m()
        _, recs, _ = self._run(m, page([pub(1, confidential="1")]))
        self.assertIsNone(recs[0]["employer"])
        self.assertFalse(recs[0]["employer_named"])

    def test_the_requirements_and_their_e_mail_are_never_carried(self):
        m = self._m()
        _, recs, _ = self._run(m, page([pub(1)]))
        self.assertNotIn("rh@example.org", json.dumps(recs))

    def test_a_publication_not_linked_on_the_page_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([pub(1), pub(2)], link=[2]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], [pid(2)])
        self.assertIn("1 publication(s)", err)

    def test_a_value_that_names_no_argument_is_partial(self):
        m = self._m()
        rc, recs, _ = self._run(m, page([pub(1, title="zz")]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])

    def test_a_place_that_names_no_argument_is_partial_not_emitted_without_it(self):
        m = self._m()
        rc, recs, _ = self._run(m, page([pub(1, city="zz")]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])

    def test_a_bots_flag_that_names_no_argument_is_partial_not_emitted(self):
        m = self._m()
        rc, recs, _ = self._run(m, page([pub(1, bots="zz")]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])

    def test_an_argument_list_that_does_not_match_the_names_is_a_misreading(self):
        m = self._m()
        rc, recs, err = self._run(m, page([pub(1)], args='null,0,false'))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_page_with_no_state_is_a_misreading(self):
        m = self._m()
        rc, recs, err = self._run(m, "<html><body>Nada</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_bracket_inside_a_string_does_not_end_the_list(self):
        m = self._m()
        rc, recs, err = self._run(m, page([pub(1, title='"Ayudante ]} general"'), pub(2)]))
        self.assertIsNone(rc, err)
        self.assertEqual(len(recs), 2)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err = self._run(m, page([pub(1, title='"Chofer, llamar 664 123 4567"')]))
        self.assertIsNone(rc, err)
        self.assertNotIn("4567", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([pub(1), pub(2)]), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
