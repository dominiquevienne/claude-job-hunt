"""Regione Liguria (#2208, Q79): the list's own public request, replayed under Q60. SYNTHETIC answers
in the shape measured on 2026-12-21; no real advert, employer or contact."""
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def item(code, title="Magazziniere/a", closes="2026-12-20T15:29:44", state="03", prov="GE", **kw):
    it = {"figuraProfessionale": {"tag": title, "id": 1}, "programma": {"codice": "IDO", "id": 5},
          "descrizione": "Inviare il CV a persona@example.invalid, tel. 010 1234567",
          "codice": code, "riferimentoAzienda": "Sig.ra Inventata", "stato": "Pubblicato", "statoCod": state,
          "azienda": "Invented SRL", "tokenAzienda": "tok-az", "comune": "GENOVA", "provincia": prov,
          "soggettiRichiesti": 2, "dataScadenza": closes, "createdAt": "2026-12-01T10:00:00.1234567",
          "isLegge68": None, "isLegge68Art18": None, "token": "tok-it",
          "contattoPresaInCarico": {"nome": "Inventato", "email": "c@example.invalid"}, "id": 9}
    it.update(kw)
    return it


class LiguriaReadsItsListsOwnRequest(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2208_liguria", os.path.join(SCRIPTS, "liguria.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, total=None, fail=None, limit=None):
        calls = []

        def get(url):
            calls.append(url)
            n = int(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["pageNumber"][0])
            if fail and n == fail:
                return 503, ""
            items = pages[n - 1] if n <= len(pages) else []
            return 200, json.dumps({"pageNumber": n, "totalPages": len(pages),
                                    "totalCount": total if total is not None else sum(map(len, pages)),
                                    "items": items})
        out, err = io.StringIO(), io.StringIO()
        code = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get, today="2026-12-10")
            except SystemExit as e:
                code = e.code
        return code, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), calls

    def test_the_request_is_the_lists_own(self):
        m = self._m()
        code, recs, err, calls = self._run(m, [[item("1")]])
        self.assertIsNone(code, err)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(calls[0]).query)
        self.assertEqual({k: v[0] for k, v in q.items()},
                         {"dataByOption": "all", "idProgramma": "5", "pageNumber": "1", "pageSize": "15", "stato": "3"})
        self.assertTrue(calls[0].startswith("https://flguest.regione.liguria.it/services/api/DomandeLavoro?"))

    def test_a_record_carries_no_free_text_no_contact_and_no_token(self):
        m = self._m()
        _, recs, _, _ = self._run(m, [[item("1")]])
        r = recs[0]
        self.assertEqual((r["ledger_id"], r["title"], r["employer"], r["town"], r["province"], r["posts"],
                          r["posted"], r["closes"], r["country"], r["url"]),
                         ("liguria:1", "Magazziniere/a", "Invented SRL", "GENOVA", "GE", 2, "2026-12-01", "2026-12-20",
                          "IT", m.LIST))
        flat = json.dumps(r, ensure_ascii=False)
        for leak in ("example.invalid", "1234567", "Inventat", "tok-"):
            self.assertNotIn(leak, flat)
        self.assertGreater(r["description_chars"], 0)

    def test_closed_undated_and_unpublished_are_never_emitted(self):
        m = self._m()
        page = [item("open"), item("today", closes="2026-12-10T00:00:01"), item("past", closes="2026-12-09T23:59:59"),
                item("nodate", closes=None), item("draft", state="02")]
        code, recs, err, _ = self._run(m, [page])
        self.assertEqual([r["id"] for r in recs], ["open", "today"])
        self.assertIn("1 past their closing date, 1 without one, 1 not «Pubblicato»", err)

    def test_traineeships_protected_categories_and_abroad_are_kept_and_counted(self):
        m = self._m()
        page = [item("t", title="TIROCINANTE OPERATORE"), item("t2", title=" tirocinio estivo"),
                item("x", title="Addetto tirocini"),
                item("l", isLegge68=True), item("a", isLegge68Art18=True), item("e", prov="EX")]
        code, recs, err, _ = self._run(m, [page])
        by = {r["id"]: r for r in recs}
        self.assertEqual(len(recs), 6)
        self.assertEqual([k for k, r in by.items() if r["traineeship"]], ["t", "t2"], "a title that OPENS on «Tirocin»")
        self.assertEqual((by["l"]["protected_category"], by["a"]["protected_category"], by["t"]["protected_category"]),
                         ("L.68/99", "L.68/99 art.18", None))
        self.assertIsNone(by["e"]["country"], "«EX» is a post abroad")
        self.assertIn("2 traineeship(s), 2 for Law 68/99 categories, 1 abroad", err)

    def test_every_page_is_read_and_look_alikes_kept_apart_by_code(self):
        m = self._m()
        pages = [[item("a"), item("b")], [item("c"), item("b")], [item("d")]]
        code, recs, err, calls = self._run(m, pages, total=4)
        self.assertIsNone(code, err)
        self.assertEqual([r["id"] for r in recs], ["a", "b", "c", "d"])
        self.assertEqual(len(calls), 3)
        twins = [item("p", title="Cameriere/a"), item("q", title="Cameriere/a")]
        _, recs, _, _ = self._run(m, [twins])
        self.assertEqual(len(recs), 2, "same title, same place, two codes: two adverts")

    def test_a_count_short_of_the_stated_total_is_partial(self):
        m = self._m()
        code, recs, err, _ = self._run(m, [[item("a"), item("b")]], total=5)
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertIn("3 of the 5 stated were not seen", err)

    def test_a_failing_later_page_is_partial_and_a_failing_first_page_stops(self):
        m = self._m()
        code, recs, err, _ = self._run(m, [[item("a")], [item("b")], [item("c")]], fail=2)
        self.assertEqual(code, m.EXIT_PARTIAL)
        self.assertIn("2 page(s) the answer names were not read", err)
        code, recs, err, _ = self._run(m, [[item("a")]], fail=1)
        self.assertEqual(code, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_an_answer_of_another_shape_is_a_misreading(self):
        m = self._m()
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as c:
            m.cmd_jobs(argparse.Namespace(limit=None), lambda u: (200, '{"data": []}'), today="2026-12-10")
        self.assertEqual(c.exception.code, m.EXIT_PARTIAL)

    def test_only_the_lists_own_request_is_ever_sent(self):
        m = self._m()
        self.assertTrue(m._ours(m.query(1)))
        self.assertTrue(m._ours(m.query(24)))
        bad = [m.LIST, m.API, m.query(1) + "&x=1", m.query(1).replace("pageSize=15", "pageSize=500"),
               m.query(1).replace("https://", "http://"), m.query(1).replace("flguest", "www"),
               m.query(1).replace("DomandeLavoro", "DomandeLavoro/9"),
               "https://www.regione.liguria.it/note-legali.html"]
        self.assertEqual([u for u in bad if m._ours(u)], [])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            m.request(bad[0])
        self.assertIs(m.cmd_jobs.__defaults__[0], m.request, "a run sends through the address check")


if __name__ == "__main__":
    unittest.main(verbosity=2)
