"""`radiookapi.py` (#2647): the sort on each notice's own words, and the list walk. The bodies below are short
excerpts of real notices read on 2026-12-21 (no person named); the pages around them are invented in the site's
form. No test here reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load():
    spec = importlib.util.spec_from_file_location("_t_radiookapi", os.path.join(SCRIPTS, "radiookapi.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- excerpts of real bodies, 2026-12-21 ---
JOB_CICR = "Nous cherchons Un-e Responsable Communication (Ouverture interne & externe)"            # node-291415
JOB_GD = "OFFRE D’EMPLOI EXTERNE N° 003-09-2026/GD-DRC Titre du Poste: AGENT CENTRE D’APPEL"
JOB_DGT = "AVIS DE RECRUTEMENT N°023/DRC GOLD TRADING/DG/DRH/2026 Lieu d’affectation Isiro"
JOB_CNMF = "APPEL À CANDIDATURES Président de la Commission nationale de médiation fiscale"
AWARD = ("AVIS DE PUBLICATION DE L’ATTRIBUTION DU CONTRAT DE SERVICE RELATIF AU RECRUTEMENT D’UN(E) "
         "CONSULTANT(E) INDIVIDUEL(LE)")                                                               # node-290914
TENDER_IRC = "AVIS D'APPEL D'OFFRE POUR Papeterie & Fourniture bureautique RFP028/SC/2COD/2026"
TENDER_IAS = "Avis d’Appel d’Offres Invitation à Soumissionner [IAS] Biens (Procédure à enveloppe unique)"
NEWS = "La 12e édition d’Expo Béton RDC s’est ouverte mercredi à Kinshasa"
# a notice that writes both kinds of phrase: the two real sentences put together
BOTH = AWARD + " " + JOB_DGT

B = "https://www.radiookapi.net"


def notice(body):
    return (f'<article class="node node-offre-d-emploi"><div class="field field-name-body"><div class="field-items">'
            f'<div class="field-item even" property="content:encoded"><p>{body}</p></div></div></div></article>')


def listing(slugs, pages=()):
    rows = "".join(f'<div class="views-row"><div class="views-field views-field-title"><h2 class="field-content">'
                   f'<a href="/offre-demploi/{s}">Titre {s}</a></h2></div><div class="views-field views-field-created">'
                   f'<span class="field-content">18/12/2026 - 13:43</span></div></div>' for s in slugs)
    pager = "".join(f'<li><a href="/offres-demploi/page/135?page={n}">{n + 1}</a></li>' for n in pages)
    return f'<div class="view-content">{rows}</div><ul class="pagination">{pager}</ul>'


class Run:
    def __init__(self, mod, pages):
        self.mod, self.pages, self.asked = mod, pages, []

    def __call__(self, url):
        self.asked.append(url)
        if url not in self.pages:
            raise AssertionError(f"composed or unexpected request: {url}")
        return self.pages[url]

    def go(self, *argv):
        self.mod.request = self
        sys.argv = ["radiookapi.py", "list", *argv]
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.mod.main()
            except SystemExit as e:
                code = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code


class TheSortReadsTheNoticesOwnWords(unittest.TestCase):
    def setUp(self):
        self.mod = load()

    def test_job_ads_are_kept(self):
        for body in (JOB_CICR, JOB_GD, JOB_DGT, JOB_CNMF):
            self.assertEqual(self.mod.kind_of(body)[0], "job", body)

    def test_awards_and_tenders_are_set_aside(self):
        for body in (AWARD, TENDER_IRC, TENDER_IAS):
            self.assertEqual(self.mod.kind_of(body)[0], "set-aside", body)

    def test_recruiting_a_consultant_inside_an_award_does_not_make_it_a_job(self):
        self.assertEqual(self.mod.kind_of(AWARD)[2], [])

    def test_neither_is_undetermined(self):
        self.assertEqual(self.mod.kind_of(NEWS)[0], "undetermined")

    def test_both_is_undetermined(self):
        self.assertEqual(self.mod.kind_of(BOTH)[0], "undetermined")

    def test_typographic_apostrophes_and_accents_are_folded(self):
        self.assertEqual(self.mod.fold("D’APPEL À Soumissionner"), "d'appel a soumissionner")


class TheListIsWalkedAndCounted(unittest.TestCase):
    def setUp(self):
        self.mod = load()
        slugs = [f"n{i}" for i in range(10)]
        bodies = [JOB_CICR, JOB_GD, AWARD, TENDER_IRC, NEWS, BOTH, JOB_DGT, TENDER_IAS, JOB_CNMF, AWARD]
        self.pages = {f"{B}/offre-demploi": (200, listing(slugs, pages=(1, 2, 351)))}
        for s, b in zip(slugs, bodies):
            self.pages[f"{B}/offre-demploi/{s}"] = (200, notice(b))

    def test_jobs_and_undetermined_are_emitted_and_the_three_counts_stated(self):
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual(code, 0, err)
        kinds = [r["kind"] for r in recs]
        self.assertEqual((kinds.count("job"), kinds.count("undetermined")), (4, 2))
        self.assertIn("4 job, 4 set aside, 2 undetermined", err)
        self.assertNotIn("n2", [r["id"] for r in recs])
        self.assertEqual(recs[0]["posted"], "2026-12-18T13:43")
        self.assertEqual(recs[0]["country"], "CD")

    def test_only_the_pages_the_list_writes_are_followed_lowest_first(self):
        self.pages[f"{B}/offres-demploi/page/135?page=1"] = (200, listing([f"m{i}" for i in range(10)], pages=(2,)))
        for i in range(10):
            self.pages[f"{B}/offre-demploi/m{i}"] = (200, notice(JOB_GD))
        r = Run(self.mod, self.pages)
        recs, err, code = r.go("--pages", "2")
        self.assertEqual(code, 0, err)
        self.assertIn(f"{B}/offres-demploi/page/135?page=1", r.asked)
        self.assertNotIn(f"{B}/offres-demploi/page/135?page=2", r.asked)

    def test_a_short_page_before_the_last_makes_the_run_partial(self):
        self.pages[f"{B}/offre-demploi"] = (200, listing([f"n{i}" for i in range(9)], pages=(1, 351)))
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual(code, 6)
        self.assertIn("short page 0: 9 notices", err)

    def test_an_unread_notice_makes_the_run_partial(self):
        self.pages[f"{B}/offre-demploi/n0"] = (502, "")
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual(code, 6)
        self.assertIn("HTTP 502", err)

    def test_a_notice_without_a_body_is_unread_not_undetermined(self):
        self.pages[f"{B}/offre-demploi/n0"] = (200, "<html>autre forme</html>")
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual(code, 6)
        self.assertNotIn("n0", [r["id"] for r in recs])
        self.assertIn("no body", err)

    def test_an_empty_body_is_unread(self):
        self.pages[f"{B}/offre-demploi/n0"] = (200, notice("   "))
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual(code, 6)
        self.assertIn("no body", err)

    def test_a_body_served_with_an_error_status_is_unread(self):
        self.pages[f"{B}/offre-demploi/n0"] = (500, notice(JOB_CICR))
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual(code, 6)
        self.assertNotIn("n0", [r["id"] for r in recs])

    def test_a_notice_on_two_pages_is_read_once(self):
        self.pages[f"{B}/offres-demploi/page/135?page=1"] = (200, listing(["n0"] + [f"m{i}" for i in range(9)], pages=(2,)))
        for i in range(9):
            self.pages[f"{B}/offre-demploi/m{i}"] = (200, notice(JOB_GD))
        r = Run(self.mod, self.pages)
        recs, err, code = r.go("--pages", "2")
        self.assertEqual(r.asked.count(f"{B}/offre-demploi/n0"), 1)
        self.assertIn("19 distinct", err)

    def test_a_typographic_apostrophe_is_matched(self):
        self.assertEqual(self.mod.kind_of("Offre d\u2019emploi")[0], "job")

    def test_an_empty_list_is_not_an_empty_board(self):
        self.pages[f"{B}/offre-demploi"] = (200, "<html></html>")
        recs, err, code = Run(self.mod, self.pages).go()
        self.assertEqual((recs, code), ([], 6))
        self.assertIn("cannot tell", err)

    def test_limit_opens_only_that_many_notices(self):
        r = Run(self.mod, self.pages)
        recs, err, code = r.go("--limit", "2")
        self.assertEqual(code, 0, err)
        self.assertNotIn(f"{B}/offre-demploi/n2", r.asked)


if __name__ == "__main__":
    unittest.main()
