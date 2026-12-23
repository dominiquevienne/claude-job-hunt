"""careerist.py reads Карьерист.ру's GET search for a text, against the count its heading states (#2794).

Measured 2026-12-23 with `bin/fetch-body.py`: `/search/?category=vacancy&text=python` → «297 вакансий: Python в Москве»,
30 cards `<div class="list  send-res-from-catalog-container " id="…">`, the pager linking `/jobs-python/?page=2`.
Cards below are INVENTED in that shape.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime as dt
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
    spec = importlib.util.spec_from_file_location("_t2794_careerist", os.path.join(SCRIPTS, "careerist.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = load()
TODAY = dt.date(2026, 12, 23)
FIRST = C.search_url("python")


def card(ident, title=None, company="ООО Пример", place="Москва", when="23 Декабря", pay="от <strong>65 000</strong>&nbsp; руб."):
    title = f"Должность {ident}" if title is None else title
    pay_p = f'<p class="card-text"> {pay} </p>' if pay else ""
    return (f'<div class="list  send-res-from-catalog-container " id="{ident}"> <div class="list-header"> '
            f'<p class="line-36 card-text text-small ">{when}</p> </div> <div class="list-block"> <p class="h5 card-text"> '
            f'<a class="vak_hl_ vacancyLink" href="https://careerist.ru/vakansii/dolzhnost-{ident}.html" target="_blank">{title}</a> </p> '
            f'<p class="card-text"><span class="text-muted room text-small">{place}</span></p> '
            f'<span class="card-text text-small hidden-md-up">{company}</span> {pay_p} '
            f'<p class="card-text"> Вакансия компании: excerpt that is never kept, руб. руб. руб. руб. руб. руб. руб. руб. руб. </p> </div> '
            f'<div class="list-footer"></div> </div>')


def page(n_stated, *cards, nxt=None):
    link = f'<a href="https://careerist.ru/jobs-python/?page={nxt}">{nxt}</a>' if nxt else ""
    return 200, f'<h1 class="b-b-1 h6"> {n_stated} вакансий: Python в Москве </h1><div class="vacSearchList">{"".join(cards)}</div>{link}'


def run(answers, text="python", pages=15, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return answers[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            C.cmd_list(argparse.Namespace(text=text, pages=pages, limit=limit), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


P2 = "https://careerist.ru/jobs-python/?page=2"
P3 = "https://careerist.ru/jobs-python/?page=3"


class Parts(unittest.TestCase):

    def test_the_heading(self):
        self.assertEqual(C.stated(page(297)[1]), (297, "297 вакансий: Python в Москве"))
        self.assertEqual(C.stated("<h1> 163462 вакансии в Москве </h1>")[0], 163462)
        self.assertIsNone(C.stated("<h1>Поиск вакансий</h1>"))

    def test_the_day_takes_the_latest_year_not_in_the_future(self):
        self.assertEqual([C.day_of(s, TODAY) for s in ("23 Декабря", "24 Декабря", "1 января", "29 февраля", "5 Брюмера", "")],
                         ["2026-12-23", "2025-12-24", "2026-01-01", None, None, None])   # 29.02: neither 2026 nor 2025 has one

    def test_the_search_address(self):
        self.assertEqual(C.search_url("python разработчик"),
                         "https://careerist.ru/search/?category=vacancy&text=python+%D1%80%D0%B0%D0%B7%D1%80%D0%B0%D0%B1%D0%BE%D1%82%D1%87%D0%B8%D0%BA")


class List(unittest.TestCase):

    def test_the_pager_is_followed_and_held_against_the_heading(self):
        code, rows, err, asked, _ = run({FIRST: page(3, card(1), card(2), nxt=2), P2: page(3, card(3))})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [FIRST, P2]), err)
        self.assertIn("«3 вакансий: Python в Москве»: 3 vacancy(ies) read on 2 page(s), the site states 3", err)

    def test_fewer_than_stated_is_partial(self):
        code, rows, err, _, _ = run({FIRST: page(5, card(1))})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("4 fewer than the site states", err)

    def test_the_pages_bound_is_said_and_not_a_failure(self):
        code, rows, err, asked, _ = run({FIRST: page(9, card(1), nxt=2), P2: page(9, card(2), nxt=3)}, pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [FIRST, P2]))
        self.assertIn("stopped at the --pages bound (2)", err)

    def test_the_record(self):
        code, rows, _, _, raw = run({FIRST: page(1, card(93339444, title='<em class="searchword">Python</em>-разработчик',
                                                         company="ЭЙЧАР-СОФТ", place="Москва,&nbsp;<span>м.&nbsp;Проспект</span>",
                                                         when="22 Декабря"))})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["partner"], r["place"], r["posted"], r["salary"],
                          r["country"]),
                         ("careerist:93339444", "https://careerist.ru/vakansii/dolzhnost-93339444.html", "Python-разработчик",
                          "ЭЙЧАР-СОФТ", False, "Москва, м. Проспект", "2026-12-22", "от 65 000 руб.", "RU"))
        self.assertNotIn("excerpt", raw)
        for k in C.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_the_sites_reposts_have_no_employer(self):
        _, rows, _, _, _ = run({FIRST: page(1, card(1, company=C.PARTNER, pay=None))})
        self.assertEqual((rows[0]["employer"], rows[0]["partner"], rows[0]["salary"]), (None, True, None))

    def test_a_card_without_its_link_is_partial_and_a_repeat_is_read_once(self):
        bad = card(2).replace("dolzhnost-2.html", "dolzhnost-7.html")
        code, rows, err, _, _ = run({FIRST: page(1, card(1), card(1), bad)})
        self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]))
        self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<h1>Поиск</h1>"), "no «N вакансий» heading"),
                          (page(4), "the heading states 4 and no vacancy card")):
            code, rows, err, _, _ = run({FIRST: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)
        code, _, err, _, _ = run({FIRST: page(3, card(1), nxt=2), P2: (500, "")})
        self.assertEqual(code, 2)

    def test_none_found_is_a_zero(self):
        code, rows, _, _, _ = run({FIRST: page(0)})
        self.assertEqual((code, rows), (0, []))

    def test_a_text_is_required_and_bounded(self):
        for t in ("", "   ", "x" * 101):
            code, _, _, asked, _ = run({}, text=t)
            self.assertEqual((code, asked), (7, []), repr(t)[:20])

    def test_limit(self):
        code, rows, err, _, _ = run({FIRST: page(2, card(1), card(2))}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


class OffByDefault(unittest.TestCase):

    def test_no_request_leaves_unless_the_user_has_written_the_line(self):
        sent = []
        with mock.patch.object(C._refusal, "answer", return_value=(False, "careerist: off")), \
                mock.patch.object(C._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                C.fetch(FIRST)
        self.assertEqual((e.exception.code, sent), (C.EXIT_REFUSED, []))
        self.assertIn("careerist: off", err.getvalue())


if __name__ == "__main__":
    unittest.main()
