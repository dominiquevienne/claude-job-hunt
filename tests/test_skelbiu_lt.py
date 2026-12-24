"""skelbiu_lt.py reads Skelbiu.lt's job offers «Siūlo darbą» page by page, off by default (#2295).

Shape read 2026-12-23 (Q56: «6 884 skelbimai», 24 cards on page 1, `rel="next"` to `…/siulo-darba/2`); cards below are
INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2295_sk", os.path.join(SCRIPTS, "skelbiu_lt.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, title=None, line="UAB Pavyzdys, Kaunas, prieš 2 d.", salary="1500-2000 €/mėn.", bold=False, data_id=None):
    title = f"Reikalingas vairuotojas {i}" if title is None else title
    sal = f"<div class='salary'>{salary}</div>" if salary else ""
    return (f'<a href="/skelbimai/reikalingas-vairuotojas-{i}.html" class="js-cfuser-link cozy-list-item {"bold " if bold else ""} '
            f'mobile" data-item-id="{data_id or i}" id="ads{i}"> <div class="collapsed-content"> <div class="title">{title}</div>'
            f' <div class="price-line">{sal}</div> <div class="time-line">{line}</div> </div></a>')


def page(n_page, *cards_, n=6884, end=False):
    nxt = "" if end else f'<link rel="next" href="/skelbimai/paslaugos-darbas/siulo-darba/{n_page + 1}"/>'
    return 200, (f'<html><head>{nxt}</head><body><div class="items-count"><span>{n:,}</span> skelbimai</div>'
                 .replace(",", "\u00a0") + f'{"".join(cards_)}</body></html>')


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


P1, P2, P3 = M.LIST, M.page_url(2), M.page_url(3)
I1, I2, I3, I4 = 10000001, 10000002, 10000003, 10000004


class OffByDefault(unittest.TestCase):

    def test_nothing_leaves_before_the_answer(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(False, "x: off")), \
                mock.patch.object(M, "robots_allowed", side_effect=lambda *a, **k: sent.append(a)), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST)
        self.assertEqual((e.exception.code, sent), (7, []))

    def test_the_warning_names_the_ai_clause(self):
        self.assertIn("artificial intelligence systems", M._refusal.quoted(M.REFUSED))


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        self.assertEqual((P1, P2, P3), ("https://m.skelbiu.lt/skelbimai/paslaugos-darbas/siulo-darba/",
                                        "https://m.skelbiu.lt/skelbimai/paslaugos-darbas/siulo-darba/2",
                                        "https://m.skelbiu.lt/skelbimai/paslaugos-darbas/siulo-darba/3"))
        for good in (P1, P2, M.page_url(287)):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.LIST + "1", M.LIST + "0", M.LIST + "2?keywords=x", M.LIST + "2/", M.LIST + "vairuotojai/",
                    "https://m.skelbiu.lt/skelbimai/paslaugos-darbas/", "https://m.skelbiu.lt/skelbimai/x-12345678.html",
                    "https://www.skelbiu.lt/skelbimai/paslaugos-darbas/siulo-darba/", "http://m.skelbiu.lt/skelbimai/"
                    "paslaugos-darbas/siulo-darba/", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST + "2?keywords=x")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_rules_refuse_and_cannot_say(self):
        for allowed, code in ((False, 7), (None, 8)):
            with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                    mock.patch.object(M, "robots_allowed", return_value={"allowed": allowed, "reason": "stub"}), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                M.gate(P2)
            self.assertEqual(e.exception.code, code)

    def test_the_count_the_arrow_and_the_line(self):
        _, b = page(1, card(I1), n=6884)
        self.assertEqual((M.stated(b), M.has_next(b, 1), M.has_next(b, 2)), (6884, True, False))
        self.assertIsNone(M.stated("<p>6 884 skelbimai</p>"))
        self.assertEqual([M.line_parts(x) for x in ("UAB Top, Kaunas, prieš 2 d.", "Vilnius, gruodžio 16 d.",
                                                    "UAB,,Klaipėdos monolitas'', Klaipėda, gruodžio 03 d.",
                                                    "A, B, Vilnius, prieš 1 d.", "Vilnius", "", None, ", Vilnius, x")],
                         [("UAB Top", "Kaunas", "prieš 2 d."), (None, "Vilnius", "gruodžio 16 d."),
                          ("UAB,,Klaipėdos monolitas''", "Klaipėda", "gruodžio 03 d."), ("A, B", "Vilnius", "prieš 1 d."),
                          (None, None, None), (None, None, None), (None, None, None), (None, None, None)])


class List(unittest.TestCase):

    def test_the_record_and_the_end_at_the_stated_count(self):
        code, rows, err, asked = run({P1: page(1, card(I1, bold=True), card(I2, line="Vilnius, prieš 6 val.", salary=None), n=3),
                                      P2: page(2, card(I2), card(I3), n=3)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, [str(I1), str(I2), str(I3)], [P1, P2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["poster"], r["place"], r["salary"], r["day"], r["bold"],
                          r["country"]),
                         (f"skelbiu-lt:{I1}", f"https://m.skelbiu.lt/skelbimai/reikalingas-vairuotojas-{I1}.html",
                          f"Reikalingas vairuotojas {I1}", "UAB Pavyzdys", "Kaunas", "1500-2000 €/mėn.", "prieš 2 d.", True,
                          "LT"))
        self.assertEqual((rows[1]["poster"], rows[1]["salary"], rows[1]["bold"]), (None, None, False))
        self.assertIn("3 advert(s) read on 2 page(s) against 3 stated, stopped at the stated count", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_the_end_of_the_pager(self):
        code, rows, err, asked = run({P1: page(1, card(I1)), P2: page(2, card(I2), end=True)})
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the end of the pager", err)

    def test_a_page_with_nothing_new_ends_and_says_an_empty_one(self):
        code, rows, err, asked = run({P1: page(1, card(I1, bold=True)), P2: page(2, card(I1, bold=True))})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at a page with no card not already read.", err)
        code, rows, err, asked = run({P1: page(1, card(I1)), P2: page(2)})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("(page 2 held no card at all)", err)

    def test_the_page_bound_stops(self):
        code, rows, err, asked = run({P1: page(1, card(I1)), P2: page(2, card(I2))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(I4, title=" "), card(I4, line="Kaunas"), card(I4, line=""), card(I4, data_id=99999999)):
            code, rows, err, _ = run({P1: page(1, card(I1), bad, n=2, end=True)})
            self.assertEqual((code, len(rows)), (6, 1), bad[:220])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((403, ""), "HTTP 403"),
                          ((200, "<html>Just a moment</html>"), "no card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(1, card(I1), card(I2), n=2)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
