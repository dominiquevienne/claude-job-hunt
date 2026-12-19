"""cszhr.py reads Croatia's civil-service competitions through the list call its own page sends (#2251, Q60).

Measured LIVE 2026-12-19: the page's GET to `…/ObjavljeniNatjecajiList/RecordsAndTotalCount`
answered `TotalCount: 403`, 30 rows a page, and 14 pages read 403 distinct competitions. The rows
below are INVENTED on that shape: no post, body or number is copied.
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
import urllib.parse

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

NOW = datetime.datetime(2026, 12, 19, 10, 0, tzinfo=datetime.timezone.utc)


def row(n, closes="2027-01-02", posted="/Date(1797548400000+0100)/"):
    return {"SifraNatjecaja": f"9{n:03d}/N/26/0{n:03d}", "RadnoMjestoNaziv": f"savjetnik {n}",
            "DrzavnoTijeloNaziv": "MINISTARSTVO PRIMJERA", "UstrojstvenaJedinicaNaziv": "Služba primjera",
            "MjestoRada": "Primjergrad", "ZupanijaNaziv": "Županija primjera",
            "StrucnaSprema": "Razina 7.1 HKO-a", "VrstaRadnogOdnosa": "Neodređeno", "JeVjezbenik": False,
            "TrazeniBrojIzvrsitelja": 1, "DatumObjaveNatjecaja": posted, "RokZaPrijavuISO8601": closes,
            "ID": f"id-{n}"}


class CszHr(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2251_cszhr", os.path.join(SCRIPTS, "cszhr.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, max_pages=None, limit=None):
        """`pages` maps a skip (0, 30, 60 …) to (code, data)."""
        asked = []

        def get(url):
            q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
            skip = int(q.get("skip", ["0"])[0])
            asked.append(skip)
            return pages.get(skip, (404, None))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        a = argparse.Namespace(limit=limit, max_pages=max_pages or m.MAX_PAGES)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(a, get=get, now=NOW)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), asked

    def test_the_url_carries_the_pages_own_filter_sort_and_size(self):
        m = self._m()
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(m.page_url(0)).query)
        self.assertTrue(m.page_url(0).startswith(
            "https://selekcija.gov.hr/MPUCSZ_Backend_Prod/Rest/Natjecaji/ObjavljeniNatjecajiList/RecordsAndTotalCount?"))
        self.assertEqual(json.loads(q["filters"][0]), [
            {"property": "StatusID", "operation": "Equals", "value": "8e1d813d-b815-4207-9d2c-5c4fceb146a2"},
            {"property": "VrstaNatjecajaID", "operation": "Equals", "value": "f47ac10b-58cc-4372-a567-0e02b2c3d479"}])
        self.assertEqual(q["sort"], ["VrijemeObjaveNatjecaja desc"])
        self.assertEqual(q["top"], ["30"])
        self.assertNotIn("skip", q)
        self.assertEqual(urllib.parse.parse_qs(urllib.parse.urlsplit(m.page_url(60)).query)["skip"], ["60"])

    def test_the_size_and_the_cap_are_pinned(self):
        m = self._m()
        self.assertEqual((m.PAGE_SIZE, m.MAX_PAGES), (30, 40))

    def test_a_record_is_built_as_the_page_builds_its_address(self):
        m = self._m()
        r = m.record(row(7))
        self.assertEqual(r["url"], "https://selekcija.gov.hr/natjecaji/objavljeni-natjecaji/9007-N-26-0007")
        self.assertEqual((r["ledger_id"], r["id"]), ("cszhr:9007/N/26/0007", "9007/N/26/0007"))
        self.assertEqual((r["title"], r["employer"], r["place"], r["region"]),
                         ("savjetnik 7", "MINISTARSTVO PRIMJERA", "Primjergrad", "Županija primjera"))
        self.assertEqual((r["posted"], r["closes"], r["positions"], r["trainee"], r["country"]),
                         ("2026-12-18", "2027-01-02", 1, False, "HR"))

    def test_a_dotnet_date_is_read_at_the_offset_it_carries(self):
        m = self._m()
        self.assertEqual(m.ms_date("/Date(1797548400000+0100)/"), "2026-12-18")   # 2026-12-17 23:00Z
        self.assertEqual(m.ms_date("/Date(1797548400000)/"), "2026-12-17")
        self.assertIsNone(m.ms_date("2026-12-18"))
        self.assertIsNone(m.ms_date(None))

    def test_every_page_is_walked_until_the_stated_total(self):
        m = self._m()
        pages = {0: (200, {"TotalCount": 65, "Records": [row(i) for i in range(30)]}),
                 30: (200, {"TotalCount": 65, "Records": [row(i) for i in range(30, 60)]}),
                 60: (200, {"TotalCount": 65, "Records": [row(i) for i in range(60, 65)]})}
        rc, rows, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [0, 30, 60])
        self.assertEqual(len(rows), 65)
        self.assertIn("read in full", err)

    def test_a_past_last_day_is_counted_apart_and_today_is_kept(self):
        m = self._m()
        pages = {0: (200, {"TotalCount": 3, "Records": [row(1, closes="2026-12-18"), row(2, closes="2026-12-19"),
                                                         row(3)]})}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in rows], ["9002/N/26/0002", "9003/N/26/0003"])
        self.assertIn("1 past their last day (2026-12-19, UTC+1)", err)

    def test_today_is_the_date_at_utc_plus_one(self):
        m = self._m()
        late = datetime.datetime(2026, 12, 19, 23, 30, tzinfo=datetime.timezone.utc)   # 00:30 on the 20th in Zagreb
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            m.cmd_list(argparse.Namespace(limit=None, max_pages=1),
                       get=lambda u: (200, {"TotalCount": 1, "Records": [row(1, closes="2026-12-19")]}), now=late)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("1 past their last day (2026-12-20", err.getvalue())

    def test_a_row_with_no_last_day_is_emitted_and_counted(self):
        m = self._m()
        pages = {0: (200, {"TotalCount": 1, "Records": [row(1, closes=None)]})}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertIsNone(rows[0]["closes"])
        self.assertIn("1 with no last day", err)

    def test_a_first_page_without_records_is_broken(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {0: (200, {"Message": "x"})})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(rows, [])

    def test_a_later_page_that_fails_is_partial_and_keeps_what_was_read(self):
        m = self._m()
        pages = {0: (200, {"TotalCount": 40, "Records": [row(i) for i in range(30)]}), 30: (500, None)}
        rc, rows, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 30)
        self.assertIn("10 fewer read", err)

    def test_the_cap_before_the_total_is_partial(self):
        m = self._m()
        pages = {0: (200, {"TotalCount": 90, "Records": [row(i) for i in range(30)]}),
                 30: (200, {"TotalCount": 90, "Records": [row(i) for i in range(30, 60)]})}
        rc, rows, err, asked = self._run(m, pages, max_pages=2)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual((len(rows), asked), (60, [0, 30]))
        self.assertIn("--max-pages 2", err)

    def test_a_repeat_is_not_emitted_twice(self):
        m = self._m()
        pages = {0: (200, {"TotalCount": 31, "Records": [row(i) for i in range(30)]}),
                 30: (200, {"TotalCount": 31, "Records": [row(29), row(30)]})}
        rc, rows, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(len(rows), 31)
        self.assertIn("1 repeat(s)", err)

    def test_a_stated_zero_is_said(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, {0: (200, {"TotalCount": 0, "Records": []})})
        self.assertIsNone(rc, err)
        self.assertEqual(rows, [])
        self.assertIn("`TotalCount` is 0", err)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(m.page_url(0))
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


    def test_no_other_address_is_ever_sent(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://selekcija.gov.hr/natjecaji/objavljeni-natjecaji/9007-N-26-0007",
                    "https://selekcija.gov.hr/MPUCSZ_Backend_Prod/api/UserInfo/info",
                    "https://h.example/MPUCSZ_Backend_Prod/Rest/Natjecaji/ObjavljeniNatjecajiList/RecordsAndTotalCount?top=1"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)


if __name__ == "__main__":
    unittest.main()
