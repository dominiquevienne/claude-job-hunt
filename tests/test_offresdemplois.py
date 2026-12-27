"""offresdemplois.py reads the latest offers on Offresdemplois.bj's home page (#2936).

Measured on the one reading of the home page (2026-12-25): «Benin (13)» per-country count, 13
`jbs-grid-usrs-block` cards with `<h6>` title (cut with «...»), «Publier le», «Pays de travail»,
«Date dépôt de dossier» and `/liste_details/<hex>`. The fixtures are INVENTED on that shape.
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

TODAY = datetime.date(2026, 12, 26)


def card(hid, title="Agent d'exemple", country="Benin", posted="15/12/2026", closes="31/12/2026", link=True):
    a = (f'<a href="https://www.offresdemplois.bj/liste_details/{hid}" class="btn">Détail</a>' if link else "")
    return (f'<div class="col-xl-3"> <div class="jbs-grid-usrs-block border"> <div class="jbs-grid-usrs-thumb"> '
            f'<h6>{title}</h6> </div> <div class="jbs-tiosk-subtitle"><span>Publier le: {posted}</span> </div> '
            f'<div class="jbs-single-y1 style-3"><span><i class="fa-solid fa-location-dot"></i></span>Pays de travail: '
            f'{country} </div><br> <div class="jbs-single-y1 style-2"><span><i class="fa-solid fa-calendar-days"></i>'
            f'</span>Date dépôt de dossier {closes} </div> <div class="jbs-btn-groups"> {a} </div> </div> </div>')


def page(cards, counts=None):
    counts = counts if counts is not None else {"Benin": len(cards)}
    nav = "".join(f'<a href="https://www.offresdemplois.bj/recherches/pays/{c}" class="x">{c} ({n})</a>'
                  for c, n in counts.items())
    return f'<html><body><p>Voir les offres par pays:</p>{nav}<h2>Dernières offres</h2>{"".join(cards)}</body></html>'


class OffresDemplois(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2936_oe", os.path.join(SCRIPTS, "offresdemplois.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, code=200, limit=None):
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), lambda url: (code, body), today=TODAY)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue()

    def test_every_card_becomes_a_record(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("6aa1"), card("6aa2", title="Un poste au titre trop long pour la ca...")]))
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["country"], r["posted"], r["closes"], r["title_truncated"]) for r in recs], [
            ("offresdemplois:6aa1", "BJ", "2026-12-15", "2026-12-31", False),
            ("offresdemplois:6aa2", "BJ", "2026-12-15", "2026-12-31", True)])
        self.assertEqual(recs[0]["url"], "https://www.offresdemplois.bj/liste_details/6aa1")
        self.assertIn("2 read against 2 counted by country", err)

    def test_an_offer_past_its_closing_date_is_not_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("6aa1", closes="20/12/2026"), card("6aa2")]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["6aa2"])
        self.assertIn("1 past their closing date", err)

    def test_another_country_is_carried_by_name(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("6aa1", country="Togo")], counts={"Togo": 1}))
        self.assertIsNone(recs[0]["country"])
        self.assertEqual(recs[0]["country_name"], "Togo")

    def test_the_per_country_counts_add_up(self):
        m = self._m()
        rc, _, err = self._run(m, page([card("6aa1"), card("6aa2")], counts={"Benin": 2, "Togo": 3}))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("2 offer(s) on the page against 5 counted by country", err)

    def test_a_card_with_no_link_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("6aa1", link=False), card("6aa2")], counts={"Benin": 1}))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["6aa2"])
        self.assertIn("1 card(s) with no link or no title", err)

    def test_a_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, _, err = self._run(m, "<html><body>Rien</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("6aa1", title="Chauffeur rh@example.org")]))
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("6aa1")]))
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("6aa1"), card("6aa2")]), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
