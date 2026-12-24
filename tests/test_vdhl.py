"""vdhl.py reads the vacancy posts on vdhl.ru's home page and its pages `/page/N`, and nothing else (#2798).

Measured LIVE 2026-12-23: 5 pages, 50 vacancies, 10 a page next to one non-vacancy article, `<link rel="next">` on
each. Posts below are INVENTED in that shape.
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
    spec = importlib.util.spec_from_file_location("_t2798_vdhl", os.path.join(SCRIPTS, "vdhl.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


V = load()
P1, P2, P3 = "https://vdhl.ru/", "https://vdhl.ru/page/2", "https://vdhl.ru/page/3"


def post(ident, cats="category-vacancy category-full", heading="работа в нко", first="Финансовый менеджер в фонд.",
         when="21.12.2026", pay="собеседование", slug=None):
    slug = slug or f"rabota-v-nko-{ident}"
    para = f"<p>{first}</p><p>Rest of the excerpt, never kept</p>" if first is not None else ""
    return (f'<article id="post-{ident}" class="post-{ident} post type-post hentry {cats} tag-x"> <div class="post-item">'
            f' <header class="entry-header"> <h1 class="entry-title"><a href="https://vdhl.ru/{slug}" rel="bookmark">{heading}</a>'
            f'</h1> </header> <div class="vacancy-salary"> <span class="date">{when}</span> <span class="salary">{pay}</span>'
            f' </div> <div class="entry-content"> {para} </div> </div> </article>')


def other(ident):
    return (f'<article id="post-{ident}" class="post-{ident} post hentry category-oow tag-rezyume" > '
            f'<a href="" title="Как составить резюме?"></a> </article>')


def page(*arts, nxt=None):
    link = f'<link rel="next" href="https://vdhl.ru/page/{nxt}" />' if nxt else ""
    return 200, f"<head>{link}</head><body>{''.join(arts)}</body>"


def run(answers, pages=5, limit=None):
    asked = []

    def get(url):
        asked.append(url)
        return answers[url]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            V.cmd_list(argparse.Namespace(pages=pages, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class Parts(unittest.TestCase):

    def test_the_day(self):
        self.assertEqual([V.day_of(s) for s in ("21.12.2026", " 01.02.2027 ", "21.12.26", "", "2026-12-21")],
                         ["2026-12-21", "2027-02-01", None, None, None])

    def test_only_the_home_page_and_its_pages_are_asked(self):
        for good in (P1, P2, "https://vdhl.ru/page/469"):
            self.assertTrue(V.is_list(good), good)
        for bad in ("https://vdhl.ru/category/vacancy/full", "https://vdhl.ru/?cat=1", "https://vdhl.ru/page/2?x=1",
                    "https://vdhl.ru/tag/x", "http://vdhl.ru/", "https://evil.example/", "https://vdhl.ru/page/0",
                    "https://vdhl.ru/rabota-v-nko-1302", "https://vdhl.ru/page/2/feed", ""):
            self.assertFalse(V.is_list(bad), bad)

    def test_any_other_address_never_leaves(self):
        sent = []
        ok = {"allowed": True, "reason": "stub"}
        with mock.patch.object(V, "robots_allowed", return_value=ok), \
                mock.patch.object(V._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                V.fetch("https://vdhl.ru/category/vacancy/full")
        self.assertEqual((e.exception.code, sent), (V.EXIT_REFUSED, []))
        self.assertIn("never sent", err.getvalue())


class List(unittest.TestCase):

    def test_the_pages_are_followed_and_other_articles_skipped(self):
        code, rows, err, asked, _ = run({P1: page(post(1), other(9), post(2), nxt=2), P2: page(post(3))})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [P1, P2]), err)
        self.assertIn("3 vacancy(ies) read on 2 page(s); the site states no count", err)
        self.assertNotIn("--pages bound", err)

    def test_a_next_link_that_is_not_the_next_page_is_not_followed(self):
        code, _, _, asked, _ = run({P1: page(post(1), nxt=3)})
        self.assertEqual((code, asked), (0, [P1]))

    def test_the_pages_bound_is_said_and_not_a_failure(self):
        code, rows, err, asked, _ = run({P1: page(post(1), nxt=2), P2: page(post(2), nxt=3)}, pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the --pages bound (2)", err)

    def test_the_record(self):
        _, rows, _, _, raw = run({P1: page(post(137289, pay="от 60 000 р."))})
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["heading"], r["posted"], r["salary"], r["freelance"], r["country"]),
                         ("vdhl:137289", "https://vdhl.ru/rabota-v-nko-137289", "Финансовый менеджер в фонд.", "работа в нко",
                          "2026-12-21", "от 60 000 р.", False, "RU"))
        self.assertNotIn("never kept", raw)
        for k in V.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_freelance_and_a_post_without_a_paragraph(self):
        _, rows, _, _, _ = run({P1: page(post(1, cats="category-vacancy category-freelance", first=None, heading="Дизайнер"))})
        self.assertEqual((rows[0]["freelance"], rows[0]["title"]), (True, "Дизайнер"))

    def test_a_vacancy_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        for bad in (post(5, when="вчера"), post(6, slug="BAD SLUG"), post(7, first=None, heading=" ")):
            code, rows, err, _, _ = run({P1: page(post(1), post(1), bad)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), bad[:80])
            self.assertIn("1 vacancy post(s) did not read", err)

    def test_a_changed_page_or_a_challenge_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>checking your browser</html>"), "no post on the page")):
            code, rows, err, _, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_a_page_of_other_articles_only_is_zero_not_broken(self):
        code, rows, _, _, _ = run({P1: page(other(1))})
        self.assertEqual((code, rows), (0, []))

    def test_limit(self):
        code, rows, err, _, _ = run({P1: page(post(1), post(2))}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
