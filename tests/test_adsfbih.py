"""adsfbih.py reads the open civil-service competitions of the Federation of BiH from eKonkurs (#2708).

Measured LIVE 2026-12-22: the home page's DataTables source `POST /BS/Home/LoadDataKonkursi`,
10 rows a page, answered `recordsTotal` 40 for `otvoren=true`; a POST without the column
descriptors answered `{"success": false, "greska": "Greška!"}`. Rows below are INVENTED in that shape.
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
import urllib.parse
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://ekonkurs.adsfbih.gov.ba/BS/Home/LoadDataKonkursi"
WINTER = "/Date(1799190000000)/"     # 2027-01-05 23:00Z = 2027-01-06 in Sarajevo
SUMMER = "/Date(1782424800000)/"     # 2026-06-25 22:00Z = 2026-06-26 in Sarajevo


def row(n, title=None, organ="Grad Primjer", status="Otvoren", published="/Date(1797894000000)/", deadline=WINTER):
    return {"Id": n, "Naziv": title or f"Javni konkurs {n}", "Tip": "", "Organ": organ,
            "Datum": deadline, "DatumObjave": published, "Pozicije": None, "Status": status}


def answer(rows, total):
    return 200, json.dumps({"draw": "1", "recordsFiltered": total, "recordsTotal": total, "data": rows})


class AdsFbih(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2708_ads", os.path.join(SCRIPTS, "adsfbih.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, answers, limit=None):
        sent = []

        def send(url, form):
            sent.append((url, dict(form)))
            return answers[len(sent) - 1]
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(limit=limit), send=send)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), sent

    def test_the_walk_goes_page_by_page_to_the_stated_total(self):
        m = self._m()
        rc, rows, err, sent = self._run(m, [answer([row(i) for i in range(1, 11)], 23),
                                            answer([row(i) for i in range(11, 21)], 23),
                                            answer([row(i) for i in range(21, 24)], 23)])
        self.assertIsNone(rc, err)
        self.assertEqual(len(rows), 23)
        self.assertEqual([s[1]["start"] for s in sent], ["0", "10", "20"])
        self.assertEqual([s[1]["draw"] for s in sent], ["1", "2", "3"])
        self.assertTrue(all(s[0] == LIST for s in sent))
        self.assertIn("23 open competition(s) read of the 23 the table states", err)

    def test_the_form_is_the_pages_own_and_asks_for_open_ones(self):
        m = self._m()
        f = dict(m.fields(0))
        self.assertEqual(f["otvoren"], "true")
        self.assertEqual(f["length"], "10")
        self.assertEqual((f["order[0][column]"], f["order[0][dir]"]), ("4", "desc"))
        self.assertEqual((f["columns[3][data]"], f["columns[4][data]"], f["columns[4][name]"]),
                         ("DatumObjave", "Datum", "Datum"))
        self.assertEqual(f["columns[0][data]"], "")
        self.assertEqual(f["zavrsen"], "")
        self.assertEqual(len([k for k in f if k.startswith("columns[")]), 30)
        self.assertNotIn("columns[5][data]", f)

    def test_a_record_carries_the_rows_fields(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, [answer([row(9181, title="JAVNI  KONKURS\n za Zenicu", organ=" Grad Zenica ")], 1)])
        self.assertEqual(rows, [{"source": "adsfbih", "country": "BA", "ledger_id": "adsfbih:9181", "id": "9181",
                                 "url": "https://ekonkurs.adsfbih.gov.ba/BS/Home/Konkurs/9181",
                                 "title": "JAVNI KONKURS za Zenicu", "employer": "Grad Zenica",
                                 "posted": "2026-12-22", "closes": "2027-01-06"}])

    def test_a_sarajevo_midnight_is_its_own_day_in_both_seasons(self):
        m = self._m()
        self.assertEqual(m.day(WINTER), "2027-01-06")
        self.assertEqual(m.day(SUMMER), "2026-06-26")
        for raw in (None, "", "2027-01-06", "/Date(x)/", 1799190000000, " /Date(1799190000000)/ x"):
            self.assertIsNone(m.day(raw), raw)

    def test_a_row_without_a_deadline_keeps_none(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, [answer([row(1, deadline=None)], 1)])
        self.assertIsNone(rc, err)
        self.assertIsNone(rows[0]["closes"])
        self.assertIsNone(m.text("   "))
        self.assertIsNone(m.text(None))

    def test_a_row_that_is_not_open_is_set_aside_and_said(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, [answer([row(1), row(2, status="Završen"), "x"], 3)])
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in rows], ["1"])
        self.assertIn("1 row(s) not «Otvoren» were set aside", err)

    def test_a_row_without_id_or_title_is_skipped_and_a_repeat_read_once(self):
        m = self._m()
        bad = [row(None), row(True), row("7"), row(8, title="  ")]
        rc, rows, err, _ = self._run(m, [answer(bad + [row(1), row(1), row(2)], 7)])
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in rows], ["1", "2"])

    def test_limit_prints_fewer_and_says_so(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, [answer([row(1), row(2), row(3)], 3)], limit=1)
        self.assertEqual(len(rows), 1)
        self.assertIn("(1 printed under --limit)", err)

    def test_a_short_walk_is_partial(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, [answer([row(i) for i in range(1, 11)], 25), answer([], 25)])
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 10)
        self.assertIn("stopped at row 10 of 25", err)

    def test_the_walk_has_a_ceiling(self):
        m = self._m()
        m.MAX_PAGES = 2
        rc, rows, err, sent = self._run(m, [answer([row(i) for i in range(1, 11)], 99),
                                            answer([row(i) for i in range(11, 21)], 99)])
        self.assertEqual(len(sent), 2)
        self.assertEqual(rc, m.EXIT_PARTIAL)

    def test_a_refused_or_foreign_answer_stops_the_run(self):
        m = self._m()
        self.assertEqual(self._run(m, [(503, "")])[0], m.EXIT_BROKEN)
        for body in ('{"success": false, "greska": "Greška!", "id": ""}', "<html></html>",
                     '{"data": "x", "recordsTotal": 3}', '{"data": [], "recordsTotal": "3"}', "[]"):
            rc, _rows, err, _ = self._run(m, [(200, body)])
            self.assertEqual(rc, m.EXIT_BROKEN, body)
            self.assertIn("not the table's answer", err)
        rc, rows, err, _ = self._run(m, [(429, answer([row(1)], 1)[1])])
        self.assertEqual((rc, rows), (m.EXIT_BROKEN, []))
        self.assertIn("HTTP 429", err)

    def test_a_stated_total_with_no_row_read_is_broken_and_a_stated_zero_is_not(self):
        m = self._m()
        rc, _rows, err, _ = self._run(m, [answer([{"Id": 1}], 1)])
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertIn("states 1 and no competition was read", err)
        rc, rows, err, _ = self._run(m, [answer([], 0)])
        self.assertIsNone(rc, err)
        self.assertEqual(rows, [])

    def test_only_the_table_is_ever_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://ekonkurs.adsfbih.gov.ba/BS/Home/Konkurs/9181",
                    "https://ekonkurs.adsfbih.gov.ba/BS/Home/Search",
                    "https://ekonkurs.adsfbih.gov.ba/BS/Account/Login",
                    "https://www.adsfbih.gov.ba/BS/Home/LoadDataKonkursi"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.post(url, m.fields(0))
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_the_rules_are_asked_first_and_the_post_carries_the_form_and_no_token(self):
        m = self._m()
        asked, sent = [], []
        m.robots_allowed = lambda host, path: asked.append((host, path)) or {"allowed": True, "reason": ""}
        m._PACE.wait = lambda: None

        class R:
            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def getcode(self):
                return 200

            def read(self):
                return b"{}"
        m.decode_body = lambda raw, headers: (raw.decode(), "utf-8")
        with mock.patch.object(m._gated, "urlopen", lambda req, timeout=None: sent.append(req) or R()):
            m.post(LIST, m.fields(20))
        self.assertEqual(asked, [("ekonkurs.adsfbih.gov.ba", "/BS/Home/LoadDataKonkursi")])
        (req,) = sent
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.get_header("X-requested-with"), "XMLHttpRequest")   # as the page's own call
        form = dict(urllib.parse.parse_qsl(req.data.decode(), keep_blank_values=True))
        self.assertEqual((form["start"], form["otvoren"]), ("20", "true"))
        self.assertFalse(any("csrf" in k.lower() or "token" in k.lower() for k in list(form) + list(req.headers)))
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.post(LIST, m.fields(0))
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)
        m.robots_allowed = lambda host, path: {"allowed": None, "reason": "unread"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.post(LIST, m.fields(0))
        self.assertEqual(e.exception.code, m.EXIT_UNKNOWN)


if __name__ == "__main__":
    unittest.main()
