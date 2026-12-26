"""bjemploi.py reads BJemploi's one-page public list of offers (#2935).

Measured 2026-12-26 on the one page: «14 annonces en ligne», 14 `div_rz_ance_gnral` blocks, each
with `annonce-details-<n>.html`, a recruiter, a place, a category, a sector, «Publiée le»
DD/MM/YYYY and a closing date DD-MM-YYYY; no pager. The fixtures are INVENTED on that shape: no
title, recruiter, place or number is copied from the page.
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

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "job-scan", "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

LIST = "https://www.bjemploi.com/emplois-annonces.html"


def block(num, title="Chargé d'exemple", who="Organisation Exemple", place="Bénin", cat="Contrat à Durée Déterminée",
          posted="20/12/2026", closes="10-01-2027", link=True):
    head = (f'<a href="annonce-details-{num}.html"><span class="ance_titre">{title}</span></a>' if link
            else f'<span class="ance_titre">{title}</span>')
    return (f'<div class="div_rz_ance_gnral div_rz_ance_all div_rz_ance_st1 ">\n'
            f'<table><tr><td class="td_rz_ance"> {head}</td></tr></table>\n'
            f'<table class="tab_rz_ance"><tr><td><a href="annonce-details-{num}.html"><img alt="x"/></a></td>'
            f'<td> &nbsp;<i class="fa fa-institution" title="Structure/Recruteur"></i>&nbsp;<a class="ss_miz_f" '
            f'href="recherche_offre-structure-x"><span title="Recruteur: {who}">{who}</span></a> <br>'
            f'&nbsp;<i class="fa fa-map-marker" title="Lieu d\'affectation"></i>&nbsp;<a class="ss_miz_f" '
            f'href="recherche_offre-lieu-x"" title="Lieu d\'affectation">{place}</a><br>'
            f'&nbsp;<i class="fa fa-file-text" title="Catégorie"></i>&nbsp;&nbsp;<a class="ss_miz_f" '
            f'href="recherche_offre-categorie-cdd">{cat}</a><br>'
            f'&nbsp;<i class="fa fa-tag" title="Secteur"></i>&nbsp;<a class="ss_miz_f" href="x" title="Secteur">Exemple</a><br>'
            f'&nbsp;<i class="fa fa-calendar" title="Publiée le" ></i> {posted} &nbsp; '
            f'<i class="fa fa-calendar-times-o" title="Date de clôture"></i> <b>{closes} <img src="x.png"></b>'
            f'</td>\n</tr>\n</table>\n</div>\n')


def page(blocks, stated=None):
    n = len(blocks) if stated is None else stated
    return (f'<html><body><div class="div_rz_l_ances">\n<h3 class="ttl_gr2">{n} annonces en ligne</h3>\n'
            f'{"".join(blocks)}</div><footer>Tous les droits réservés</footer></body></html>')


class BJemploi(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2935_bjemploi", os.path.join(SCRIPTS, "bjemploi.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, body, code=200, today="2026-12-26", limit=None):
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), lambda url: (code, body), today=today)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue()

    def test_every_block_becomes_a_record(self):
        m = self._m()
        rc, recs, err = self._run(m, page([block(11), block(12, who="Autre Exemple", place="Mali",
                                                            posted="01/12/2026", closes="31-12-2026")]))
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["employer"], r["location"], r["posted"], r["closes"]) for r in recs], [
            ("bjemploi:11", "Organisation Exemple", "Bénin", "2026-12-20", "2027-01-10"),
            ("bjemploi:12", "Autre Exemple", "Mali", "2026-12-01", "2026-12-31")])
        self.assertEqual(recs[0]["url"], "https://www.bjemploi.com/annonce-details-11.html")
        self.assertEqual(recs[0]["contract"], "Contrat à Durée Déterminée")
        self.assertIsNone(recs[0]["country"])
        self.assertIn("2 read against 2 stated", err)

    def test_an_offer_past_its_closing_date_is_not_emitted_and_today_is(self):
        m = self._m()
        rc, recs, err = self._run(m, page([block(11, closes="25-12-2026"), block(12, closes="26-12-2026")]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["12"])
        self.assertIn("1 past their closing date", err)

    def test_fewer_blocks_than_stated_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([block(11)], stated=3))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 block(s) on the page against 3 stated", err)

    def test_a_block_with_no_link_is_partial_and_the_rest_is_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([block(11, link=False), block(12)]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["12"])
        self.assertIn("1 block(s) with no link or no title", err)

    def test_the_last_block_takes_nothing_from_what_follows_the_list(self):
        m = self._m()
        last = block(12).replace('<span title="Recruteur: Organisation Exemple">Organisation Exemple</span>', "")
        tail = '<div class="a_la_une"><span title="Recruteur: Promue Ailleurs">Promue Ailleurs</span></div>'
        _, recs, _ = self._run(m, page([block(11), last]).replace("</div><footer>", "</div>" + tail + "<footer>"))
        self.assertEqual([r["employer"] for r in recs], ["Organisation Exemple", None])

    def test_an_impossible_date_is_null(self):
        m = self._m()
        _, recs, _ = self._run(m, page([block(11, posted="31/02/2026")]))
        self.assertIsNone(recs[0]["posted"])

    def test_a_page_with_no_block_is_a_misreading(self):
        m = self._m()
        rc, recs, err = self._run(m, "<html><body>Rien</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err = self._run(m, page([block(11, title="Chauffeur — écrire à rh@example.org")]))
        self.assertIsNone(rc, err)
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _ = self._run(m, page([block(11)]))
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([block(11), block(12)]), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
