"""optioncarriere.py reads Option Carrière's job list from pages saved in the user's own browser (#1107).

`fixtures/optioncarriere-list.html` is CUT from the page the owner saved on 2026-12-24 (459 795 B, md5 26ec195b…): the
meta description (the stated count), eight cards chosen for their shapes, the «Page suivante» button. SCRUBBED: the save
form of every card (its `csrf_token` and `data-cjutd`), every description, every `<img>`; no script, style, search form or
account menu was copied. `test_the_fixture_carries_nothing_personal` holds it.
"""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
FIXTURE = os.path.join(HERE, "fixtures", "optioncarriere-list.html")
AT = dt.datetime(2026, 12, 24, 11, 5, tzinfo=dt.timezone.utc)


def load():
    spec = importlib.util.spec_from_file_location("_t1107_oc", os.path.join(SCRIPTS, "optioncarriere.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = load()
PAGE = open(FIXTURE, encoding="utf-8").read()


def run(files, read_at="2026-12-24T11:05Z"):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            M.cmd_list(argparse.Namespace(from_files=files, read_at=read_at))
        except SystemExit as e:
            code = e.code
    return code, [json.loads(x) for x in out.getvalue().splitlines() if x.strip()], err.getvalue()


def one(test, body):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(body)
    test.addCleanup(os.unlink, f.name)
    return f.name


class TheFixture(unittest.TestCase):

    def test_the_fixture_carries_nothing_personal(self):
        for pat in (r"csrf", r"cjut", r"token", r"<form", r"<input", r"<script", r"<img", r"@", r"login", r"session",
                    r"\+33", r"\b0[1-9]( ?\d{2}){4}\b", r"user", r"ta_source", r"utm_"):
            self.assertIsNone(re.search(pat, PAGE, re.I), pat)
        self.assertEqual(set(re.findall(r'<div class="desc">([^<]*)</div>', PAGE)), {"[removed]"})


class TheRoute(unittest.TestCase):

    def test_without_saved_pages_nothing_is_sent_and_the_route_is_named(self):
        code, rows, err = run(None)
        self.assertEqual((code, rows), (9, []))
        for said in ("NOT READ", "BROWSER ROUTE: open https://www.optioncarriere.com/emploi", "nothing is clicked",
                     "NOT an empty board", "reads one page unless they page on"):
            self.assertIn(said, err)
        src = open(os.path.join(SCRIPTS, "optioncarriere.py"), encoding="utf-8").read()
        for client in ("urllib", "_gated", "http.client", "requests", "socket"):
            self.assertNotIn(client, src)                  # no request can leave this script


class TheCards(unittest.TestCase):

    def test_the_saved_page_reads_against_its_count(self):
        code, rows, err = run([FIXTURE])
        self.assertEqual(code, 0, err)
        self.assertEqual((len(rows), len({r["id"] for r in rows})), (8, 8))
        self.assertIn("8 job(s) read from 1 saved page(s), against 378396 stated by the page", err)
        for r in rows:
            for k in M.RUN_CONTRACT["fields"]:
                self.assertTrue(r[k], (k, r["id"]))
            self.assertEqual(r["url"], "https://www.optioncarriere.com/jobad/" + r["id"])
            self.assertEqual(r["ledger_id"], "optioncarriere:" + r["id"])

    def test_the_fields_and_nothing_personal_leaves(self):
        _, rows, _ = run([FIXTURE])
        first = rows[0]
        self.assertEqual((first["title"], first["employer"], first["place"], first["city"], first["salary"]),
                         ("Technicien Support Informatique (h/f)", "LHH", "Pithiviers, Loiret", "Pithiviers",
                          "27 600-31 550 €/an"))
        self.assertEqual((first["posted_ago"], first["posted_at"], first["posted_precision"], first["easy_apply"]),
                         ("Il y a 2 heures", "2026-12-24T09:00Z", "hour", False))
        self.assertTrue(any(r["easy_apply"] for r in rows))
        self.assertTrue(any(r["salary"] is None for r in rows))
        self.assertEqual(sum(1 for r in rows if r["posted_precision"] == "day"), 3)
        blob = json.dumps(rows, ensure_ascii=False)
        for leak in ("[removed]", "Sauvegarder", "desc"):
            self.assertNotIn(leak, blob)

    def test_relative_dates_keep_their_precision(self):
        P = M.posted
        self.assertEqual(P("Aujourd'hui", AT), ("2026-12-24", "day"))
        self.assertEqual(P("Hier", AT), ("2026-12-23", "day"))
        self.assertEqual(P("Il y a 2 heures", AT), ("2026-12-24T09:00Z", "hour"))
        self.assertEqual(P("Il y a 1 heure", AT), ("2026-12-24T10:00Z", "hour"))
        self.assertEqual(P("Il y a 30 minutes", AT), ("2026-12-24T10:00Z", "hour"))
        self.assertEqual(P("Il y a 1 jour", AT), ("2026-12-23", "day"))
        self.assertEqual(P("Il y a 20 jours", AT), ("2026-12-04", "day"))
        self.assertEqual(P("Il y a 2 semaines", AT), ("2026-12-10", "week"))
        self.assertEqual(P("Il y a 13 mois", AT), ("2025-11", "month"))
        self.assertEqual(P("Il y a 12 mois", AT), ("2025-12", "month"))
        for unknown in ("", "Nouveau", "Il y a plus de 30 jours", "Il y a 1000 jours", "il y a 2 heures"):
            self.assertEqual(P(unknown, AT), (None, None), unknown)

    def test_read_at_is_parsed_or_refused(self):
        self.assertEqual(M.read_at_of("2026-12-24T11:05Z"), AT)
        now = dt.datetime.now(dt.timezone.utc)
        self.assertLess(abs((M.read_at_of(None) - now).total_seconds()), 60)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            M.read_at_of("24.12.2026")
        self.assertEqual(e.exception.code, 2)


class Broken(unittest.TestCase):

    def test_a_card_whose_link_is_elsewhere_or_another_advert_does_not_count(self):
        m = M.CARD.search(PAGE)
        ident = m.group(1)
        url = "https://www.optioncarriere.com/jobad/" + ident
        for bad in ("https://evil.example/jobad/" + ident, "http://www.optioncarriere.com/jobad/" + ident,
                    url + "?ta_source=x", "https://www.optioncarriere.com/jobad/fr0000000000000000"):
            body = PAGE.replace('<a href="%s"' % url, '<a href="%s"' % bad, 1)
            self.assertNotEqual(body, PAGE)
            code, rows, err = run([one(self, body)])
            self.assertEqual(code, 6, bad)
            self.assertIn("1 card(s) did not read", err)
            self.assertNotIn(ident, [r["id"] for r in rows])

    def test_a_card_without_employer_or_place_does_not_count(self):
        for pat in (r'<p class="company">.*?</p>', r'<ul class="location">.*?</ul>'):
            first = M.CARD.search(PAGE).group(0)
            body = PAGE.replace(first, re.sub(pat, "", first, count=1, flags=re.S), 1)
            code, rows, err = run([one(self, body)])
            self.assertEqual((code, len(rows)), (6, 7), pat)

    def test_a_page_with_no_card_and_a_missing_file(self):
        code, rows, err = run([one(self, "<html><h1>Vérification requise</h1></html>")])
        self.assertEqual((code, rows), (6, []))
        self.assertIn("no job card", err)
        code, rows, err = run(["/nonexistent/page.html"])
        self.assertEqual((code, rows), (2, []))

    def test_two_saved_pages_dedupe_and_keep_the_first_count(self):
        later = one(self, PAGE.replace("Consultez nos 378396", "Consultez nos 999"))
        code, rows, err = run([FIXTURE, later])
        self.assertEqual((code, len(rows)), (0, 8))
        self.assertIn("from 2 saved page(s), against 378396", err)

    def test_a_page_without_a_count_says_so(self):
        code, rows, err = run([one(self, re.sub(r'<meta name="description"[^>]*>', "", PAGE))])
        self.assertEqual((code, len(rows)), (0, 8))
        self.assertIn("against no count stated", err)


if __name__ == "__main__":
    unittest.main()
