"""Province Sud of New Caledonia (#2640): one answer holds every notice; a notice is open until its closing day."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import province_sud_nc as board  # noqa: E402

TODAY = datetime.date(2026, 12, 21)
I = "8a81868f9c31963c019d21e209633202"


def uid(i):
    return f"{i:032x}"


def avp(ident=I, title="Travailleur Social au sein de la maison de l'enfance de Bourail",
        closes="2027-01-15T00:00:00+1100", posted="2026-04-24T00:00:00+1100", statut="PUBLICATION", **kw):
    """One notice as the endpoint writes it (2026-12-21)."""
    a = {"class": "avp.Avp", "id": ident, "instanceLabel": "2026-0111" + str(title), "intitulePoste": title,
         "idPs": "2026-0111", "idDrh": "3134-26-0648/SR", "siteLabel": "Bourail",
         "directionLabel": "Service de la protection de l'enfance", "serviceLabel": "Maison de l’Enfance de Bourail",
         "cadreLabel": "Cadre des personnels socio-éducatifs de la Nouvelle-Calédonie", "categorieLabel": "B",
         "datePublication": posted, "dateCloture": closes, "statut": statut, "sectionLabel": None,
         "createUser": "evelyne.pressense", "updateUser": "marine.daveluy",
         "missionsPrincipales": "Sous la responsabilité du directeur", "docPdf": {"class": "avp.AvpDocument"}}
    a.update(kw)
    return a


def answer(rows, success=True):
    return 200, json.dumps({"data": rows, "success": success, "msg": None})


def run(ans, **kw):
    sent = []

    def get(url):
        sent.append(url)
        return ans

    a = dict(query=[], limit=None)
    a.update(kw)
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
        except SystemExit as e:
            code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), sent


class TheRow(unittest.TestCase):

    def test_a_full_notice(self):
        r = board.row_of(avp())
        self.assertEqual((r["id"], r["ledger_id"], r["country"], r["employer"], r["place"]),
                         (I, f"province_sud_nc:{I}", "NC", "Province Sud", "Bourail"))
        self.assertEqual(r["url"], f"https://www.province-sud.nc/avpweb/app/avis-vacance-de-poste/{I}")
        self.assertEqual((r["posted"], r["closes"], r["_published"]), ("2026-04-24", "2027-01-15", True))
        self.assertEqual(r["tags"], ["2026-0111", "Service de la protection de l'enfance", "Maison de l’Enfance de Bourail",
                                     "Cadre des personnels socio-éducatifs de la Nouvelle-Calédonie", "catégorie B"])

    def test_the_day_is_the_notice_s_own(self):
        self.assertEqual(board.day("2027-01-15T00:00:00+1100"), datetime.date(2027, 1, 15))
        self.assertEqual(board.day("2027-01-15T23:30:00+11:00"), datetime.date(2027, 1, 15))
        for bad in ("2027-01-15", "2027-02-30T00:00:00+1100", "2027-01-15T00:00:00+1100Z", "soon", None, 5):
            self.assertIsNone(board.day(bad), bad)

    def test_the_agents_never_leave(self):
        out = json.dumps(board.row_of(avp()), ensure_ascii=False)
        self.assertNotIn("pressense", out)
        self.assertNotIn("daveluy", out)

    def test_a_none_written_as_text_is_nothing(self):
        r = board.row_of(avp(categorieLabel="None", serviceLabel=None))
        self.assertNotIn("catégorie None", r["tags"])
        self.assertNotIn("None", r["tags"])

    def test_a_notice_that_does_not_read(self):
        for bad in (avp(ident="x"), avp(ident="zz" + I), avp(ident=I + "0"), avp(ident=None), avp(title=" "),
                    avp(title=5), avp(closes=None), avp(closes="2027-01-15"), "x"):
            self.assertIsNone(board.row_of(bad), bad if isinstance(bad, str) else bad.get("id"))
        self.assertIsNone(board.row_of(avp(posted="soon"))["posted"])

    def test_the_answer(self):
        self.assertEqual(len(board.notices_of(answer([avp()])[1])), 1)
        for bad in ("", "<html>", "[]", '{"data": [], "success": false}', '{"data": "x", "success": true}',
                    '{"success": true}'):
            self.assertIsNone(board.notices_of(bad), bad)


class TheRun(unittest.TestCase):

    def test_one_request_and_the_open_notices(self):
        rows = [avp(ident=uid(1)), avp(ident=uid(2), closes="2026-12-20T00:00:00+1100"),
                avp(ident=uid(3), closes="2026-12-21T00:00:00+1100"), avp(ident=uid(4), statut="BROUILLON")]
        code, out, err, sent = run(answer(rows))
        self.assertEqual(code, 0, err)
        self.assertEqual(sent, ["https://www.province-sud.nc/avpweb/avp/Avp"])
        self.assertEqual([r["id"] for r in out], [uid(1), uid(3)])
        self.assertIn("1 closed, 1 not published", err)
        self.assertNotIn("_published", out[0])

    def test_an_unread_list_dies(self):
        for ans in ((503, ""), (200, "<html/>"), answer([], success=False), (404, answer([avp()])[1])):
            code, out, err, _ = run(ans)
            self.assertEqual((code, out), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_an_empty_list_is_the_board_s_state(self):
        code, out, err, _ = run(answer([]))
        self.assertEqual((code, out), (0, []))
        self.assertIn("0 open notice(s) emitted", err)

    def test_a_notice_that_does_not_read_is_partial_and_named(self):
        code, out, err, _ = run(answer([avp(ident=uid(1)), avp(ident="BAD-ONE")]))
        self.assertEqual((code, len(out)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("BAD-ONE", err)

    def test_a_notice_met_twice(self):
        code, out, err, _ = run(answer([avp(), avp()]))
        self.assertEqual((code, len(out)), (0, 1))
        self.assertIn("1 met twice", err)

    def test_the_query_is_matched_here(self):
        rows = [avp(ident=uid(1), title="Infirmier"), avp(ident=uid(2), title="Comptable"),
                avp(ident=uid(3), title="Agent", siteLabel="Thio"), avp(ident=uid(4), title="Agent", cadreLabel="Cadre des infirmiers")]
        code, out, err, sent = run(answer(rows), query=["infirmier"])
        self.assertEqual((code, [r["id"] for r in out], len(sent)), (0, [uid(1), uid(4)], 1))
        self.assertIn("2 not matching --query", err)
        self.assertEqual([r["id"] for r in run(answer(rows), query=["thio"])[1]], [uid(3)])
        self.assertEqual(len(run(answer(rows), query=["protection"])[1]), 4)

    def test_an_empty_query_dies_before_any_request(self):
        code, _, err, sent = run(answer([avp()]), query=["  "])
        self.assertEqual((code, sent), (2, []))
        self.assertIn("#2481", err)

    def test_the_limit(self):
        code, out, _, _ = run(answer([avp(ident=uid(i)) for i in range(5)]), limit=2)
        self.assertEqual((code, len(out)), (0, 2))


class TheGuard(unittest.TestCase):

    def test_the_reader_is_on_this_host(self):
        self.assertEqual(board.READER.host, "www.province-sud.nc")


if __name__ == "__main__":
    unittest.main()
