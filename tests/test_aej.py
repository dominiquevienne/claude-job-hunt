"""aej.py reads Côte d'Ivoire's public employment agency from the server-rendered pages of its offer list (#2531).

Measured LIVE 2026-12-19: `/offres-emploi?show_all=1` carried a Laravel paginator in its
`data-page` attribute, 12 a page, `last_page: 14`, `total: 167`, and the run read 167 distinct
references. The rows below are INVENTED on that shape: no title, reference or employer is copied.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import html
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

FIRST = "https://agenceemploijeunes.ci/offres-emploi?show_all=1"


def nth(n):
    return f"{FIRST}&page={n}"


def row(n, closes="2026-12-31", contract="CDD", employer="SOCIETE EXEMPLE SA", place="ABIDJAN"):
    return {"id": f"ABJ-{900000 + n}-12-2026", "reference": f"ABJ-{900000 + n}-12-2026", "slug": f"ABJ-{900000 + n}-12-2026",
            "titre": f"AGENT EXEMPLE {n}", "entreprise": employer, "type_contrat": contract, "secteur": "SERVICES",
            "niveau_etude": "BAC", "localisation": place, "agence_regionale": "PLATEAU", "salaire": "None",
            "date_publication": "2026-12-18", "date_fin": closes, "nombre_places": "2", "source": "local"}


def page(rows, total, nxt=None):
    props = {"offres": {"current_page": 1, "data": rows, "total": total, "per_page": 12, "next_page_url": nxt}}
    data = html.escape(json.dumps({"component": "OffresEmploi", "props": props}), quote=True)
    return 200, f'<html><body><div id="app" data-page="{data}"></div></body></html>'


class Aej(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2531_aej", os.path.join(SCRIPTS, "aej.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, max_pages=None, limit=None, today="2026-12-19"):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        a = argparse.Namespace(limit=limit, max_pages=max_pages or m.MAX_PAGES)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(a, get=get, today=today)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), asked

    def test_the_cap_is_pinned(self):
        self.assertEqual(self._m().MAX_PAGES, 40)

    def test_the_walk_follows_the_next_address_the_page_writes(self):
        m = self._m()
        pages = {FIRST: page([row(i) for i in range(12)], 15, nth(2)), nth(2): page([row(i) for i in range(12, 15)], 15)}
        rc, rows, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [FIRST, nth(2)])
        self.assertEqual(len(rows), 15)
        self.assertIn("read in full", err)

    def test_a_record_carries_the_pages_own_address_and_fields(self):
        m = self._m()
        r = m.record(row(3))
        self.assertEqual((r["ledger_id"], r["id"], r["url"]),
                         ("aej:ABJ-900003-12-2026", "ABJ-900003-12-2026",
                          "https://agenceemploijeunes.ci/offres-emploi/ABJ-900003-12-2026"))
        self.assertEqual((r["title"], r["employer"], r["contract"], r["place"], r["agency"], r["positions"],
                          r["posted"], r["closes"], r["country"], r["traineeship"]),
                         ("AGENT EXEMPLE 3", "SOCIETE EXEMPLE SA", "CDD", "ABIDJAN", "PLATEAU", 2,
                          "2026-12-18", "2026-12-31", "CI", False))
        self.assertNotIn("salaire", json.dumps(r))

    def test_the_sites_none_text_and_its_confidential_employer_are_no_value(self):
        m = self._m()
        r = m.record(row(1, employer="Entreprise confidentielle", place="None"))
        self.assertIsNone(r["employer"])
        self.assertIsNone(r["place"])
        self.assertTrue(m.record(row(1, contract="STAGE DE QUALIFICATION"))["traineeship"])
        self.assertIsNone(m.number("None"))

    def test_a_past_last_day_is_counted_apart_and_today_is_kept(self):
        m = self._m()
        pages = {FIRST: page([row(1, closes="2026-12-18"), row(2, closes="2026-12-19"), row(3)], 3)}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in rows], ["ABJ-900002-12-2026", "ABJ-900003-12-2026"])
        self.assertIn("1 past their last day (2026-12-19, UTC)", err)

    def test_a_row_with_no_last_day_is_emitted_and_counted(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {FIRST: page([row(1, closes="None")], 1)})
        self.assertIsNone(rc, err)
        self.assertIsNone(rows[0]["closes"])
        self.assertIn("1 with no last day", err)

    def test_a_first_page_without_the_list_is_broken(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {FIRST: (200, "<html><body>maintenance</body></html>")})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(rows, [])

    def test_a_later_page_that_fails_is_partial_and_keeps_what_was_read(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {FIRST: page([row(i) for i in range(12)], 20, nth(2)), nth(2): (500, "")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 12)
        self.assertIn("8 fewer read", err)

    def test_the_cap_with_a_next_page_still_written_is_partial(self):
        m = self._m()
        pages = {FIRST: page([row(i) for i in range(12)], 36, nth(2)),
                 nth(2): page([row(i) for i in range(12, 24)], 36, nth(3))}
        rc, rows, err, asked = self._run(m, pages, max_pages=2)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual((len(rows), asked), (24, [FIRST, nth(2)]))
        self.assertIn("--max-pages 2", err)

    def test_a_next_address_outside_the_list_is_not_followed(self):
        m = self._m()
        pages = {FIRST: page([row(1)], 2, "https://agenceemploijeunes.ci/backend/offres?page=2")}
        rc, rows, err, asked = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(asked, [FIRST])
        self.assertIn("not followed", err)

    def test_a_repeat_is_not_emitted_twice(self):
        m = self._m()
        pages = {FIRST: page([row(i) for i in range(12)], 13, nth(2)), nth(2): page([row(11), row(12)], 13)}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(len(rows), 13)
        self.assertIn("1 repeat(s)", err)

    def test_a_stated_zero_is_said(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {FIRST: page([], 0)})
        self.assertIsNone(rc, err)
        self.assertEqual(rows, [])
        self.assertIn("`total` is 0", err)

    def test_only_the_list_is_ever_sent(self):
        m = self._m()
        self.assertTrue(m.is_list_page(FIRST))
        self.assertTrue(m.is_list_page(nth(14)))
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://agenceemploijeunes.ci/offres-emploi/ABJ-900001-12-2026",
                    "https://agenceemploijeunes.ci/offres-emploi?show_all=1&page=2&search=x",
                    "https://agenceemploijeunes.ci/offres-emploi?page=2",
                    "http://agenceemploijeunes.ci/offres-emploi?show_all=1",
                    "https://h.example/offres-emploi?show_all=1"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(FIRST)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
