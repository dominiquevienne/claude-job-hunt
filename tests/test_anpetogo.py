"""anpetogo.py reads ANPE Togo's public list of offers (#2516).

Measured LIVE 2026-12-19: `/offres` linked 12 offers and `/offres?page=2`, which linked 4 more and
no page 3. Each offer page carried one `JobPosting`; five had no `validThrough`, and two wrote
`addressCountry: "XX"`. The fixtures are INVENTED on that shape: no title or employer is copied.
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

LIST = "https://anpetogo.org/offres"


def listing(slugs, next_page=None):
    cards = "".join(f'<article><h2><a class="stretched-link-title" href="/offres/{s}">T</a></h2>'
                    f'<a class="btn" href="/offres/{s}">Voir</a></article>' for s in slugs)
    nav = f'<a href="/offres?page={next_page}">Suivant</a>' if next_page else ""
    return f"<html><body><main>{cards}{nav}</main></body></html>"


def offer(title="Agent d'exemple (H/F)", ident="901", posted="2026-12-17T08:00:00+00:00",
          until="2026-12-23T23:59:59+00:00", org="Entreprise Exemple", cc="TG"):
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "description": "<p>x</p>",
          "identifier": {"@type": "PropertyValue", "name": "ANPE Togo", "value": ident},
          "datePosted": posted, "hiringOrganization": {"@type": "Organization", "name": org},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressCountry": cc}},
          "url": "https://anpetogo.net/offres/x"}
    if until is not None:
        jp["validThrough"] = until
    return f'<html><head><script type="application/ld+json">{json.dumps(jp)}</script></head><body></body></html>'


class AnpeTogo(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2516_anpetogo", os.path.join(SCRIPTS, "anpetogo.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, today="2026-12-19", limit=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get, today=today)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_two_list_pages_then_one_record_per_offer(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1", "b-2"], next_page=2)),
                 LIST + "?page=2": (200, listing(["c-3"])),
                 LIST + "/a-1": (200, offer(ident="11")),
                 LIST + "/b-2": (200, offer(ident="12", org="Autre Exemple", cc="XX")),
                 LIST + "/c-3": (200, offer(ident="13", until=None))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, LIST + "?page=2", LIST + "/a-1", LIST + "/b-2", LIST + "/c-3"])
        self.assertEqual([(r["ledger_id"], r["url"], r["employer"], r["country"], r["posted"], r["closes"])
                          for r in recs], [
            ("anpetogo:11", LIST + "/a-1", "Entreprise Exemple", "TG", "2026-12-17", "2026-12-23"),
            ("anpetogo:12", LIST + "/b-2", "Autre Exemple", None, "2026-12-17", "2026-12-23"),
            ("anpetogo:13", LIST + "/c-3", "Entreprise Exemple", "TG", "2026-12-17", None)])
        self.assertIn("1 emitted with no `validThrough`", err)

    def test_an_offer_past_its_deadline_is_not_emitted(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1", "b-2"])),
                 LIST + "/a-1": (200, offer(ident="11", until="2026-12-18T23:59:59+00:00")),
                 LIST + "/b-2": (200, offer(ident="12", until="2026-12-19T23:59:59+00:00"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["ledger_id"] for r in recs], ["anpetogo:12"])
        self.assertIn("1 past their", err)

    def test_the_page_cap_is_partial(self):
        m = self._m()
        pages = {m.page_url(n): (200, listing([f"o-{n}"], next_page=n + 1)) for n in range(1, m.PAGE_CAP + 2)}
        pages.update({f"{LIST}/o-{n}": (200, offer(ident=str(n))) for n in range(1, m.PAGE_CAP + 2)})
        rc, recs, err, asked = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), m.PAGE_CAP)
        self.assertNotIn(m.page_url(m.PAGE_CAP + 1), asked)
        self.assertIn("page cap", err)

    def test_an_offer_page_that_fails_or_has_no_posting_is_partial_and_the_rest_is_emitted(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1", "b-2", "c-3"])),
                 LIST + "/a-1": (500, ""),
                 LIST + "/b-2": (200, "<html><body>rien</body></html>"),
                 LIST + "/c-3": (200, offer(ident="13"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["ledger_id"] for r in recs], ["anpetogo:13"])
        self.assertIn("1 offer page(s) did not answer 200", err)
        self.assertIn("1 offer page(s) with no readable JobPosting", err)

    def test_a_list_with_no_offer_is_a_misreading(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, "<html><main>Aucune offre</main></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)
        self.assertEqual(recs, [])

    def test_a_second_list_page_that_fails_is_partial(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1"], next_page=2)), LIST + "/a-1": (200, offer(ident="11"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("list page 2 answered 404", err)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1"])),
                 LIST + "/a-1": (200, offer(title="Agent — écrire à rh@example.org", ident="11"))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_an_identifier_that_is_not_a_plain_token_falls_back_to_the_slug(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1"])), LIST + "/a-1": (200, offer(ident="12 / 34"))}
        _, recs, _, _ = self._run(m, pages)
        self.assertEqual(recs[0]["ledger_id"], "anpetogo:a-1")

    def test_limit_stops_reading_offer_pages(self):
        m = self._m()
        pages = {LIST: (200, listing(["a-1", "b-2"])),
                 LIST + "/a-1": (200, offer(ident="11")), LIST + "/b-2": (200, offer(ident="12"))}
        _, recs, _, asked = self._run(m, pages, limit=1)
        self.assertEqual(len(recs), 1)
        self.assertNotIn(LIST + "/b-2", asked)


if __name__ == "__main__":
    unittest.main()
