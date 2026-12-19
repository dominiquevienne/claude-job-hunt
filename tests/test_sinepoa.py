"""sinepoa.py reads the Sine Municipal de Porto Alegre's weekly sheet (#2483, found for #1833).

Measured LIVE 2026-12-19: the tag page `/taxonomy/term/11489` lists the notices; the weekly one
links `VAGAS 11_20 DEZ 2026.pdf` and the same week's disabilities list; the sheet is a column of
occupations and a column of counts, 84 rows and 1 064 posts, equal to its closing line; a long
occupation wraps onto a line about 10 points lower with no count. The fixtures are INVENTED on
that shape (positioned runs, as `sinebh.runs_by_page` returns them): no sheet is copied.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
B = "https://prefeitura.poa.br"
FAIR = f"{B}/smidh/noticias/mutirao-para-pessoas-com-deficiencia-oferece-125-vagas-nesta-sexta"
WEEK = f"{B}/smidh/noticias/sine-municipal-inicia-semana-com-cerca-de-11-mil-vagas-de-emprego"
FILES = "/sites/default/files/usu_doc/noticias/2026/12/11/"
SHEET = f"{B}{FILES}VAGAS%2011_20%20DEZ%202026.pdf"
PCD = f"{B}{FILES}VAGAS%2011_20%20DEZ%202026_PESSOAS%20COM%20DEFICI%C3%8ANCIA.pdf"

TAG = (f'<a href="/smidh/noticias/mutirao-para-pessoas-com-deficiencia-oferece-125-vagas-nesta-sexta">F</a>'
       f'<a href="/smidh/noticias/sine-municipal-inicia-semana-com-cerca-de-11-mil-vagas-de-emprego">W</a>'
       f'<a href="/smidh/noticias/sine-municipal-inicia-semana-com-cerca-de-11-mil-vagas-de-emprego">W again</a>'
       f'<a href="/smidh/noticias/feira-do-livro">not about vacancies</a>')
FAIR_PAGE = f'<a href="{B}{FILES}VAGAS%20MUTIRAO%20PCD.pdf">fair</a>'
WEEK_PAGE = (f'<a href="{B}{FILES}VAGAS%2011_20%20DEZ%202026_PESSOAS%20COM%20DEFICI%C3%8ANCIA.pdf">PcD</a>'
             f'<a href="{B}{FILES}VAGAS%2011_20%20DEZ%202026.pdf">week</a>')


def run(y, occ, n):
    return [(y, 15.1, occ, len(occ) * 4.0), (y, 252.2, n, len(n) * 4.5)]


def sheet(total="17", extra=()):
    p1 = run(574.8, "Advogado", "1") + run(557.4, "Ajudante de açougueiro (comércio)", "9")
    p1 += run(301.5, "Auxiliar de mecânico diesel (exceto de veículos", "2") + [(291.3, 15.1, "automotores)", 50.0)]
    p1 += run(275.3, "Auxiliar de segurança", "5")
    p2 = list(extra) + [(504.8, 245.6, total, 18.0)]
    return [p1, p2]


def pcd_sheet(total="27"):
    return [run(500.0, "Vigia", "25") + run(480.0, "Técnico de enfermagem", "2") + [(450.0, 245.6, total, 12.0)]]


class SinePoa(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2483_sinepoa", os.path.join(SCRIPTS, "sinepoa.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, today="2026-12-19", tag=TAG, week=WEEK_PAGE, pcd=None):
        asked = []
        pages_by_url = {m.TAG: tag, FAIR: FAIR_PAGE, WEEK: week}
        pcd = pcd if pcd is not None else pcd_sheet()

        def get(url, binary=False):
            asked.append(url)
            if binary:
                return 200, url.encode()
            return (200, pages_by_url[url]) if url in pages_by_url else (404, "")
        m._sheet = argparse.Namespace(runs_by_page=lambda raw: pcd if raw == PCD.encode() else pages)
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_the_chain_is_followed_and_the_rows_are_checked_against_the_total(self):
        m = self._m()
        rc, recs, err, asked = self._run(m, sheet())
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [m.TAG, FAIR, WEEK, SHEET, PCD])
        self.assertEqual([(r["title"], r["posts"]) for r in recs if r["reserved_for"] is None], [
            ("Advogado", 1), ("Ajudante de açougueiro (comércio)", 9),
            ("Auxiliar de mecânico diesel (exceto de veículos automotores)", 2), ("Auxiliar de segurança", 5)])
        self.assertIn("17 post(s) read against 17 stated, 0 stray", err)

    def test_a_row_says_what_it_does_not_carry(self):
        m = self._m()
        _, recs, _, _ = self._run(m, sheet())
        self.assertEqual({(r["location"], r["salary"], r["employer"], r["url"], r["open_by"], r["service"])
                          for r in recs if r["reserved_for"] is None},
                         {(None, None, None, SHEET, "weekly-sheet", "Sine Municipal de Porto Alegre")})
        self.assertEqual(recs[0]["window"], {"from": "2026-12-11", "to": "2026-12-20"})
        self.assertNotIn("closes", recs[0])

    def test_a_sum_that_misses_the_total_makes_the_run_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, sheet(total="18"))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("17 post(s) read against 18 stated", err)
        rc, _, _, _ = self._run(m, [sheet()[0]])           # no closing line at all
        self.assertEqual(rc, m.EXIT_PARTIAL)

    def test_a_line_with_no_count_and_no_row_above_is_stray_and_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, sheet(extra=[(560.0, 15.1, "Informações", 40.0)]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 stray line(s)", err)
        self.assertFalse(any("Informações" in r["title"] for r in recs))

    def test_a_closed_window_emits_nothing_and_a_week_past_it_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, sheet(), today="2026-12-20")
        self.assertEqual((rc, len(recs)), (None, 6))
        rc, recs, err, _ = self._run(m, sheet(), today="2026-12-21")
        self.assertEqual((rc, recs), (None, []))
        self.assertIn("window ended 2026-12-20, before today (2026-12-21)", err)
        rc, recs, _, _ = self._run(m, sheet(), today="2026-12-28")
        self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []))

    def test_the_window_is_read_from_the_file_name_and_straddles_months_and_years(self):
        m = self._m()
        self.assertEqual(m.window("VAGAS 11_20 DEZ 2026"), ("2026-12-11", "2026-12-20"))
        self.assertEqual(m.window("VAGAS%2028%20NOV_05%20DEZ%202026"), ("2026-11-28", "2026-12-05"))
        self.assertEqual(m.window("VAGAS 28 DEZ_05 JAN 2027"), ("2026-12-28", "2027-01-05"))
        self.assertIsNone(m.window("VAGAS MUTIRAO PCD"))
        self.assertIsNone(m.window("VAGAS 31_20 XYZ 2026"))

    def test_no_notice_linking_a_week_is_partial_not_empty(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, sheet(), week=FAIR_PAGE)
        self.assertEqual((rc, recs), (m.EXIT_PARTIAL, []))
        self.assertIn("links a week's sheet", err)
        rc, _, err, _ = self._run(m, sheet(), tag="<p>nothing</p>")
        self.assertEqual(rc, m.EXIT_PARTIAL)

    def test_today_is_porto_alegres_day(self):
        m = self._m()
        utc = datetime.timezone.utc
        self.assertEqual(m.local_today(datetime.datetime(2026, 12, 21, 2, 59, tzinfo=utc)), "2026-12-20")
        self.assertEqual(m.local_today(datetime.datetime(2026, 12, 21, 3, 0, tzinfo=utc)), "2026-12-21")

    def test_a_contact_in_a_row_is_withheld_and_declared(self):
        m = self._m()
        pages = sheet(total="20")
        pages[0] += run(250.0, "Vigia (51) 99876-5432", "3")
        _, recs, _, _ = self._run(m, pages)
        r = [r for r in recs if r["title"].startswith("Vigia")][0]
        self.assertEqual((r["title"], r.get("contacts_withheld")), ("Vigia [telephone withheld]", True))
        self.assertFalse(any("99876" in json.dumps(x) for x in recs))

    def test_the_same_row_twice_keeps_two_ids_and_an_id_survives_the_week(self):
        m = self._m()
        pages = sheet(total="18")
        pages[0] += run(250.0, "Advogado", "1")
        _, recs, _, _ = self._run(m, pages)
        ids = [r["id"] for r in recs if r["title"] == "Advogado"]
        self.assertTrue(all(r["reserved_for"] is None for r in recs if r["title"] == "Advogado"))
        self.assertEqual(len(ids), 2)
        self.assertEqual(ids[1], ids[0] + "-2")
        _, again, _, _ = self._run(m, sheet())
        self.assertEqual(again[0]["id"], ids[0])

    def test_the_disabilities_list_is_read_marked_and_checked_against_its_own_total(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, sheet())
        self.assertIsNone(rc, err)
        pcd = [r for r in recs if r["reserved_for"] == "people with disabilities"]
        self.assertEqual([(r["title"], r["posts"], r["url"]) for r in pcd],
                         [("Vigia", 25, PCD), ("Técnico de enfermagem", 2, PCD)])
        self.assertEqual({(r["location"], r["salary"], r["employer"]) for r in pcd}, {(None, None, None)})
        self.assertIn("the disabilities list " + PCD + ": 2 row(s), 27 post(s) read against 27 stated", err)
        rc, _, err, _ = self._run(m, sheet(), pcd=pcd_sheet(total="28"))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("27 post(s) read against 28 stated", err)

    def test_the_same_occupation_on_both_lists_keeps_two_ids(self):
        m = self._m()
        pages = sheet(total="20")
        pages[0] += run(250.0, "Vigia", "3")
        _, recs, _, _ = self._run(m, pages)
        vigia = [r for r in recs if r["title"] == "Vigia"]
        self.assertEqual(sorted(str(r["reserved_for"]) for r in vigia), ["None", "people with disabilities"])
        self.assertEqual(len({r["id"] for r in vigia}), 2)

    def test_a_week_without_a_disabilities_list_is_said_not_failed(self):
        m = self._m()
        week = f'<a href="{B}{FILES}VAGAS%2011_20%20DEZ%202026.pdf">week</a>'
        rc, recs, err, asked = self._run(m, sheet(), week=week)
        self.assertIsNone(rc, err)
        self.assertNotIn(PCD, asked)
        self.assertEqual(len(recs), 4)
        self.assertIn("no disabilities list for this window", err)

    def test_a_disabilities_list_of_another_window_is_not_taken(self):
        m = self._m()
        week = (f'<a href="{B}{FILES}VAGAS%2001_10%20DEZ%202026_PESSOAS%20COM%20DEFICI%C3%8ANCIA.pdf">old</a>'
                f'<a href="{B}{FILES}VAGAS%2011_20%20DEZ%202026.pdf">week</a>')
        rc, recs, err, asked = self._run(m, sheet(), week=week)
        self.assertIsNone(rc, err)
        self.assertEqual(asked[-1], SHEET)
        self.assertTrue(all(r["reserved_for"] is None for r in recs))


if __name__ == "__main__":
    unittest.main()
