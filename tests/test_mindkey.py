"""mindkey.py reads one MindKey Recruiting instance's vacancy table (#2815).

Measured LIVE 2026-12-23 on Avannaata Kommunia: 9 rows, no pager, no stated count. Rows below are INVENTED in that shape.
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
    spec = importlib.util.spec_from_file_location("_t2815_mindkey", os.path.join(SCRIPTS, "mindkey.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = load()
URL = "https://mkjob.example.net/da-dk/default.aspx?VLOCATIONID="


def row(vid, title=None, start="18-12-2026", end="07-01-2027", cls="even"):
    title = f"Lærer {vid}" if title is None else title
    return (f'<tr class="{cls}"> <td class="startDateTD"><div class="startDate">{start}</div></td><td class="titleTD">'
            f'<div class="title"><A href="https://www.avannaata.gl/ledige-stillinger/stillingsopslag/?sc_lang=dk&amp;VID={vid}">'
            f'{title}</a></div><div class="text">Summary never kept<br></div></td><td class="endDateTD">'
            f'<div class="endDate">{end}</div></td><td class="applyLinkTD"></td> </tr>')


def page(*rows_):
    return 200, f'<table><tr><th></th><th>Jobtitel</th><th>Ansøgningsfrist</th></tr>{"".join(rows_)}</table>'


def run(answer, url=URL, employer="Avannaata Kommunia", cc="GL", limit=None):
    asked = []

    def get(u):
        asked.append(u)
        return answer
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            K.cmd_list(argparse.Namespace(url=url, employer=employer, country_code=cc, limit=limit), get=get)
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue(), asked, out.getvalue()


class Parts(unittest.TestCase):

    def test_the_day(self):
        self.assertEqual([K.day_of(s) for s in ("18-12-2026", " 07-01-2027 ", "18.12.2026", "")],
                         ["2026-12-18", "2027-01-07", None, None])

    def test_only_a_list_page_is_asked(self):
        for good in (URL, "https://mkjob.example.net/en-gb/default.aspx", "https://x.example/da-dk/default.aspx?VLOCATIONID=7"):
            self.assertTrue(K.is_list(good), good)
        for bad in (URL.replace("https", "http"), "https://mkjob.example.net/da-dk/vacancy.aspx?VID=1",
                    URL + "&VID=1", "https://mkjob.example.net/default.aspx", URL + "#x", ""):
            self.assertFalse(K.is_list(bad), bad)

    def test_any_other_address_never_leaves(self):
        sent = []
        ok = {"allowed": True, "reason": "stub"}
        with mock.patch.object(K, "robots_allowed", return_value=ok), \
                mock.patch.object(K._gated, "urlopen", side_effect=lambda *a, **k: sent.append(a)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as e:
                K.fetch("https://mkjob.example.net/da-dk/vacancy.aspx?VID=1")
        self.assertEqual((e.exception.code, sent), (K.EXIT_REFUSED, []))
        self.assertIn("never sent", err.getvalue())


class List(unittest.TestCase):

    def test_the_table_and_the_record(self):
        code, rows, err, asked, raw = run(page(row("181226-2"), row("021226-1", cls="odd")))
        self.assertEqual((code, [r["id"] for r in rows], asked), (0, ["181226-2", "021226-1"], [URL]), err)
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["url"], r["title"], r["employer"], r["country"], r["posted"], r["closes"]),
                         ("mindkey:www.avannaata.gl:181226-2",
                          "https://www.avannaata.gl/ledige-stillinger/stillingsopslag/?sc_lang=dk&VID=181226-2",
                          "Lærer 181226-2", "Avannaata Kommunia", "GL", "2026-12-18", "2027-01-07"))
        self.assertNotIn("never kept", raw)
        self.assertIn("2 vacancy(ies) read on mkjob.example.net; the page is the whole list and states no count", err)
        for k in K.RUN_CONTRACT["fields"]:
            self.assertTrue(r[k], k)

    def test_without_employer_or_country(self):
        _, rows, _, _, _ = run(page(row("1")), employer=None, cc=None)
        self.assertEqual((rows[0]["employer"], rows[0]["country"]), (None, None))

    def test_an_empty_table_is_zero(self):
        code, rows, _, _, _ = run(page())
        self.assertEqual((code, rows), (0, []))

    def test_a_row_that_does_not_read_is_partial_and_a_repeat_is_read_once(self):
        for bad in (row("5").replace("VID=5", "X=5"), row("6", title=" "), row("7", end="snart")):
            code, rows, err, _, _ = run(page(row("1"), row("1"), bad))
            self.assertEqual((code, [r["id"] for r in rows]), (6, ["1"]), bad[:80])
            self.assertIn("1 row(s) did not read", err)

    def test_a_changed_page_or_a_challenge_is_broken(self):
        for got, said in (((503, ""), "HTTP 503"), ((200, "<html>Just a moment</html>"), "no vacancy table")):
            code, rows, err, _, _ = run(got)
            self.assertEqual((code, rows), (2, []), said)
            self.assertIn(said, err)

    def test_the_arguments_are_shaped_before_sending(self):
        for url, cc in (("https://x.example/jobs", "GL"), (URL, "GRL"), (URL, "G1")):
            code, _, _, asked, _ = run(page(), url=url, cc=cc)
            self.assertEqual((code, asked), (7, []), (url, cc))

    def test_limit(self):
        code, rows, err, _, _ = run(page(row("1"), row("2")), limit=1)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("(1 printed under --limit)", err)


if __name__ == "__main__":
    unittest.main()
