"""`gazette_cv.py` (#2707): invented result pages in the Boletim Oficial's form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
DAY = dt.date(2026, 12, 22)
B = "https://boe.incv.cv"
FORM = (f"{B}/Bulletins?Query=&Series=&BOType=&Number=&Supplement=&Entity=&Part=9&IdxType=45&Year=&StartDate="
        "&EndDate=&Highlight=false")


URGENT = FORM.replace("IdxType=45", "IdxType=38")
NONE = "Filtrar resultados <div>\n        Não existem <b>Boletins Oficiais</b> que correspondam aos critérios de pesquisa.\n</div>"


def pager(n, t=45):
    return f"{B}/Bulletins?part=9&idxType={t}&highlight=False&page={n}&rows=15"


def load():
    spec = importlib.util.spec_from_file_location("_t_gazette_cv", os.path.join(SCRIPTS, "gazette_cv.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: DAY
    return mod


def row(i, date="15-12-2026", summary="Torna público que se encontra aberto o concurso externo para um Técnico.",
        title="Anúncio de Concurso n.º 01/INV/2026"):
    return (f'<div class="card mb-2">\n <div class="card-body">\n <div class="row">\n <div class="col-sm-12 col-compact-1">'
            f'\n <a href="/Bulletins/View?id={i}">\n {title}\n - Boletim Oficial n.&#xBA; 9, II S&#xE9;rie de {date} </a>'
            '\n </div>\n <div class="col-sm-12 fw-light small col-compact-1">\n MINISTÉRIO INVENTADO &gt; Direção Geral\n'
            f' </div>\n\n <div class="col-sm-12 col-compact-1">\n <p class="ql-align-justify">{summary}</p>\n </div>\n\n'
            ' </div>\n\n </div>\n </div>\n')


def page(rows, stated, pages=(), t=45):
    nav = "".join(f'<a class="page-link" href="/Bulletins?part=9&amp;idxType={t}&amp;highlight=False&amp;page={n}'
                  f'&amp;rows=15">{n}</a>' for n in pages)
    return f"&nbsp; Filtrar resultados <form></form>{nav}<div> {stated} resultados </div>" + "".join(rows)


class ARun(unittest.TestCase):
    def run_list(self, pages):
        pages = {URGENT: (200, NONE), **pages}
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                code = e.code
        return [json.loads(l)["id"] for l in out.getvalue().splitlines()], err.getvalue(), code, asked

    def test_the_form_first_then_its_pager_to_the_stated_count(self):
        p1 = page([row(1), row(2, date="01-06-2026")], 4, pages=(2,))
        p2 = page([row(2), row(3, summary="abertura de concurso comum interno de acesso"), row(4)], 4, pages=(1, 2))
        ids, err, code, asked = self.run_list({FORM: (200, p1), pager(2): (200, p2)})
        self.assertEqual((code, asked, ids), (0, [FORM, pager(2), URGENT], ["1", "2", "3", "4"]), err)
        self.assertIn("Anúncio de Concurso: «4 resultados» stated; 4 distinct acts over 2 page(s), 1 published more "
                      "than 60 days ago (likely closed), 1 internal (serving staff only), 0 row(s) that do not read", err)
        self.assertIn("Anúncio de concurso urgente: «0 resultados» stated; 0 distinct acts over 1 page(s)", err)
        self.assertIn("4 emitted over 2 act types", err)

    def test_the_urgent_type_is_its_own_request_its_own_count_and_marked(self):
        m = load()
        out = io.StringIO()
        pages = {FORM: (200, page([row(1)], 1)), URGENT: (200, page([row(5), row(6)], 2, pages=(2,), t=38)),
                 pager(2, 38): (200, page([row(7)], 2, t=38))}
        m.request = lambda url: pages.get(url, (404, ""))
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            m.main(["list"])
        recs = [json.loads(l) for l in out.getvalue().splitlines()]
        self.assertEqual([(r["id"], r["urgent"]) for r in recs], [("1", False), ("5", True), ("6", True), ("7", True)])
        self.assertEqual(e.exception.code, 6)    # 3 urgent read against 2 stated
        self.assertIn("Anúncio de concurso urgente: read 3 against 2 stated", err.getvalue())

    def test_the_record(self):
        r = load().record(row(7))
        self.assertEqual(r, {"source": "gazette-cv", "country": "CV", "ledger_id": "gazette-cv:7", "id": "7",
                             "url": f"{B}/Bulletins/View?id=7", "title": "Anúncio de Concurso n.º 01/INV/2026",
                             "bulletin": "Boletim Oficial n.º 9, II Série", "posted": "2026-12-15",
                             "entity": "MINISTÉRIO INVENTADO > Direção Geral",
                             "summary": "Torna público que se encontra aberto o concurso externo para um Técnico.",
                             "internal": False, "urgent": False})
        self.assertIsNone(load().record(row(8).replace(" de 15-12-2026", "")))

    def test_short_of_the_count_a_failed_page_or_no_row_is_partial(self):
        ids, err, code, _ = self.run_list({FORM: (200, page([row(1)], 2))})
        self.assertEqual((ids, code), (["1"], 6))
        self.assertIn("read 1 against 2 stated", err)
        self.assertEqual(self.run_list({FORM: (200, page([row(1)], 1, pages=(2,)))})[2], 6)
        ids, err, code, _ = self.run_list({FORM: (200, "Filtrar resultados <p>nada</p>")})   # no «Não existem»
        self.assertEqual((ids, code), ([], 6))
        self.assertIn("INDETERMINATE, not a zero", err)


class TheRequest(unittest.TestCase):
    def test_only_the_form_s_own_address_and_its_pager_are_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in (FORM.replace("IdxType=45", "IdxType=44"), URGENT.replace("Part=9", "Part="), FORM.replace("Query=", "Query=x"), f"{B}/Bulletins",
                    pager(1), pager(0), pager(2).replace("rows=15", "rows=500"), pager(2).replace("part=9", "part=1"),
                    pager(2) + "&x=1", pager(2).replace("https://", "http://"), f"{B}/Bulletins/View?id=1",
                    "https://www.boe.incv.cv/Bulletins?part=9&idxType=45&highlight=False&page=2&rows=15"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
