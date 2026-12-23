"""colegios_es.py reads Colegios.es's teaching-job list against «Total de ofertas», off by default (#2178).

Shape read 2026-12-23 (Q56: «Total de ofertas: 80», «Página 1 de 4», 20 a page, `?pagina=N`; the page declares UTF-8 and
serves ten Latin-1 bytes in an inline script); cards below are INVENTED.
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


def load():
    spec = importlib.util.spec_from_file_location("_t2178_co", os.path.join(SCRIPTS, "colegios_es.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(slug, title="Se necesita profesor/a de matemáticas", day="23/12/2026", place="Madrid / Comunidad de Madrid",
         badge="Oferta abierta", origin="Colegios.es", terms="Jornada completa<br>No se requiere experiencia<br>"):
    head = (f'<h3 style="x"> <a href="https://colegios.es/empleoprofesores/{slug}/" rel="noopener">{title}</a></h3> '
            f'{day} - Provincia: {place}<br>')
    cats = ('<div class="categorias-listado" style="x"><a href="https://colegios.es/empleoprofesores/secundaria/" style="y">'
            'Secundaria</a>, <a href="https://colegios.es/empleoprofesores/matematicas/" style="y">Matemáticas</a></div><br> ')
    b = f'<span style="background-color:#57FF6A;">{badge}</span><br>' if badge else ""
    o = f'<div class="atribucion"><em>Origen de los datos: {origin}</em></div>' if origin else ""
    return f'<li class="link-item"><div class="post-data"><article class="oferta-item">{head}{cats}{b}{o}{terms}</article></div></li>'


def page(n_page, *cards_, total=80, of=4, end=False):
    nxt = "" if end else f'<a href="{M.page_url(n_page + 1)}">{n_page + 1}</a>'
    return 200, (f'<div class="rss-filter-plugin"><ul><p>Total de ofertas: {total}</p><p class="pagina-actual">P&aacute;gina '
                 f'{n_page} de {of}</p>{"".join(cards_)}</ul>{nxt}</div>')


def run(pages, max_pages=10, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


P1, P2, P3 = M.page_url(1), M.page_url(2), M.page_url(3)


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.fetch(P1)
        self.assertEqual((e.exception.code, sent), (7, []))

    def test_the_warning_says_legal_action(self):
        self.assertIn("acciones legales", M._refusal.quoted(M.REFUSED))


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        self.assertEqual((P1, P2, P3), ("https://colegios.es/empleoprofesores/", "https://colegios.es/empleoprofesores/?pagina=2",
                                        "https://colegios.es/empleoprofesores/?pagina=3"))
        for good in (P1, P2, M.page_url(4)):
            self.assertTrue(M.is_list(good), good)
        for bad in (P1 + "?pagina=1", P1 + "?pagina=0", P1 + "?pagina=2&provincia=madrid", P1 + "secundaria/",
                    P1 + "empleo-docentes/", P1 + "directorio-docentes/", P1 + "legal/", "https://colegios.es/empleoprofesores",
                    "http://colegios.es/empleoprofesores/", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch(P1 + "empleo-docentes/")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P2)
            self.assertEqual(e.exception.code, code)

    def test_the_count_the_pages_the_arrow_and_the_day(self):
        _, b = page(2, card("a-1"), total=80, of=4)
        self.assertEqual((M.stated(b), M.pages_named(b), M.has_next(b, 2), M.has_next(b, 3)), (80, (2, 4), True, False))
        self.assertEqual((M.stated("<p>80 ofertas</p>"), M.pages_named("")), (None, None))
        self.assertEqual([M.day_of(s) for s in ("23/12/2026", "31/02/2026", "2026-12-23", "")],
                         ["2026-12-23", None, None, None])

    def test_a_utf8_page_with_a_few_latin1_bytes_keeps_its_accents(self):
        """The live page declares UTF-8 and carries ten Latin-1 bytes in an inline script; a whole-page cp1252 reading turns
        every accented title into mojibake."""
        _, b = page(1, card("a-1", title="Profesor/a de tecnología y matemáticas"), end=True)
        raw = ('<meta charset="UTF-8"><script>// cajet\u00edn</script>').encode("utf-8").replace(b"\xc3\xad", b"\xed") \
            + b.encode("utf-8")

        class R:
            headers = {}

            def getcode(self):
                return 200

            def read(self):
                return raw

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "s"}), \
                mock.patch.object(M._PACE, "wait", return_value=None), \
                mock.patch.object(M._gated, "urlopen", return_value=R()), contextlib.redirect_stderr(io.StringIO()):
            code, body = M.fetch(P1)
        (_, r, _), = M.cards(body)
        self.assertEqual((code, r["title"], r["categories"]), (200, "Profesor/a de tecnología y matemáticas",
                                                               ["Secundaria", "Matemáticas"]))


class Cards(unittest.TestCase):

    def test_the_record(self):
        (_, r, why), = M.cards(page(1, card("se-necesita-profesor-23122026"))[1])
        self.assertIsNone(why)
        self.assertEqual(r, {"source": "colegios-es", "ledger_id": "colegios-es:se-necesita-profesor-23122026",
                             "id": "se-necesita-profesor-23122026",
                             "url": "https://colegios.es/empleoprofesores/se-necesita-profesor-23122026/",
                             "title": "Se necesita profesor/a de matemáticas", "employer": None, "posted": "2026-12-23",
                             "place": "Madrid / Comunidad de Madrid", "province": "Madrid", "region": "Comunidad de Madrid",
                             "categories": ["Secundaria", "Matemáticas"],
                             "terms": ["Jornada completa", "No se requiere experiencia"], "country": "ES"})

    def test_a_closed_notice_and_one_from_elsewhere_are_kept_out(self):
        got = M.cards(page(1, card("c-1", badge="Oferta cerrada"), card("c-2", badge=None),
                           card("e-1", origin="Educaweb"), card("e-2", origin=None))[1])
        self.assertEqual([(i, r, w) for i, r, w in got], [("c-1", None, "closed: Oferta cerrada"), ("c-2", None, "closed: no badge"),
                                                         ("e-1", None, "elsewhere: Educaweb"), ("e-2", None, "elsewhere: no origin")])


class List(unittest.TestCase):

    def test_the_last_page_the_list_names(self):
        code, rows, err, asked = run({P1: page(1, card("a-1"), card("b-2", badge="Oferta cerrada"), total=3, of=2),
                                      P2: page(2, card("c-3"), card("d-4", origin="Educaweb"), total=3, of=2)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["a-1", "c-3"], [P1, P2]), err)
        self.assertIn("2 open offer(s) read on 2 page(s) against 3 stated; counted apart and not emitted: 1 closed, "
                      "1 elsewhere; stopped at the last page the list names (2)", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(rows[0][k], k)

    def test_the_end_of_the_pager_and_nothing_new(self):
        code, rows, err, asked = run({P1: page(1, card("a-1"), of=9), P2: page(2, card("b-2"), of=9, end=True)})
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the end of the pager", err)
        code, rows, err, asked = run({P1: page(1, card("a-1"), of=9), P2: page(2, card("a-1"), of=9)})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at a page with no card not already read", err)

    def test_the_page_bound_stops(self):
        code, rows, err, asked = run({P1: page(1, card("a-1"), of=9), P2: page(2, card("b-2"), of=9)}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card("z-9", title=" "), card("z-9", day="pronto"), card("z-9", day="31/02/2026"), card("z-9", place=" "),
                    '<article class="oferta-item"><h3>sin enlace</h3></article>'):
            code, rows, err, _ = run({P1: page(1, card("a-1"), bad, of=1)})
            self.assertEqual((code, len(rows)), (6, 1), bad[:240])
            self.assertIn("1 card(s) did not read", err)
            self.assertNotIn("counted apart", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"), ((200, "<html>Just a moment</html>"), "no card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(1, card("a-1"), card("b-2"), of=1)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
