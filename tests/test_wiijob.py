"""wiijob.py reads WiiJob's public list of offers (#2948).

Measured 2026-12-26 on the one page: WordPress (Superio theme, `job_listing`), «1 – 10 des 18
résultats», 10 `<article id="post-<id>" class="… job_listing …" data-latitude=…>` with a title
link `/offre-emploi/<slug>/`, an optional `category-job` block, a `job-location` block and a
`type-job` contract; a link to `page/2/`; every place Dakar. The fixtures are INVENTED on that
shape: no title, slug or post id is copied from the page.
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

LIST = "https://wiijob.com/offres-emploi/"


def art(pid, title="Agent d'exemple", trade="Exemple", place="Dakar", contract="CDD", link=True):
    head = (f'<h2 class="job-title"><a href="https://wiijob.com/offre-emploi/exemple-{pid}/" rel="bookmark">{title}</a></h2>'
            if link else f'<h2 class="job-title">{title}</h2>')
    cat = (f'<div class="category-job"> <i class="x"></i> <a href="https://wiijob.com/offres-emploi-metier/x/" '
           f'style="">{trade}</a> </div>' if trade is not None else '<div class="category-job"> <i class="x"></i> </div>')
    return (f'<article id="post-{pid}" class="map-item layout-job job-list v2 post-{pid} job_listing type-job_listing '
            f'status-publish" data-latitude="" data-img="x"><div class="clearfix"><div class="job-list-content">'
            f'<div class="title-wrapper">{head}</div><div class="job-metas">{cat}<div class="job-location"> '
            f'<i class="x"></i> <a href="https://wiijob.com/offres-emploi-localisation/x/">{place}</a> </div></div></div></div>'
            f'<div class="job-metas-bottom"><div class="job-type with-title"><a class="type-job" href="x" '
            f'style="x">{contract}</a></div></div></article>')


def page(arts, total, next_n=None):
    nxt = f'<a href="https://wiijob.com/offres-emploi/page/{next_n}/">{next_n}</a>' if next_n else ""
    return (f'<html><body><div>Afficher <span>1</span> – <span>10</span> des {total} résultats</div>'
            f'{"".join(arts)}<nav>{nxt}</nav></body></html>')


class WiiJob(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2948_wiijob", os.path.join(SCRIPTS, "wiijob.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None):
        out, err, asked = io.StringIO(), io.StringIO(), []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_every_article_becomes_a_record(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([art(11), art(12, trade=None, contract="Stage")], 2))})
        self.assertIsNone(rc, err)
        self.assertEqual([(r["ledger_id"], r["country"], r["location"], r["trade"], r["contract"]) for r in recs], [
            ("wiijob:11", "SN", "Dakar", "Exemple", "CDD"), ("wiijob:12", "SN", "Dakar", None, "Stage")])
        self.assertEqual(recs[0]["url"], "https://wiijob.com/offre-emploi/exemple-11/")
        self.assertIsNone(recs[0]["employer"])

    def test_a_category_block_with_no_link_does_not_borrow_the_place(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([art(11, trade=None, place="Ville-Exemple")], 1))})
        self.assertIsNone(recs[0]["trade"])
        self.assertEqual(recs[0]["location"], "Ville-Exemple")

    def test_a_place_outside_senegal_leaves_the_country_null(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([art(11, place="Kinshasa")], 1))})
        self.assertIsNone(recs[0]["country"])
        self.assertEqual(recs[0]["location"], "Kinshasa")

    def test_the_next_page_is_followed_only_when_linked(self):
        m = self._m()
        p2 = "https://wiijob.com/offres-emploi/page/2/"
        rc, recs, err, asked = self._run(m, {LIST: (200, page([art(11)], 2, next_n=2)),
                                             p2: (200, page([art(12)], 2))})
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, p2])
        self.assertEqual([r["id"] for r in recs], ["11", "12"])
        self.assertIn("on 2 page(s) against 2 stated", err)

    def test_a_pager_that_links_the_last_page_first_still_leads_to_the_next(self):
        m = self._m()
        p2, p5 = "https://wiijob.com/offres-emploi/page/2/", "https://wiijob.com/offres-emploi/page/5/"
        first = page([art(11)], 2, next_n=2).replace("<nav>", f'<nav><a href="{p5}">5</a>')
        rc, recs, err, asked = self._run(m, {LIST: (200, first), p2: (200, page([art(12)], 2))})
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, p2])

    def test_fewer_offers_than_stated_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([art(11)], 18))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 offer(s) read against 18 stated", err)

    def test_a_linked_page_that_fails_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([art(11)], 2, next_n=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("page 2", err)

    def test_the_page_cap_is_partial(self):
        m = self._m()
        pages = {LIST: (200, page([art(1)], 99, next_n=2))}
        for n in range(2, m.PAGE_CAP + 2):
            pages[f"https://wiijob.com/offres-emploi/page/{n}/"] = (200, page([art(n)], 99, next_n=n + 1))
        rc, recs, err, asked = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(asked), m.PAGE_CAP)
        self.assertIn("page cap", err)

    def test_an_article_with_no_title_link_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([art(11, link=False), art(12)], 2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["12"])

    def test_a_first_page_with_no_article_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, "<html><body>Rien</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, _, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([art(11, title="Chauffeur — rh@example.org")], 1))})
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([art(11)], 1))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([art(11), art(12)], 2))}, limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
