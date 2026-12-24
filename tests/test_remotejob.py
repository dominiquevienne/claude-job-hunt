"""remotejob.py reads Remote-job.ru's GET vacancy search for a text, against «Найдено вакансий: N» (#2795).

Measured LIVE 2026-12-23: `python` → «Найдено вакансий: 1 008», 20 `div.vacancy_item` a page, 51 pages, 1 008 read.
Cards below are INVENTED in that shape.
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
    spec = importlib.util.spec_from_file_location("_t2795_remotejob", os.path.join(SCRIPTS, "remotejob.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = load()
P1, P2, P3 = R.search_url("python"), R.search_url("python", 2), R.search_url("python", 3)


def card(ident, title=None, when="22 декабря 2026,", company="IBS", pay="от 110 000 до 110 000 руб."):
    title = f"Разработчик <span style='background-color: yellow'>Python</span> {ident}" if title is None else title
    comp = f'<small> <a style="" href=" https://remote-job.ru/search?companyName={company} ">{company}</a> </small>' if company else ""
    return (f'<div class="vacancy_item"> <div class="row"> <div class="col-xs-10"> <h2> '
            f'<a target="_blank" href="/vacancy/show/{ident}/razrabotchik-{ident}" > {title} (удаленная работа) </a> <br> '
            f'<small style="font-size: 0.5em"> {when} </small> {comp} </h2> <h3> {pay} </h3> </div> '
            f'<div class="col-xs-12"> Excerpt never kept </div> </div> </div> <hr> ')


def page(n, *cards, nxt=None):
    link = (f'<a href="\n            /search?search%5Bquery%5D=python&amp;search%5BsearchType%5D=vacancy&amp;page={nxt}\n    ">{nxt}</a>'
            if nxt else "")
    return 200, f'<h2> Найдено вакансий: {n} </h2>{"".join(cards)}{link}'


def run(answers, text="python", pages=60, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return answers[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            R.cmd_list(argparse.Namespace(text=text, pages=pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class Parts(unittest.TestCase):

    def test_the_count(self):
        self.assertEqual([R.stated(page(x)[1]) for x in ("1 008", "21\u00a0346", "7")], [1008, 21346, 7])
        self.assertIsNone(R.stated("<h2>Поиск</h2>"))

    def test_the_day(self):
        self.assertEqual([R.day_of(s) for s in ("22 декабря 2026,", "1 января 2027", "", "22 Брюмера 2026,", "22 декабря")],
                         ["2026-12-22", "2027-01-01", None, None, None])

    def test_only_a_vacancy_search_of_this_host_is_asked(self):
        self.assertTrue(R.is_search(P1) and R.is_search(P2))
        for bad in (P1.replace("vacancy", "resume"), P1.replace("https://remote-job.ru", "https://evil.example"),
                    P1.replace("http" + "s://", "http://"), P1 + "&companyName=x", "https://remote-job.ru/vacancy/show/1/x",
                    "https://remote-job.ru/search?search%5BsearchType%5D=vacancy"):
            self.assertFalse(R.is_search(bad), bad)

    def test_a_request_that_is_not_a_vacancy_search_never_leaves(self):
        sent = []
        ok = {"allowed": True, "reason": "stub"}
        with mock.patch.object(R, "robots_allowed", return_value=ok), \
                mock.patch.object(R._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                R.fetch(P1.replace("vacancy", "resume"))
        self.assertEqual((e.exception.code, sent), (R.EXIT_REFUSED, []))
        self.assertIn("not a vacancy search", err.getvalue())


class List(unittest.TestCase):

    def test_the_pager_is_followed_and_held_against_the_count(self):
        code, rows, err, asked, _ = run({P1: page(3, card(1), card(2), nxt=2), P2: page(3, card(3))})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [P1, P2]), err)
        self.assertIn("«python»: 3 vacancy(ies) read on 2 page(s), the site states 3", err)

    def test_a_link_to_another_page_than_the_next_is_not_followed(self):
        code, rows, err, asked, _ = run({P1: page(1, card(1), nxt=3)})
        self.assertEqual((code, asked), (0, [P1]))

    def test_fewer_than_stated_is_partial(self):
        code, rows, err, _, _ = run({P1: page(4, card(1))})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("3 fewer than the site states", err)

    def test_the_pages_bound_is_said_and_not_a_failure(self):
        code, rows, err, asked, _ = run({P1: page(9, card(1), nxt=2), P2: page(9, card(2), nxt=3)}, pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the --pages bound (2)", err)

    def test_the_record(self):
        code, rows, _, _, raw = run({P1: page(1, card(1556747))})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["posted"], r["salary"], r["place"], r["country"]),
                         ("remotejob:1556747", "https://remote-job.ru/vacancy/show/1556747/razrabotchik-1556747",
                          "Разработчик Python 1556747", "IBS", "2026-12-22", "от 110 000 до 110 000 руб.", "remote", "RU"))
        self.assertNotIn("Excerpt", raw)
        for k in R.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_the_highlight_inside_a_word_leaves_no_space(self):
        _, rows, _, _, _ = run({P1: page(1, card(1, title="Автотестировщик Java/<span style='background-color: yellow'>Python</span>"))})
        self.assertEqual(rows[0]["title"], "Автотестировщик Java/Python")

    def test_no_day_no_salary_no_company(self):
        _, rows, _, _, _ = run({P1: page(1, card(1, when="", company="", pay="з.п. не указана"))})
        self.assertEqual((rows[0]["posted"], rows[0]["salary"], rows[0]["employer"]), (None, None, None))

    def test_a_card_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        nolink = card(5).replace('href="/vacancy/show/5/', 'href="/elsewhere/5/')
        for bad in (nolink, card(6, title=" ")):
            code, rows, err, _, _ = run({P1: page(1, card(1), card(1), bad)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), bad[:60])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_or_a_challenge_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>checking your browser</html>"), "no «Найдено вакансий: N»"),
                          (page(4), "the site states 4 and no vacancy card")):
            code, rows, err, _, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_none_found_is_a_zero(self):
        code, rows, _, _, _ = run({P1: page(0)})
        self.assertEqual((code, rows), (0, []))

    def test_a_text_is_required_and_bounded(self):
        for t in ("", "  ", "x" * 101):
            code, _, _, asked, _ = run({}, text=t)
            self.assertEqual((code, asked), (7, []))

    def test_limit(self):
        code, rows, err, _, _ = run({P1: page(2, card(1), card(2))}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
