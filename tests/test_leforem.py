"""Le Forem (#1877): an open-data export on a path refused in writing, read only under the user's own key.

SYNTHETIC adverts, in the field names and types read ONCE, 2026-12-10 08:08:52Z, with the owner's leave (Q45)."""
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import _override  # noqa: E402
import _robots  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
RULES = {"www.odwb.be": "User-agent: *\nDisallow: /explore/download\nDisallow: /api/\n"}


def load():
    spec = importlib.util.spec_from_file_location("_t_leforem", os.path.join(SCRIPTS, "leforem.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Rules(unittest.TestCase):
    """The real `_robots.allowed()`, on the rules as read; the user's key is `self.key`. Nothing is fetched."""

    def setUp(self):
        self.key, self.sent = True, []
        saved = (_robots._fetch, _override.enabled)
        _robots._fetch = lambda host: {"state": "read", "body": RULES.get(host, "User-agent: *\nDisallow:\n"), "final": host, "status": 200,
                                       "bytes": 1, "attempts": 1, "read_at": "2026-12-10T08:00:00Z"}
        _override.enabled = lambda board: (self.key and board == "leforem", f"boards.{board}.override_robots: true in /w/config.yml")

        def restore():
            _robots._fetch, _override.enabled = saved
            self.clear()
        self.addCleanup(restore)
        self.clear()
        self.mod = load()

    def clear(self):
        _robots._BANNERED.clear()
        for store in (_robots._CACHE, _robots._ALIAS):
            for k in [k for k in store if any(h in str(k) for h in RULES)]:
                del store[k]

    def run_list(self, answers, **over):
        """`answers` maps a URL's beginning to `(code, body)`; every URL passes the real gate first, as `fetch` does."""
        def get(url, accept=None):
            self.mod.gate(url)
            self.sent.append(url)
            return next(v for k, v in answers.items() if url == k or (k.endswith("*") and url.startswith(k[:-1])))
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.cmd_list(argparse.Namespace(**dict({"limit": None, "max_age": 60}, **over)), get=get, today=TODAY)
            except SystemExit as e:
                code = e.code
        return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue()


class LeForemIsReadOnlyUnderTheUsersOwnKey(_Rules):
    EXPORT = "https://www.odwb.be/api/explore/v2.1/catalog/datasets/offres-d-emploi-forem/exports/json"

    def ad(self, ident, **over):
        return dict({"numerooffreforem": str(ident), "titreoffre": "Aide-soignant (H/F/X)", "lieuxtravaillocalite": ["LIÈGE", "HUY", "LIÈGE"],
                     "lieuxtravailregion": ["Belgique", "RÉGION WALLONNE"], "lieuxtravailcodepostal": ["4000", "4500"],
                     "lieuxtravailregionnuts": ["BE", "BE3", "BE33"], "typecontrat": "Durée indéterminée", "nomemployeur": "Prøve SRL",
                     "regimetravail": "Temps plein", "nombrepostes": 2, "niveauxetudes": None, "langues": ["Français"], "permisdeconduire": ["B"],
                     "experiencerequise": None, "secteurs": ["Santé"], "source": "Via site Forem", "referenceexterne": "0470 00 00 00",
                     "url": f"https://www.leforem.be/recherche-offres/offre-detail/{ident}", "datedebutdiffusion": "2026-12-09",
                     "datefindiffusion": "2026-12-31", "metier": "Aide-soignant"}, **over)

    def site(self, *rows):
        return {self.EXPORT + "*": (200, json.dumps(list(rows)))}

    def test_without_the_key_nothing_is_requested_and_the_reason_names_the_rule_and_the_key(self):
        self.key = False
        code, recs, err = self.run_list(self.site(self.ad(1)))
        self.assertEqual((code, recs, self.sent), (7, [], []))
        for needed in ("refused in writing", "Disallow: /api/`", "boards.leforem.override_robots: true", "requested nothing"):
            self.assertIn(needed, err)

    def test_with_the_key_one_request_and_the_crossing_and_the_source_are_said(self):
        code, recs, err = self.run_list(self.site(self.ad(1), self.ad(2, source="Jobat")))
        self.assertEqual((code, self.sent, [r["id"] for r in recs]), (0, [self.EXPORT], ["1", "2"]), err)
        self.assertIn(_robots.CROSSED_MARK, err)
        self.assertIn("CC BY-SA 4.0", err)
        self.assertEqual({r["attribution"] for r in recs}, {"Le Forem, via ODWB (odwb.be), CC BY-SA 4.0"})
        self.assertEqual([r["aggregated_from"] for r in recs], [None, "Jobat"])
        self.assertIn("1 filed on Le Forem itself, the others from partners: Jobat 1", err)

    def test_the_limit_is_the_export_s_own(self):
        _c, _r, err = self.run_list(self.site(self.ad(1)), limit=50)
        self.assertEqual(self.sent, [self.EXPORT + "?limit=50"])
        self.assertIn("the export's first 50 asked by --limit", err)

    def test_the_record(self):
        _c, (r,), _e = self.run_list(self.site(self.ad(7)))
        self.assertEqual((r["country"], r["place"], r["posted"], r["closes"], r["positions"], r["education"]),
                         ("BE", "LIÈGE; HUY", "2026-12-09", "2026-12-31", 2, None))
        self.assertEqual(r["url"], "https://www.leforem.be/recherche-offres/offre-detail/7")
        self.assertNotIn("0470", json.dumps(r), "the partner's own reference never leaves")

    def test_the_country_is_the_one_the_work_place_names(self):
        c = self.mod.country
        self.assertEqual([c(["BE", "BE3"]), c(["FR", "FRF12"]), c(["BE", "LU"]), c(None), c(["EL"])], ["BE", "FR", None, None, "GR"])

    def test_closed_old_and_repeated_adverts_are_counted(self):
        rows = (self.ad(1, datefindiffusion="2026-12-09"), self.ad(2, datefindiffusion="2026-12-10"), self.ad(2),
                self.ad(3, datefindiffusion=None, datedebutdiffusion="2026-10-10"), self.ad(4, datefindiffusion=None))
        _c, recs, err = self.run_list(self.site(*rows))
        self.assertEqual([r["id"] for r in recs], ["2", "4"], "the last day is open")
        self.assertIn("1 closed by their own end date, 1 without one", err)
        self.assertIn("1 repeat(s)", err)

    def test_a_contact_in_a_title_is_withheld_and_declared(self):
        _c, (a, b), _e = self.run_list(self.site(self.ad(1, titreoffre="Chauffeur - appelez le 0470/00.00.00"), self.ad(2, nomemployeur="x@example.be")))
        self.assertEqual((a["title"], a["withheld_fields"], a["contacts_withheld"]), ("Chauffeur - appelez le [telephone withheld]", ["title:telephone"], True))
        self.assertEqual(b["withheld_fields"], ["employer:e-mail"])
        self.assertNotIn("example.be", json.dumps(b))

    def test_another_shape_stops_and_a_broken_row_is_a_partial_run(self):
        for answer in ((200, "<html>"), (200, "[]"), (200, '{"error": "x"}'), (200, '[{"numero": 1}]'), (500, "")):
            with self.subTest(answer[1]):
                code, recs, err = self.run_list({self.EXPORT: answer})
                self.assertEqual((code, recs), (6, []))
                self.assertIn("a misreading, not an empty board", err)
        code, recs, err = self.run_list(self.site(self.ad(1), self.ad(2, url="https://elsewhere.example/2")))
        self.assertEqual((code, len(recs)), (6, 1))
        self.assertIn("1 without an id, a title or an address", err)

    def test_a_refusal_stops_the_run(self):
        for status in (403, 429):
            self.sent.clear()
            code, _r, err = self.run_list({self.EXPORT: (status, "")})
            self.assertEqual((code, len(self.sent)), (7, 1))
            self.assertIn("no retry", err)

    def test_the_gate_opens_the_export_only(self):
        for no in (self.EXPORT.replace("json", "csv"), self.EXPORT + "?where=x", "https://www.leforem.be/recherche-offres/offre-detail/1"):
            with self.subTest(no), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                self.mod.gate(no)
            self.assertEqual(e.exception.code, 7)


if __name__ == "__main__":
    unittest.main()
