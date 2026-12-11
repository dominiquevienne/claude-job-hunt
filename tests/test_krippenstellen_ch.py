"""krippenstellen.ch (#2204): the whole list, page after page, against the total the site states."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import krippenstellen_ch as board  # noqa: E402


def job(i, **over):
    """A row as served on 2026-12-10 at 20:14:21Z (advert 72561)."""
    return dict({"link": f"https://krippenstellen.ch/de/frontend/inserate/{i}", "id": i, "date": 1796912448, "kategorie": 1, "kanton": 27,
                 "nr": f"26{i}", "kantonkrippe": "kiana Kita Wülflingen, Zürich Region", "funktion": "Gruppenleitung 80 - 100% (w/m)", "logo": "",
                 "function": "Gruppenleitung 80 - 100% (w/m)", "name": "kiana &amp; co Wülflingen", "ort": "Winterthur Wülflingen",
                 "description": "80% - 100%", "beginn": "01. Februar 2027"}, **over)


def answer(rows):
    return json.dumps({"searchId": "1", "took_seconds": 0.01, "results": rows})


def lst(*pages, total=None, count=None, **over):
    pages = list(pages) + [[]]
    total = sum(len(p) for p in pages if isinstance(p, list)) if total is None else total
    sent = []

    def get(url):
        sent.append(url)
        if url == board.COUNT:
            return count if count is not None else (200, answer({"total": total, "kategory": [], "kanton": []}))
        got = pages[int(url.rpartition("page=")[2])]
        return got if isinstance(got, tuple) else (200, answer(got))

    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            board.cmd_list(argparse.Namespace(**dict({"canton": None, "limit": None}, **over)), get=get)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


class TheWholeListAgainstTheStatedTotal(unittest.TestCase):

    def test_the_served_row_reads(self):
        code, rows, err, _s = lst([job(72561)])
        self.assertEqual(code, 0, err)
        r = {k: v for k, v in rows[0].items() if v not in (None, [], False)}
        self.assertEqual(r, {"source": "krippenstellen_ch", "country": "CH", "ledger_id": "krippenstellen_ch:72561", "id": "72561",
                             "url": "https://krippenstellen.ch/de/frontend/inserate/72561", "title": "Gruppenleitung 80 - 100% (w/m)",
                             "employer": "kiana & co Wülflingen", "place": "Winterthur Wülflingen", "region": "Zürich", "posted": "2026-12-10",
                             "hours": "80% - 100%", "field": "Pädagogisches Fachpersonal", "start": "01. Februar 2027"})

    def test_the_walk_ends_at_the_empty_page_and_a_repeat_leaves_once(self):
        code, rows, err, sent = lst([job(3), job(2)], [job(2), job(1)], total=3)
        self.assertEqual((code, [r["id"] for r in rows], len(sent)), (0, ["3", "2", "1"], 4), err)
        self.assertIn("**3 emitted** from 3 distinct advert(s) read over 3 page(s); the site states 3. ", err)
        self.assertIn("1 repeat(s)", err)

    def test_training_places_are_marked_and_counted_and_a_box_number_is_not_an_employer(self):
        _c, rows, err, _s = lst([job(1, kategorie=4), job(2, kategorie=5), job(3), job(4, funktion="Lernende begleiten statt nebenbei betreuen"), job(5, name="Chiffre-Inserat")])
        self.assertEqual([r["training"] for r in rows], [True, True, False, False, False])
        self.assertIsNone(rows[4]["employer"])
        self.assertIn("2 apprenticeship(s), internship(s) or student place(s)", err)
        self.assertIn("1 under a box number", err)

    def test_a_period_is_not_a_telephone_and_a_telephone_is_struck(self):
        _c, rows, _e, _s = lst([job(1, beginn="1.2.2027-31.7.2027"), job(2, beginn="sofort, 044 555 00 00")])      # SYNTHETIC
        self.assertEqual([(r["start"], r["withheld_fields"], r["contacts_withheld"]) for r in rows],
                         [("1.2.2027 – 31.7.2027", [], False), ("sofort, [telephone withheld]", ["telephone"], True)])

    def test_one_canton_joins_the_two_halves_of_zurich(self):
        code, rows, err, _s = lst([job(1, kanton=26), job(2, kanton=27), job(3, kanton=6)], canton="zuerich")
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["1", "2"]), err)
        self.assertIn("1 in another canton than zuerich", err)
        code, rows, err, sent = lst([job(1)], canton="Zurigo")
        self.assertEqual((code, rows, sent), (2, [], []))

    def test_a_list_not_read_is_never_an_empty_board(self):
        for bad in ((200, "<html></html>"), (500, ""), (403, ""), (200, "[]"), (200, answer({"total": 5})), []):
            code, rows, err, _s = lst(bad, total=5)
            self.assertEqual((code, rows), (6, []), err)
            self.assertIn("not an empty board", err)
        self.assertEqual(lst([], total=0)[:2], (0, []))
        self.assertEqual(lst([], count=(500, ""))[0], 6)

    def test_a_page_a_row_or_a_total_not_read_is_a_partial_run(self):
        code, rows, err, _s = lst([job(2)], (500, ""), total=2)
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("HTTP 500", err)
        self.assertEqual(lst([job(2)], (500, ""), total=1)[0], 6)          # the total agrees, the page was still not read
        for bad in (job(2, funktion=""), job(2, date=None), job(2, link="https://example.org/2"), job(2, id=None), None):
            code, rows, err, _s = lst([job(1), bad])
            self.assertEqual((code, len(rows)), (6, 1), err)
            self.assertIn("1 row(s) not read", err)
        code, rows, err, _s = lst([job(1)], total=4)
        self.assertEqual(code, 6)
        self.assertIn("the site states 4, 3 more than read", err)
        code, rows, err, _s = lst([job(1)], count=(500, ""))
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("this run has no witness", err)

    def test_a_limit_is_printed_as_a_stop(self):
        code, rows, err, sent = lst([job(1), job(2)], [job(3)], limit=1)
        self.assertEqual((code, len(rows), len(sent)), (0, 1, 2), err)
        self.assertIn("Stopped by --limit 1", err)


if __name__ == "__main__":
    unittest.main()
