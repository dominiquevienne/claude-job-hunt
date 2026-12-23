"""busy_az.py reads Busy.az's vacancy list against the count its title states, off by default (#2293).

Shape read 2026-12-23 (Q56: «1223 aktiv elan», 24 a page, `?page=N` pager with a «next» arrow); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2293_bz", os.path.join(SCRIPTS, "busy_az.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, title=None, emp="Nümunə MMC", place="Bakı", age="3 saat əvvəl", premium=False, link=True):
    title = f"Mühasib {i}" if title is None else title
    head = f'<h3><a href="/vacancy/{i}/muhasib-{i}">{title}</a></h3>' if link else f'<h3><span>{title}</span></h3>'
    return (f'<div class="job-card{" premium" if premium else ""} "><div class="job-card-content"><div class="job-card-header">'
            f'<div class="job-card-title">{head}<div class="job-card-meta"><p><a href="/company/x">{emp}</a></p>'
            f'<span><i class="icon-material-outline-location-on"></i> <!-- -->{place}</span>'
            f'<span><i class="icon-material-outline-access-time"></i> <!-- -->{age}</span></div></div></div></div></div>')


def page(n_page, *cards_, n=1223, last=False):
    nxt = "" if last else f'<li class="pagination-arrow"><a href="/vacancies?page={n_page + 1}"><i></i></a></li>'
    return 200, (f'<html><head><title>Vakansiyalar və İş Elanları 2026: {n} aktiv elan</title></head><body>'
                 f'{"".join(cards_)}<nav class="pagination"><ul>{nxt}</ul></nav></body></html>')


def run(pages, max_pages=60, limit=None):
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


P1, P2, P3 = M.LIST, M.page_url(2), M.page_url(3)


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a: sent.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST)
        self.assertEqual((e.exception.code, sent), (7, []))


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        self.assertEqual((P1, P2, P3), ("https://busy.az/vacancies", "https://busy.az/vacancies?page=2",
                                        "https://busy.az/vacancies?page=3"))
        for good in (P1, P2, M.page_url(51)):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.LIST + "?page=1", M.LIST + "?page=0", M.LIST + "?page=2&lang=en", M.LIST + "?lang=en",
                    M.LIST + "?category=it", "https://busy.az/vacancy/1/x", "https://busy.az/remote",
                    "http://busy.az/vacancies", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST + "?page=2&lang=en")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P2)
            self.assertEqual(e.exception.code, code)

    def test_the_count_and_the_arrow(self):
        _, b = page(1, card(1), n=1223)
        self.assertEqual((M.stated(b), M.has_next(b, 1), M.has_next(b, 2)), (1223, True, False))
        self.assertIsNone(M.stated("<title>Vakansiyalar</title><p>1223 aktiv elan</p>"))
        self.assertFalse(M.has_next(page(1, card(1), last=True)[1], 1))


class List(unittest.TestCase):

    def test_the_record_and_the_end_at_the_stated_count(self):
        code, rows, err, asked = run({P1: page(1, card(1, premium=True), card(2), n=3),
                                      P2: page(2, card(1, premium=True), card(3), n=3)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [P1, P2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["age"], r["premium"],
                          r["country"]),
                         ("busy-az:1", "https://busy.az/vacancy/1/muhasib-1", "Mühasib 1", "Nümunə MMC", "Bakı",
                          "3 saat əvvəl", True, "AZ"))
        self.assertFalse(rows[1]["premium"])
        self.assertIn("3 advert(s) read on 2 page(s) against 3 stated, stopped at the stated count", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_the_end_of_the_pager(self):
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2, card(2), last=True)})
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the end of the pager", err)

    def test_a_page_of_cards_already_read_ends(self):
        code, rows, err, asked = run({P1: page(1, card(1, premium=True)), P2: page(2, card(1, premium=True))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at a page with no card not already read", err)
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2)})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))

    def test_the_page_bound_stops(self):
        code, rows, err, asked = run({P1: page(1, card(1)), P2: page(2, card(2))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5, title=" "), card(6, emp=""), card(7, place=""), card(8, link=False)):
            code, rows, err, _ = run({P1: page(1, card(1), bad, n=2, last=True)})
            self.assertEqual((code, len(rows)), (6, 1), bad[:200])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"), ((200, "<html>Just a moment</html>"), "no card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(1, card(1), card(2), n=2)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
