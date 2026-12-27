"""tonjob.py reads TonJob's public list of offers (#2949).

Measured 2026-12-26 on the one page: «Offres d'emploi (7 résultats)», 7 `<article class="job-card">`
with an offer link, a company link, tags for country (flag + «RD Congo»), contract, place and
sector, and an expiry line in three forms («Expire dans 5 jours · 31 décembre», «Expire demain ·
27 décembre», «Expire le 28 janvier 2027»). The fixtures are INVENTED on that shape: no title,
company or slug is copied from the page.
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


def card(slug, title="Agent d'exemple", company="Organisation Exemple", country="RD Congo", flag="🇨🇩",
         contract=("cdd", "CDD"), place="Kinshasa", expires="Expire dans 5 jours · 31 décembre", link=True):
    head = (f'<a class="job-title-link" href="/offres/{slug}">{title}</a>' if link
            else f'<span class="job-title">{title}</span>')
    return (f'<article class="job-card"><div class="company-logo" aria-hidden="true"><img alt="x"/></div>'
            f'<div class="job-main">{head}<div class="job-meta"><a class="job-company-link" '
            f'href="/entreprises/x">{company}</a><span> · <!-- -->{place} · {contract[1]}</span></div>'
            f'<div class="job-tags"><span class="tag tag-country"><span style="font-family:x">{flag}</span> '
            f'<!-- -->{country}</span><span class="tag tag-{contract[0]}">{contract[1]}</span>'
            f'<span class="tag tag-location">📍 <!-- -->{place}</span><span class="tag tag-sector">ONG &amp; Exemple</span>'
            f'<span class="tag" style="x"><span aria-hidden="true">⏲</span> <!-- -->{expires}</span></div></div>'
            f'<div class="job-right"><div class="job-date">{expires}</div><a class="btn-apply" href="/offres/{slug}">'
            f'Voir l’offre</a></div></article>')


def page(cards, stated=None):
    n = len(cards) if stated is None else stated
    return (f'<html><body><h2>Offres d’emploi<!-- --> <span>(<!-- -->{n}<!-- --> résultat<!-- -->s<!-- -->)</span></h2>'
            f'{"".join(cards)}</body></html>')


class TonJob(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2949_tonjob", os.path.join(SCRIPTS, "tonjob.py"))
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
        rc, recs, err = self._run(m, page([card("agent-a"), card("agent-b", contract=("stage", "Stage"),
                                                                   company="Autre Exemple")]))
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["employer"], r["country"], r["location"], r["contract"], r["closes"])
                          for r in recs], [
            ("tonjob:agent-a", "Organisation Exemple", "CD", "Kinshasa", "CDD", "2026-12-31"),
            ("tonjob:agent-b", "Autre Exemple", "CD", "Kinshasa", "Stage", "2026-12-31")])
        self.assertEqual(recs[0]["url"], "https://tonjob.net/offres/agent-a")
        self.assertIn("2 read against 2 stated", err)

    def test_the_three_expiry_forms(self):
        m = self._m()
        self.assertEqual(m.expiry("Expire demain · 27 décembre", TODAY), "2026-12-27")
        self.assertEqual(m.expiry("Expire dans 15 jours · 10 janvier", TODAY), "2027-01-10")
        self.assertEqual(m.expiry("Expire le 28 janvier 2027", TODAY), "2027-01-28")
        self.assertEqual(m.expiry("Expire aujourd'hui · 26 décembre", TODAY), "2026-12-26")
        self.assertIsNone(m.expiry("Bientôt", TODAY))

    def test_an_offer_past_its_expiry_is_not_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("a", expires="Expire le 20 décembre 2026"), card("b")]))
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["b"])
        self.assertIn("1 past their expiry", err)

    def test_an_unknown_country_tag_is_carried_by_name(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("a", country="Gabon", flag="🇬🇦")]))
        self.assertIsNone(recs[0]["country"])
        self.assertEqual(recs[0]["country_name"], "Gabon")

    def test_fewer_cards_than_stated_is_partial(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("a")], stated=30))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 card(s) on the page against 30 stated", err)

    def test_a_card_with_no_link_is_partial_and_the_rest_is_emitted(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("a", link=False), card("b")]))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["b"])

    def test_a_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, recs, err = self._run(m, "<html><body>Rien</body></html>")
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _ = self._run(m, "", code=503)
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err = self._run(m, page([card("a", title="Chauffeur — écrire à rh@example.org")]))
        self.assertIsNone(rc, err)
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("a")]))
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _ = self._run(m, page([card("a"), card("b")]), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
