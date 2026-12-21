"""#2635: `tanitjobs.py` reads the country from each card's own location, never assumes Tunisia. Invented cards."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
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
    spec = importlib.util.spec_from_file_location("_t_tanit_country", os.path.join(SCRIPTS, "tanitjobs.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def card(jid, loc):
    tag = f'<span class="sj-card-tag sj-loc">{loc}</span>' if loc is not None else ""
    return (f'<div class="sj-job-card" id="{jid}"><div class="sj-card-content"><div class="sj-card-title">'
            f'<a href="https://www.tanitjobs.com/job/{jid}/poste-invente/">Poste inventé</a></div>'
            f'<div class="sj-card-company"><a href="https://www.tanitjobs.com/job/{jid}/poste-invente/"> Société inventée </a></div>'
            f'<div class="sj-card-desc"> Texte inventé. </div><div class="sj-card-tags">{tag}'
            f'<span class="sj-card-tag sj-type">CDI</span></div></div><div class="sj-card-right">'
            f'<span class="sj-card-date"> 08/12/2099 </span><a href="https://www.tanitjobs.com/job/{jid}/poste-invente/" '
            f'class="sj-card-btn"> Voir Plus </a></div></div>')


def page(cards, stated):
    return f'<p class="sj-results-count"><span>{stated}</span> offres disponibles</p>' + "".join(cards)


class TheCountryIsTheCardsOwn(unittest.TestCase):
    def test_each_card_is_given_the_country_its_location_names(self):
        m = load()
        got = [r["country"] for _, r in m.cards(page([card("1", "Tunis, Tunis, Tunisie"), card("2", "Benghazi, Libye"),
                                                      card("3", "Nouakchott, Mauritanie"), card("4", "Remote, Tunisie")], 4))]
        self.assertEqual(got, ["TN", "LY", "MR", "TN"])

    def test_a_dash_separates_the_country_too_and_central_africa_is_named(self):
        m = load()
        self.assertEqual([m.country_of(x) for x in ("Nouakchott - Mauritanie", "Douala, Cameroun", "Kinshasa, RD Congo",
                                                    "Kinshasa, République démocratique du Congo", "Tripoli")],
                         ["MR", "CM", "CD", "CD", None])

    def test_a_location_naming_no_country_or_none_at_all_gives_null_never_tunisia(self):
        m = load()
        got = [r["country"] for _, r in m.cards(page([card("1", "LAMTA , KSIBET EL MEDYOUNI"), card("2", None),
                                                      card("3", "Atlantis, Pays Inventé")], 3))]
        self.assertEqual(got, [None, None, None])

    def test_the_run_says_the_countries_it_read_and_the_locations_that_name_none(self):
        m = load()
        body = page([card("1", "Sfax, Sfax, Tunisie"), card("2", "Benghazi, Libye"), card("3", "LAMTA , KSIBET EL MEDYOUNI")], 3)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=None), lambda url: (200, body if "page=" not in url else ""))
            except SystemExit:
                pass
        recs = [json.loads(l) for l in out.getvalue().splitlines()]
        self.assertEqual([r["country"] for r in recs], ["TN", "LY", None])
        self.assertIn("countries read from each card's location: TN 1, LY 1, none 1", err.getvalue())
        self.assertIn("«LAMTA , KSIBET EL MEDYOUNI» 1", err.getvalue())


if __name__ == "__main__":
    unittest.main()
