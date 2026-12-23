"""workwork_lt.py reads workwork.lt's job list and pager, off by default (#2296).

Shape read 2026-12-23 (Q56: the root is the list, 50 cards a page, `/jobs?page=N`, no total stated; a Jobboardly
board like ETcareers, #2297, whose trap test is carried over here); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2296_ww", os.path.join(SCRIPTS, "workwork_lt.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(slug, title="Data Analyst", emp="Acme UAB", kind="Full-time", work="On-site", place="Vilnius, Lithuania",
         salary="€3,000 - €4,000 EUR monthly", age="2 days", initial=None):
    logo = f'<span class="text-xl">{initial}</span>' if initial else '<img alt="logo" src="x.png" />'
    badge = (f'<p class="inline-flex"><span>{kind}</span></p><p class="sm:hidden"><span>{kind}</span></p>' if kind else "")
    sal = f"<p>{salary}</p>" if salary else ""
    return (f'<li> <a class="block rounded-xl border" style="x" href="/jobs/{slug}"> <div>{logo}</div>'
            f'<div><h3 class="text-lg">{title}</h3> <p class="text-sm">{emp}</p></div>{badge}'
            f'<p class="flex"><span class="w">{work}</span></p><p class="flex">{place}</p>{sal}<p>{age}</p></a> </li>')


def page(n_page, *cards_, end=False):
    nxt = "" if end else f'<a href="/jobs?page={n_page + 1}">Next</a>'
    return 200, f'<html><body><ul role="list">{"".join(cards_)}</ul>{nxt}</body></html>'


def run(pages, max_pages=20, limit=None):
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


class Parts(unittest.TestCase):

    def test_only_the_list_and_its_pager_are_asked(self):
        self.assertEqual((P1, P2, P3), ("https://workwork.lt/", "https://workwork.lt/jobs?page=2",
                                        "https://workwork.lt/jobs?page=3"))
        for good in (P1, P2, M.page_url(40)):
            self.assertTrue(M.is_list(good), good)
        for bad in ("https://workwork.lt/jobs?page=1", "https://workwork.lt/jobs?page=0", "https://workwork.lt/jobs",
                    "https://workwork.lt/jobs?page=2&salary_min=1", "https://workwork.lt/jobs/data-analyst-1a2b",
                    "https://workwork.lt/jobs/new", "https://workwork.lt", "http://workwork.lt/", "https://tools.workwork.lt/", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch("https://workwork.lt/jobs?page=2&salary_min=1")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P2)
            self.assertEqual(e.exception.code, code)

    def test_the_arrow(self):
        _, b = page(1, card("a-1"))
        self.assertEqual((M.has_next(b, 1), M.has_next(b, 2)), (True, False))


class Cards(unittest.TestCase):

    def test_the_record(self):
        (_, r), = M.cards(page(1, card("data-analyst-1a2b"))[1])
        self.assertEqual(r, {"source": "workwork-lt", "ledger_id": "workwork-lt:data-analyst-1a2b",
                             "id": "data-analyst-1a2b", "url": "https://workwork.lt/jobs/data-analyst-1a2b",
                             "title": "Data Analyst", "employer": "Acme UAB", "type": "Full-time", "workplace": "On-site",
                             "place": "Vilnius, Lithuania", "salary": "€3,000 - €4,000 EUR monthly", "age": "2 days",
                             "country": "LT"})

    def test_the_logos_initial_is_no_type(self):
        """The trap of ETcareers (#2297), on the same platform: a card without a logo prints the employer's initial in a
        `<span>` before the title."""
        (_, r), = M.cards(page(1, card("b-1", emp="Bybit", initial="B"))[1])
        self.assertEqual((r["type"], r["employer"], r["workplace"]), ("Full-time", "Bybit", "On-site"))
        (_, r), = M.cards(page(1, card("b-2", emp="Bybit", initial="B", kind=None))[1])
        self.assertEqual((r["type"], r["workplace"]), (None, "On-site"))

    def test_a_salary_in_euro_signs_or_in_eur_alone(self):
        for salary in ("€3,000 monthly", "3000 EUR monthly"):
            (_, r), = M.cards(page(1, card("s-1", salary=salary))[1])
            self.assertEqual((r["salary"], r["place"]), (salary, "Vilnius, Lithuania"), salary)

    def test_a_salary_is_never_taken_for_the_place(self):
        (_, r), = M.cards(page(1, card("s-2", place=""))[1])
        self.assertIsNone(r)

    def test_no_badge_no_salary_and_remote(self):
        (_, r), = M.cards(page(1, card("l-1", kind=None, salary=None, work="Remote", place="Lithuania"))[1])
        self.assertEqual((r["type"], r["salary"], r["workplace"], r["place"]), (None, None, "Remote", "Lithuania"))


class List(unittest.TestCase):

    def test_the_end_of_the_pager(self):
        code, rows, err, asked = run({P1: page(1, card("a-1"), card("b-2")), P2: page(2, card("b-2"), card("c-3"), end=True)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["a-1", "b-2", "c-3"], [P1, P2]), err)
        self.assertIn("3 advert(s) read on 2 page(s) — the site states no total — stopped at the end of the pager", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(rows[0][k], k)

    def test_a_page_with_nothing_new_ends(self):
        code, rows, err, asked = run({P1: page(1, card("a-1")), P2: page(2, card("a-1"))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at a page with no card not already read", err)
        code, rows, err, asked = run({P1: page(1, card("a-1")), P2: page(2)})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))

    def test_the_page_bound_stops(self):
        code, rows, err, asked = run({P1: page(1, card("a-1")), P2: page(2, card("b-2"))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2; the pager goes on", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card("z-9", title=" "), card("z-9", emp=" "), card("z-9", age="soon"), card("z-9", age=""),
                    card("z-9", place="", salary=None)):
            code, rows, err, _ = run({P1: page(1, card("a-1"), bad, end=True)})
            self.assertEqual((code, len(rows)), (6, 1), bad[:240])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"), ((200, "<html>Just a moment</html>"), "no card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(1, card("a-1"), card("b-2"), end=True)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
