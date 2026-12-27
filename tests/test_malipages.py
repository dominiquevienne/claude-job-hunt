"""malipages.py reads Malipages' job offers by contract type, through the declared sitemap (#2940).

Measured 2026-12-26: `sitemap_index.xml` names `job_listing_type-sitemap.xml`, which names
`/type-emplois/{avis-de-formation,cdd,stage}/`; `/type-emplois/cdd/` states «2275 offres
trouvées», ten `<li class="list-item … job_listing … status-…">` cards (9 `status-expired`), and
links `page/2/`. The fixtures are INVENTED on that shape.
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

B = "https://www.malipages.com"
INDEX, TYPES = f"{B}/sitemap_index.xml", f"{B}/job_listing_type-sitemap.xml"
CDD, STAGE, FORMATION = f"{B}/type-emplois/cdd/", f"{B}/type-emplois/stage/", f"{B}/type-emplois/avis-de-formation/"
TODAY = datetime.date(2026, 12, 26)


def locs(*u):
    return "<urlset>" + "".join(f"<url><loc>{x}</loc></url>" for x in u) + "</urlset>"


def card(slug, status="publish", title="Agent d'exemple", company="Société Exemple", deadline="15/01/2027"):
    return (f'<li class="list-item item_number_1 post-1 job_listing type-job_listing status-{status} hentry '
            f'job-type-cdd" data-longitude=""> <div class="list-item-main-info"> '
            f'<p class="list-item-title"> <a href="{B}/emplois/{slug}/">{title}</a> </p> '
            f'<div class="list-item-meta"> <span class="list-item-tag item-badge job-type-cdd">CDD</span> '
            f'<span class="list-item-company">{company}</span> </div> </div> '
            f'<div class="list-item-secondary-info"> <p class="list-item-location">Bamako</p> '
            f'<time class="list-item-time" datetime="2026-12-23T17:15:00+00:00"><time datetime="2026-12-23">'
            f'Publié le 23/12/2026</time></time> <time class="list-item-expires">Date limite: {deadline}</time> </div> </li>')


def page(cards, total=2275, nxt=None):
    return (f'<html><body><p>{total} offres trouvées</p><ul class="job_listings item-listing">{"".join(cards)}</ul>'
            + (f'<a href="{nxt}">2</a>' if nxt else "") + "</body></html>")


def site(cdd_pages, stage=None):
    pages = {INDEX: (200, f"<sitemapindex><sitemap><loc>{B}/post-sitemap.xml</loc></sitemap>"
                          f"<sitemap><loc>{TYPES}</loc></sitemap></sitemapindex>"),
             TYPES: (200, locs(FORMATION, CDD, STAGE)),
             STAGE: (200, page(stage or [card("stagiaire-exemple", title="Stagiaire")], total=40))}
    pages.update(cdd_pages)
    return pages


class Malipages(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2940_mp", os.path.join(SCRIPTS, "malipages.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, n=3, limit=None):
        out, err, asked = io.StringIO(), io.StringIO(), []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(pages=n, limit=limit), get, TODAY)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_types_read_training_notices_skipped_expired_left_out(self):
        m = self._m()
        rc, recs, err, asked = self._run(m, site({CDD: (200, page([card("directeur-exemple", title="Directeur"),
                                                                   card("ancien-poste", status="expired")]))}))
        self.assertIsNone(rc, err)
        self.assertNotIn(FORMATION, asked)
        self.assertEqual([r["ledger_id"] for r in recs], ["malipages:directeur-exemple", "malipages:stagiaire-exemple"])
        r = recs[0]
        self.assertEqual((r["employer"], r["location"], r["contract"], r["posted"], r["closes"], r["country"]),
                         ("Société Exemple", "Bamako", "CDD", "2026-12-23", "2027-01-15", "ML"))
        self.assertIn("cdd 2275, stage 40 stated", err)
        self.assertIn("1 expired", err)

    def test_a_published_card_past_its_deadline_is_left_out(self):
        m = self._m()
        _, recs, err, _ = self._run(m, site({CDD: (200, page([card("vieux", deadline="20/12/2026")]))}))
        self.assertNotIn("malipages:vieux", [r["ledger_id"] for r in recs])

    def test_the_next_page_is_followed_only_when_linked_and_within_pages(self):
        m = self._m()
        p2 = f"{CDD}page/2/"
        pages = site({CDD: (200, page([card("a")], nxt=p2)), p2: (200, page([card("b")], nxt=f"{CDD}page/3/"))})
        _, recs, _, asked = self._run(m, pages, n=2)
        self.assertEqual(asked.count(p2), 1)
        self.assertNotIn(f"{CDD}page/3/", asked)
        self.assertEqual([r["id"] for r in recs][:2], ["a", "b"])

    def test_a_far_page_link_is_not_a_next_page(self):
        m = self._m()
        _, _, _, asked = self._run(m, site({CDD: (200, page([card("a")], nxt=f"{CDD}page/9/"))}))
        self.assertNotIn(f"{CDD}page/9/", asked)

    def test_an_offer_on_two_types_is_emitted_once(self):
        m = self._m()
        _, recs, _, _ = self._run(m, site({CDD: (200, page([card("a")]))}, stage=[card("a")]))
        self.assertEqual([r["id"] for r in recs], ["a"])

    def test_a_type_page_that_fails_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, site({CDD: (503, "")}))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["stagiaire-exemple"])
        self.assertIn("answered HTTP 503", err)

    def test_a_first_page_with_no_card_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, site({CDD: (200, page([]))}))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("no card on the first page", err)

    def test_a_card_with_no_title_link_is_partial(self):
        m = self._m()
        bad = card("x").replace('<p class="list-item-title">', '<p class="other">')
        rc, _, err, _ = self._run(m, site({CDD: (200, page([bad, card("a")]))}))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 card(s) with no title link", err)

    def test_no_type_named_is_a_misreading(self):
        m = self._m()
        pages = site({})
        pages[TYPES] = (200, locs(FORMATION))
        rc, _, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("no contract-type page", err)

    def test_an_index_that_fails_is_broken(self):
        m = self._m()
        rc, _, _, _ = self._run(m, {INDEX: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_company_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _, _ = self._run(m, site({CDD: (200, page([card("a", company="rh@example.org")]))}))
        self.assertNotIn("rh@example.org", json.dumps(recs[0]))
        self.assertTrue(recs[0]["contacts_withheld"])
        self.assertNotIn("contacts_withheld", recs[1])

    def test_limit(self):
        m = self._m()
        _, recs, _, _ = self._run(m, site({CDD: (200, page([card("a"), card("b")]))}), limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
