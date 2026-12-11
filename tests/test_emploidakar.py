"""`emploidakar.py`, Emploi Dakar (#2053). No test here reaches the network."""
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

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location("_t_" + name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.gate = lambda url: None
    return mod


def run(fn, *a, **k):
    """(rows, stderr, exit code)"""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines() if l.strip()], err.getvalue(), code


class EmploiDakarEmitsTheOpenAdvertsOfItsSitemap(unittest.TestCase):
    """Two adverts LIVE 2026-12-10 07:20Z, their JobPosting verbatim but for the text and the employer's links,
    both dropped. The variants change one value of them.

    Mutated (`-B`, detached copy): the closed test removed or made `<=` -> the closing case; the age test removed ->
    the undated case; `set_aside` answering None -> the set-aside case; SN stamped -> the country case; the unread
    count dropped -> the unread case."""

    A = '<body class="single-job_listing postid-392186"><script type="application/ld+json">{"@context": "http://schema.org/", "@type": "JobPosting", "datePosted": "2026-11-12T01:26:00+00:00", "validThrough": "2026-12-11T23:59:59+00:00", "title": "Superviseur Recrutement", "description": "<p>Texte de l&rsquo;offre</p>", "employmentType": ["TEMPORARY"], "hiringOrganization": {"@type": "Organization", "name": "Sunda International"}, "identifier": {"@type": "PropertyValue", "name": "Sunda International", "value": "https://www.emploidakar.com/offre-demploi/sunda-international-dakar-senegal-cdd-superviseur-recrutement/"}, "jobLocation": {"@type": "Place", "address": "Dakar, Sénégal"}, "directApply": true, "mainEntityOfPage": {"@id": "https://www.emploidakar.com/offre-demploi/sunda-international-dakar-senegal-cdd-superviseur-recrutement/"}}</script><li class="job-type cdd">CDD</li>'
    B = '<body class="single-job_listing postid-520861"><script type="application/ld+json">{"@context": "http://schema.org/", "@type": "JobPosting", "datePosted": "2026-12-03T09:17:04+00:00", "validThrough": "2026-12-18T23:59:59+00:00", "title": "Stagiaire comptable", "description": "<p>Texte de l&rsquo;offre</p>", "employmentType": ["INTERN"], "hiringOrganization": {"@type": "Organization", "name": "Marie Stopes"}, "identifier": {"@type": "PropertyValue", "name": "Marie Stopes", "value": "https://www.emploidakar.com/offre-demploi/stagiaire-comptable-2/"}, "jobLocation": {"@type": "Place", "address": "Dakar, Sénégal"}, "directApply": false, "mainEntityOfPage": {"@id": "https://www.emploidakar.com/offre-demploi/stagiaire-comptable-2/"}}</script><li class="job-type stage">Stage</li>'
    TODAY = datetime.date(2026, 12, 10)
    U = "https://www.emploidakar.com/offre-demploi/"

    def _run(self, ads, today=None, max_age=60):
        mod = load("emploidakar")
        asked = []
        xml = "<urlset>" + "".join(f"<url><loc>{self.U}{k}/</loc></url>" for k in ads) + f"<url><loc>{self.U[:-14]}a-propos/</loc></url></urlset>"

        def get(url):
            asked.append(url)
            if url == mod.SITEMAP:
                return 200, xml
            p = ads[url[len(self.U):].strip("/")]
            return (200, p) if p else (500, "")
        return (*run(mod.cmd_list, argparse.Namespace(limit=None, max_age=max_age), get=get, today=today or self.TODAY), asked)

    def _with(self, old, new, page=None):
        page = page or self.A
        self.assertIn(old, page)
        return page.replace(old, new)

    def test_an_open_advert_gives_its_fields(self):
        rows, err, code, asked = self._run({"a": self.A, "b": self.B})
        self.assertEqual([(r["ledger_id"], r["title"], r["employer"], r["location"], r["country"], r["posted"], r["closes"], r["contract"], r["contract_label"]) for r in rows],
                         [("emploidakar:392186", "Superviseur Recrutement", "Sunda International", "Dakar, Sénégal", "SN", "2026-11-12", "2026-12-11", ["TEMPORARY"], "CDD"),
                          ("emploidakar:520861", "Stagiaire comptable", "Marie Stopes", "Dakar, Sénégal", "SN", "2026-12-03", "2026-12-18", ["INTERN"], "Stage")])
        self.assertEqual((code, len(asked)), (0, 3))
        self.assertIn("2 in the sitemap (the board states no total of its own); **2 emitted**", err)

    def test_an_advert_is_open_on_its_last_day_and_closed_the_next(self):
        self.assertEqual(len(self._run({"a": self.A}, datetime.date(2026, 12, 11))[0]), 1)
        rows, err, _, _ = self._run({"a": self.A}, datetime.date(2026, 12, 12))
        self.assertEqual(rows, [])
        self.assertIn("1 closed (`validThrough` past)", err)

    def test_without_a_closing_date_sixty_days_decide(self):
        page = self._with('"validThrough": "2026-12-11T23:59:59+00:00", ', "")
        rows, _, _, _ = self._run({"a": page}, datetime.date(2027, 1, 11))          # posted 2026-11-12: 60 days
        self.assertEqual([r["closes"] for r in rows], [None])
        rows, err, _, _ = self._run({"a": page}, datetime.date(2027, 1, 12))
        self.assertEqual(rows, [])
        self.assertIn("1 without a closing date and older than 60 days", err)

    def test_tenders_scholarships_and_courses_are_set_aside_and_a_call_for_candidates_is_a_job(self):
        t = '"title": "Superviseur Recrutement"'
        ads = {k: self._with(t, f'"title": "{v}"') for k, v in
               (("1", "Avis d\u2019appel d\u2019offres : fourniture de mobilier"), ("2", "Bourses d\u2019études 2027"),
                ("3", "Formations et Certifications Humanitaires"), ("4", "Appel à candidatures : Comptable"),
                ("5", "Chargé de formation"))}
        rows, err, _, _ = self._run(ads)
        self.assertEqual([r["title"] for r in rows], ["Appel à candidatures : Comptable", "Chargé de formation"])
        self.assertIn("1 tender(s), 1 scholarship(s) and 1 course(s) set aside", err)

    def test_the_country_is_read_from_the_place_and_never_stamped(self):
        a = '"address": "Dakar, Sénégal"'
        ads = {k: self._with(a, f'"address": "{v}"') for k, v in
               (("1", "Abidjan, Côte d'Ivoire"), ("2", "Point E, Dakar"), ("3", "Télétravail"))}
        rows, err, _, _ = self._run(ads)
        self.assertEqual([r["country"] for r in rows], [None, "SN", None])
        self.assertIn("2 emitted whose place ends on neither Senegal nor Dakar", err)

    def test_an_unread_advert_is_named_and_a_changed_sitemap_is_not_an_empty_board(self):
        rows, err, code, _ = self._run({"a": self.A, "b": ""})
        self.assertEqual((len(rows), code), (1, 6))
        self.assertIn("1 not read", err)
        self.assertEqual(self._run({})[2], 6)


if __name__ == "__main__":
    unittest.main()
