"""qsamruk.py reads QSamruk.kz's server-rendered list against the root's «Вакансий N» (#2792).

Measured LIVE 2026-12-23: the root states «Вакансий 762»; `/vacancy?page=N` renders 20 cards
`<div data-key="<id>"><a href="/vacancy/<id>" class="vacancy-item">`. Cards below are INVENTED in that shape.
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
    spec = importlib.util.spec_from_file_location("_t2792_qsamruk", os.path.join(SCRIPTS, "qsamruk.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


Q = load()


def root(n="762"):
    return 200, (f'<div class="stat">Соискателей <b>374 981</b></div><!-- x --> '
                 f'<div class="stat">Вакансий <b>{n}</b></div> <div>Компаний и филиалов <b>454</b></div>')


def card(ident, title=None, org="ТОО «Пример»", kinds=("Полная занятость", "г.Астана"), day="23.12.2026",
         salary="Зарплата не указана"):
    title = f"Должность {ident}" if title is None else title
    spans = "".join(f'<i> |</i> <span class="type-work">{k}</span>\n' for k in kinds)
    return (f'<div data-key="{ident}"><a href="/vacancy/{ident}" target="_blank" class="vacancy-item" data-pjax="0">\n'
            f'<div class="desc"><div class="image"></div><div>\n<div class="title">{title}</div>\n'
            f'<span class="org">{org}\n{spans}</span>\n'
            f'<div class="date">\n {day} <i> | </i> <span class="type-work"><i class="far fa-eye"></i>&nbsp;70</span>\n</div>\n'
            f'</div></div>\n<div class="salary">\n {salary} </div>\n</a>\n</div>\n')


def page(*cards):
    return 200, "<html><body>" + "".join(cards) + '<ul class="pagination"></ul></body></html>'


def run(pages, top=None, max_pages=60, limit=None):
    answers = {Q.ROOT: top or root()}
    for i, p in enumerate(pages, 1):
        answers[Q.page_url(i)] = p
    asked = []

    def get(url):
        asked.append(url)
        return answers.get(url, page())
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            Q.cmd_list(argparse.Namespace(pages=max_pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


class Stated(unittest.TestCase):

    def test_the_roots_count(self):
        self.assertEqual(Q.stated(root()[1]), 762)
        self.assertEqual(Q.stated(root("1 234")[1]), 1234)
        self.assertEqual(Q.stated(root("1\u00a0234")[1]), 1234)
        self.assertIsNone(Q.stated("<b>Соискателей 374 981</b>"))


class List(unittest.TestCase):

    def test_the_walk_ends_on_a_page_that_brings_nothing_new_and_is_held_against_the_root(self):
        code, rows, err, asked = run([page(card(1), card(2)), page(card(3)), page(card(3))], top=root("3"))
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["1", "2", "3"]), err)
        self.assertEqual(asked, [Q.ROOT, Q.page_url(1), Q.page_url(2), Q.page_url(3)])
        self.assertIn("3 vacancy(ies) read on 3 page(s); the root states 3", err)

    def test_more_than_stated_is_said_and_is_not_a_failure(self):
        code, rows, err, _ = run([page(card(1), card(2))], top=root("1"))
        self.assertEqual((code, len(rows)), (0, 2))
        self.assertIn("the root states 1", err)

    def test_fewer_than_stated_is_partial(self):
        code, rows, err, _ = run([page(card(1))], top=root("5"))
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("4 fewer than the root states", err)

    def test_the_pages_bound_is_said_and_not_a_failure(self):
        code, rows, err, asked = run([page(card(1)), page(card(2)), page(card(3))], top=root("9"), max_pages=2)
        self.assertEqual((code, len(rows), len(asked)), (0, 2, 3))
        self.assertIn("stopped at the --pages bound (2)", err)

    def test_the_record(self):
        _, rows, _, _ = run([page(card(110040, title=" Приемосдатчик  груза ", org="НОД-9 &laquo;Шымкент&raquo;",
                                       kinds=("Полная занятость", "Туркестанская область"), day="22.12.2026",
                                       salary="226 466 - 236 355"))], top=root("1"))
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["employment"], r["place"], r["posted"],
                          r["salary"], r["country"]),
                         ("qsamruk:110040", "https://qsamruk.kz/vacancy/110040", "Приемосдатчик груза", "НОД-9 «Шымкент»",
                          "Полная занятость", "Туркестанская область", "2026-12-22", "226 466 - 236 355", "KZ"))
        self.assertNotIn("70", json.dumps({k: v for k, v in r.items() if k not in ("id", "ledger_id", "url")}))
        for k in Q.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_no_salary_and_a_missing_place(self):
        _, rows, _, _ = run([page(card(1, kinds=("Полная занятость",)))], top=root("1"))
        self.assertEqual((rows[0]["salary"], rows[0]["employment"], rows[0]["place"]), (None, "Полная занятость", None))
        _, rows, _, _ = run([page(card(1, kinds=()))], top=root("1"))
        self.assertEqual((rows[0]["employment"], rows[0]["place"]), (None, None))

    def test_a_card_without_a_title_is_partial(self):
        code, rows, err, _ = run([page(card(1), card(2, title=""))], top=root("1"))
        self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]))
        self.assertIn("1 card(s) did not read", err)

    def test_a_card_whose_link_is_not_its_key_is_not_read(self):
        bad = card(5).replace('href="/vacancy/5"', 'href="/vacancy/6"')
        code, rows, err, _ = run([page(card(1), bad)], top=root("1"))
        self.assertEqual([r["id"] for r in rows], ["1"])

    def test_a_changed_root_or_page_is_broken(self):
        code, rows, err, asked = run([], top=(200, "<html>no count</html>"))
        self.assertEqual((code, asked), (2, [Q.ROOT]))
        self.assertIn("no «Вакансий N»", err)
        code, _, err, _ = run([], top=(503, ""))
        self.assertEqual(code, 2)
        self.assertIn("HTTP 503", err)
        code, _, err, _ = run([(500, "")])
        self.assertEqual(code, 2)
        self.assertIn("HTTP 500", err)
        code, _, err, _ = run([page()])
        self.assertEqual(code, 2)
        self.assertIn("no vacancy card while the root states 762", err)

    def test_an_empty_platform_is_a_zero(self):
        code, rows, err, _ = run([page()], top=root("0"))
        self.assertEqual((code, rows), (0, []))

    def test_limit(self):
        code, rows, err, _ = run([page(card(1), card(2))], top=root("2"), limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


class OffByDefault(unittest.TestCase):

    def test_no_request_leaves_unless_the_user_has_written_the_line(self):
        sent = []
        with mock.patch.object(Q._refusal, "answer", return_value=(False, "qsamruk: off")), \
                mock.patch.object(Q._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                Q.fetch(Q.ROOT)
        self.assertEqual((e.exception.code, sent), (Q.EXIT_REFUSED, []))
        self.assertIn("qsamruk: off", err.getvalue())

    def test_the_declaration_quotes_the_clause(self):
        self.assertEqual((Q.REFUSED["board"], Q.REFUSED["host"], Q.REFUSED["clause"]), ("qsamruk", Q.HOST, "§ 5.3.1"))
        self.assertIn("автоматические устройства", Q.REFUSED["says"])


if __name__ == "__main__":
    unittest.main()
