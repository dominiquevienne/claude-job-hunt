"""Academic Work Switzerland (#2983): `academicwork.py --host ch`, from the bodies of 2026-12-29 -- «48 Résultats»
stated, 48 job rows in the sitemap under two paths (39 French, 9 German), each advert read from its page's own
`advert`, the consultant (`owningCm`) never emitted."""

import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
FIX = os.path.join(HERE, "fixtures")

LIST = "https://www.academicwork.ch/offres-emploi"
SITEMAP = "https://www.academicwork.ch/sitemap.xml"
FR = "https://www.academicwork.ch/offres-emploi/j/avaloq-technical-developer--trading--stex/9HHLBB"
DE = "https://www.academicwork.ch/de/offene-stellenangebote/j/junior-electrical-project-engineer-100/GXU27P"


def fixture(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


PAGES = {LIST: fixture("academicwork-ch-list.html"), SITEMAP: fixture("academicwork-ch-sitemap.xml"),
         FR: fixture("academicwork-ch-ad-fr.html"), DE: fixture("academicwork-ch-ad-de.html")}


def load():
    spec = importlib.util.spec_from_file_location("_academicwork_ch", os.path.join(SCRIPTS, "academicwork.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, cmd, **kw):
    """(rows, stderr, addresses asked, exit code); every advert but the two fixtures answers 404."""
    asked, out, err, code = [], io.StringIO(), io.StringIO(), 0

    def request(url):
        asked.append(url)
        return (200, PAGES[url]) if url in PAGES else (404, "")

    mod.request = request
    a = types.SimpleNamespace(host=kw.get("host"), limit=kw.get("limit"), url=kw.get("url"), fn=None)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            getattr(mod, f"cmd_{cmd}")(a)
        except SystemExit as e:
            code = e.code
    return [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), asked, code


class TheSwissFrontHasTwoAdvertPaths(unittest.TestCase):
    def setUp(self):
        self.mod = load()

    def test_the_board_is_known_by_code_and_host(self):
        for h in ("ch", "www.academicwork.ch", "academicwork.ch", "CH"):
            with self.subTest(h=h):
                self.assertEqual(self.mod.board_of(h)["key"], "academicwork-ch")

    def test_the_sitemap_gives_48_rows_39_french_9_german(self):
        rows, err, asked, code = run(self.mod, "sitemap", host="ch")
        self.assertEqual((code, asked), (0, [SITEMAP]))
        self.assertEqual(len(rows), 48)
        self.assertEqual(len({r["id"] for r in rows}), 48)
        self.assertEqual(sum(r["language"] == "fr" for r in rows), 39)
        self.assertEqual(sum(r["language"] == "de" for r in rows), 9)
        self.assertIn("48 job row(s) in www.academicwork.ch's sitemap (3 other rows set aside", err)
        self.assertTrue(all(r["ledger_id"] == f"academicwork-ch:{r['id']}" and r["country"] == "CH" for r in rows))

    def test_the_listing_states_48(self):
        self.assertEqual(self.mod.stated(PAGES[LIST]), 48)

    def test_each_path_asks_in_its_own_language(self):
        b = self.mod.BOARDS["ch"]
        self.assertEqual(self.mod.lang_of(b, "/offres-emploi/j/x/ABCDEF"), "fr")
        self.assertEqual(self.mod.lang_of(b, "/de/offene-stellenangebote/j/x/ABCDEF"), "de")
        self.assertEqual(self.mod.lang_of(b, "/sitemap.xml"), "fr")

    def test_the_request_itself_sends_each_paths_language(self):
        """The header leaves with the request, not only in the row (#2983)."""
        mod, sent = self.mod, []

        class Resp:
            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def getcode(self):
                return 200

            def read(self):
                return b"<html></html>"

        class Gated:
            @staticmethod
            def urlopen(req, timeout=None):
                sent.append(req.get_header("Accept-language"))
                return Resp()

        class Pace:
            def wait(self):
                pass
        mod._gated = Gated
        mod.gate = lambda url: {"allowed": True}
        mod._PACES.update({"www.academicwork.ch": Pace()})
        mod.request(FR)
        mod.request(DE)
        mod.request(LIST)
        self.assertEqual(sent, ["fr", "de", "fr"])

    def test_an_address_on_neither_path_is_not_an_advert(self):
        rx = self.mod.ad_re(self.mod.BOARDS["ch"])
        for path in ("/offres-emploi/j/x/ABCDEF", "/de/offene-stellenangebote/j/x/ABCDEF"):
            self.assertTrue(rx.match(path), path)
        for path in ("/en/open-jobs/j/x/ABCDEF", "/de/offres-emploi/j/x/ABCDEF", "/offres-emploi/j/x/abcdef",
                     "/lediga-jobb/j/x/ABCDEF"):
            self.assertIsNone(rx.match(path), path)


class EachAdvertIsReadFromItsOwnPage(unittest.TestCase):
    def setUp(self):
        self.mod = load()

    def test_list_reads_the_count_then_the_sitemap_then_each_page(self):
        rows, err, asked, code = run(self.mod, "list", host="ch")
        self.assertEqual(code, 0, err)
        self.assertEqual(asked[:2], [LIST, SITEMAP])
        self.assertEqual(len(asked), 2 + 48)
        self.assertEqual(sorted(r["id"] for r in rows), ["9HHLBB", "GXU27P"])
        self.assertIn("2 emitted (48 in the sitemap, 46 gone), the site states 48 — 46 short.", err)

    def test_the_french_path_advert(self):
        rows, err, asked, code = run(self.mod, "ad", url=FR)
        self.assertEqual((code, asked), (0, [FR]))
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["title"], r["place"], r["country"], r["posted"], r["valid_through"]),
                         ("academicwork-ch:9HHLBB", "Avaloq Technical Developer – Trading & STEX", "Zürich", "CH",
                          "2026-11-26", "2027-05-26"))
        self.assertEqual(r["language"], "en")              # the advert says what it is written in, not the path

    def test_the_german_path_advert(self):
        rows, err, asked, code = run(self.mod, "ad", url=DE)
        self.assertEqual((code, asked), (0, [DE]))
        r = rows[0]
        self.assertEqual((r["ledger_id"], r["title"], r["language"], r["job_type"]),
                         ("academicwork-ch:GXU27P", "Junior Electrical Project Engineer 100%", "de", "Zeitarbeit"))

    def test_the_consultant_is_never_emitted(self):
        for url in (FR, DE):
            with self.subTest(url=url):
                self.assertIn('owningCm', PAGES[url])           # it IS in the page (escaped in the push)
                rows, _, _, _ = run(self.mod, "ad", url=url)
                raw = json.dumps(rows, ensure_ascii=False)
                for secret in ("owningCm", "employeeRef", "academicwork.example"):
                    self.assertNotIn(secret, raw)
                self.assertEqual(rows[0]["withheld_fields"], ["consultant:email", "consultant:name"])


class SwissTelephonesAreScrubbed(unittest.TestCase):
    def test_the_swiss_forms(self):
        mod = load()
        for t in ("+41 44 123 45 67", "+41 (0)44 123 45 67", "044 123 45 67", "079 123 45 67", "0441234567",
                  "+41441234567"):
            with self.subTest(t=t):
                self.assertEqual(mod.scrub(f"Appelez le {t} ou écrivez."), "Appelez le [telephone withheld] ou écrivez.")

    def test_a_year_or_a_salary_is_not_a_telephone(self):
        mod = load()
        for t in ("CHF 120 000", "2026", "100%", "8004 Zürich", "réf. 0441234567890"):
            with self.subTest(t=t):
                self.assertEqual(mod.scrub(t), t)


if __name__ == "__main__":
    unittest.main()
