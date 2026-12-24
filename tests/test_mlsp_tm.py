"""mlsp_tm.py reads Turkmenistan's employment portal list, newest first, cut by age (#2837).

Shape measured LIVE 2026-12-23 (10 cards a page, 559 pages, 2023 posts still listed); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2837_mlsp", os.path.join(SCRIPTS, "mlsp_tm.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
TODAY = dt.date(2026, 12, 23)


def card(i, posted="21.12.2026", title=None, pay="2164 TMT", emp="   "):
    title = f"inžener {i}" if title is None else title
    return (f'<div class="card mt-2" style="padding:20px"><li style="list-style: none;"><a href="vacancy/{i}">'
            f'<div class="description"><section class="twoRow"><h4 style="width: 90%">{title}</h4>'
            f'<p class="price">{pay}</p></section><div class="bottom"><p class="cardBlueValue">{emp}</p>'
            f'<p>Iş ýeriniň ýerleşýän ýeri: <span class="cardValue">Daşoguz</span></p>'
            f'<p>Çap edilen senesi: <span class="cardValue">{posted}</span></p></div></div></a></li></div>')


def page(*cards_, last=559):
    pager = "".join(f'<a href="https://mlsp.gov.tm/filter_vacancies?page={n}">{n}</a>' for n in sorted({2, 3, last}) if 1 < n <= last)
    return 200, f'<div class="col-md-8 pt-4">{"".join(cards_)}</div>{pager}'


def run(pages, days=60, max_pages=40, limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(days=days, pages=max_pages, limit=limit), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked


P1, P2, P3 = M.LIST, M.page_url(2), M.page_url(3)


class Parts(unittest.TestCase):

    def test_only_list_pages_are_asked(self):
        for good in (P1, P2, M.page_url(559), M.page_url(1234)):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.LIST + "?page=1", M.LIST + "?page=0", M.LIST + "?page=12345", M.LIST + "?page=2&salary=1",
                    "https://mlsp.gov.tm/vacancy/1", "http://mlsp.gov.tm/filter_vacancies", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch("https://mlsp.gov.tm/vacancy/1")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_day(self):
        self.assertEqual([M.day_of(s) for s in ("21.12.2026", "31.02.2026", "2026-12-21", "")],
                         [dt.date(2026, 12, 21), None, None, None])


class List(unittest.TestCase):

    def test_the_record_and_the_age_cut(self):
        code, rows, err, asked = run({P1: page(card(3), card(2, emp=" Balkan Nebit ")), P2: page(card(1, "01.11.2026"), card(0))},
                                     days=30)
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["3", "2"], [P1, P2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["country"], r["posted"],
                          r["salary"], r["salary_min"], r["salary_currency"]),
                         ("mlsp-tm:3", "https://mlsp.gov.tm/vacancy/3", "inžener 3", None, "Daşoguz", "TM", "2026-12-21",
                          "2164 TMT", 2164, "TMT"))
        self.assertEqual(rows[1]["employer"], "Balkan Nebit")
        self.assertIn("2 vacancy(ies) read on 2 page(s), stopped at the first card posted before 2026-11-23 (--days 30); "
                      "the pager's last page was 559", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_the_page_bound_and_the_end(self):
        code, rows, err, asked = run({P1: page(card(3)), P2: page(card(2))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, rows, err, asked = run({P1: page(card(3), last=2), P2: page(card(2), last=2)})
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at the end of the list", err)
        code, rows, err, asked = run({P1: page(card(3)), P2: page()})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at the end of the list", err)

    def test_pay_that_is_not_a_figure(self):
        _, rows, _, _ = run({P1: page(card(1, pay="Ylalaşyk boýunça"), last=1)})
        self.assertEqual((rows[0]["salary"], rows[0]["salary_min"], rows[0]["salary_currency"]), ("Ylalaşyk boýunça", None, None))

    def test_a_card_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        for bad in (card(5).replace('href="vacancy/5"', 'href="x/5"'), card(6, title=" "), card(7, posted="soon")):
            code, rows, err, _ = run({P1: page(card(1), card(1), bad, last=1)})
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), bad[60:140])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no vacancy column")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_bounds_are_shaped_before_sending(self):
        for days, pages in ((0, 40), (60, 0)):
            code, _, _, asked = run({}, days=days, max_pages=pages)
            self.assertEqual((code, asked), (7, []))

    def test_limit(self):
        code, rows, err, _ = run({P1: page(card(1), card(2), last=1)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
