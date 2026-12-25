"""helloworld_rs.py reads HelloWorld.rs's job list with each card's deadline, off by default (#2188).

Shape read 2026-12-23 (Q56: «Posao (179 oglasa)», 30 a page, offset pager); cards below are INVENTED.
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
    spec = importlib.util.spec_from_file_location("_t2188_hw", os.path.join(SCRIPTS, "helloworld_rs.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()


def card(i, title=None, emp=" Acme d.o.o. ", place="Beograd | Hibrid", end="09.01.2027."):
    title = f"Senior Engineer {i} " if title is None else title
    return (f'<div class="card"><h3><a data-job-id="{i}" href="/posao/Senior-Engineer/Acme/{i}?disable_saved_search=1&amp;item_index=0" '
            f'class="__ga4_job_title">{title}</a></h3><h4 class="font-semibold"> <a href=x>{emp}</a> </h4>'
            f'<div><p class="text-sm font-semibold">{place}</p></div><div><p class="text-sm font-semibold">{end}</p></div></div>')


def page(*cards_, n=179):
    return 200, f'<h1>Posao <span>({n} oglasa)</span></h1>{"".join(cards_)}'


READ_DAY = "2026-12-25"          # pinned: the cards' deadline (2027-01-09) must stay ahead of it whatever the clock says


def run(pages, max_pages=20, limit=None, day=READ_DAY):
    asked = []

    def get(u):
        asked.append(u)
        return pages[u]
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), mock.patch.object(M, "today", return_value=day):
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
        self.assertEqual((P2, P3), ("https://www.helloworld.rs/oglasi-za-posao/stranica/30",
                                    "https://www.helloworld.rs/oglasi-za-posao/stranica/60"))
        for good in (P1, P2, M.page_url(6)):
            self.assertTrue(M.is_list(good), good)
        for bad in (M.LIST + "stranica/31", M.LIST + "stranica/0", M.LIST + "stranica/30?show_more=1", M.LIST + "xml",
                    "https://www.helloworld.rs/konkurs/1", "http://www.helloworld.rs/oglasi-za-posao/", ""):
            self.assertFalse(M.is_list(bad), bad)

    def test_another_address_never_leaves(self):
        sent = []
        with mock.patch.object(M._refusal, "answer", return_value=(True, "x: on")), \
                mock.patch.object(M, "robots_allowed", return_value={"allowed": True, "reason": "stub"}), \
                mock.patch.object(M._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as e:
            M.fetch(M.LIST + "stranica/31")
        self.assertEqual((e.exception.code, sent), (7, []))
        self.assertIn("never sent", err.getvalue())

    def test_the_day_and_the_country(self):
        self.assertEqual([M.day_of(s) for s in ("09.01.2027.", "09.01.2027", "31.02.2027.", "2027-01-09", "")],
                         ["2027-01-09", "2027-01-09", None, None, None])
        self.assertEqual([M.country_of(p) for p in ("Beograd | Hibrid", "Rad od kuće", "Inostranstvo | Rad od kuće",
                                                     "Brčko (BiH), rad od kuće", "Remote", "remote", None)],
                         ["RS", "RS", None, None, None, None, None])


class List(unittest.TestCase):

    def test_the_record_and_the_end_at_the_stated_count(self):
        code, rows, err, asked = run({P1: page(card(1), card(2, place="Inostranstvo"), n=45),
                                      P2: page(card(2), card(3), n=45)})
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["1", "2", "3"], [P1, P2]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["place"], r["deadline"], r["country"]),
                         ("helloworld-rs:1", "https://www.helloworld.rs/posao/Senior-Engineer/Acme/1", "Senior Engineer 1",
                          "Acme d.o.o.", "Beograd | Hibrid", "2027-01-09", "RS"))
        self.assertIsNone(rows[1]["country"])
        self.assertIn("3 advert(s) read on 2 page(s) against 45 stated, stopped at the end of the list", err)
        for k in M.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_an_empty_page_ends_and_the_page_bound_stops(self):
        code, rows, err, asked = run({P1: page(card(1)), P2: page()})
        self.assertEqual((code, len(rows), asked), (0, 1, [P1, P2]))
        self.assertIn("stopped at the end of the list", err)
        code, rows, err, asked = run({P1: page(card(1)), P2: page(card(2))}, max_pages=2)
        self.assertEqual((code, len(rows), asked), (0, 2, [P1, P2]))
        self.assertIn("stopped at --pages 2", err)
        code, _, _, asked = run({}, max_pages=0)
        self.assertEqual((code, asked), (7, []))

    def test_a_card_that_does_not_read_is_partial(self):
        for bad in (card(5, title=" "), card(6, emp=""), card(7, end="uskoro")):
            code, rows, err, _ = run({P1: page(card(1), bad, n=2)})
            self.assertEqual((code, len(rows)), (6, 1), bad[:160])
            self.assertIn("1 card(s) did not read", err)

    def test_a_changed_page_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no «Posao (N oglasa)» and no card")):
            code, rows, err, _ = run({P1: got})
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_limit(self):
        code, rows, err, _ = run({P1: page(card(1), card(2), n=2)}, limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)



class PastAndUnmarked(unittest.TestCase):
    """#2188, the pilot's ruling of 2026-12-25: a past deadline is counted from the card; non-job notices are not
    marked by the source, and the run says so — never «0», which would claim a count we did not make."""

    def test_a_past_deadline_is_counted_apart_and_a_deadline_today_is_open(self):
        body = page(card(1, end="24.12.2026."), card(2, end="25.12.2026."), card(3), n=3)
        code, rows, err, _ = run({P1: body})
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["2", "3"]))
        self.assertIn("1 past their deadline (before 2026-12-25), counted apart and not emitted", err)

    def test_non_job_notices_are_said_unmarked_never_zero(self):
        _code, _rows, err, _ = run({P1: page(card(1), n=1)})
        self.assertIn("non-job notices: not marked by the source", err)
        self.assertNotRegex(err, r"\b0 non-job")
        self.assertIn("0 past their deadline", err)          # this one IS a count: the deadline is on every card

    def test_a_belgrade_midnight_keeps_the_advert_open_never_drops_it(self):
        # 2026-12-25 00:30 in Belgrade is 2026-12-24 23:30 UTC: the read day is the 24th, so a deadline of the 24th,
        # Belgrade's yesterday, is still emitted, and nothing of the 25th or later is ever counted past
        body = page(card(1, end="24.12.2026."), card(2, end="25.12.2026."), card(3, end="23.12.2026."), n=3)
        _code, rows, err, _ = run({P1: body}, day="2026-12-24")
        self.assertEqual([r["id"] for r in rows], ["1", "2"])
        self.assertIn("1 past their deadline (before 2026-12-24)", err)

    def test_the_read_day_is_today_in_utc(self):
        import datetime as real
        belgrade = real.timezone(real.timedelta(hours=1))
        self.assertEqual(M.today(real.datetime(2026, 12, 25, 0, 30, tzinfo=belgrade)), "2026-12-24")   # local 00:30
        self.assertEqual(M.today(real.datetime(2026, 12, 25, 1, 30, tzinfo=belgrade)), "2026-12-25")
        self.assertRegex(M.today(), r"^\d{4}-\d\d-\d\d$")

if __name__ == "__main__":
    unittest.main()
