"""senejobs.py reads SeneJobs category by category (#2922).

Measured 2026-12-26: `/recherche-par-categories.html` links 16 `categorie-<name>-<n>.html`; one
category page holds `<div class="job-wrap">` cards (link `emploi-<slug>-<id>.html`, `<h3>` title,
«Publié le DD-MM-YYYY», place and contract in `<strong>`) and a «Localité» facet «Dakar (1)».
The fixtures are INVENTED on that shape.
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

INDEX = "https://www.senejobs.com/recherche-par-categories.html"
C1 = "https://www.senejobs.com/categorie-exemple-1.html"
C2 = "https://www.senejobs.com/categorie-autre-exemple-2.html"


def index(*names):
    links = "".join(f'<a href="{n}" class="x">{n}</a>' for n in names)
    return f"<html><body>{links}</body></html>"


def card(n, title="Agent d'exemple", link=True):
    head = (f'<a class="results-job-title-link custom-color" href="emploi-agent-exemple-{n}.html">'
            f'<h3 class="no-margin results-job-title">{title}</h3></a>' if link else f"<h3>{title}</h3>")
    return (f'<div class="job-wrap"> <div class="row"><div class="col-sm-12">{head}Publié le 10-12-2026<br/>'
            f'<div class="row results-highlight"><div class="col-md-6"><img alt="location"/> <strong>Dakar</strong></div>'
            f'<div class="col-md-6"><img alt="time"/> <strong>CDD</strong></div></div>'
            f'<div class="results-job-description">Missions …</div></div> </div> </div>')


def cat(cards, counted=None):
    n = len(cards) if counted is None else counted
    facet = ('<div class="block-wrap3"> <h4 class="aside-header"> Localité </h4> <hr/> '
             f'<a href="index.php?x" class="custom-color aside-link"> Dakar ({n}) </a> <br/> '
             '<div class="clearfix"></div> <br/> </div>')
    sub = '<a class="sub-cat-result" href="categorie-exemple-sous-1-1.html">sous</a>'
    return f'<html><body>{sub}{"".join(cards)}<div class="col-md-4">{facet}</div></body></html>'


class SeneJobs(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2922_sj", os.path.join(SCRIPTS, "senejobs.py"))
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

    def test_every_category_is_read_and_an_offer_kept_once(self):
        m = self._m()
        pages = {INDEX: (200, index("categorie-exemple-1.html", "categorie-autre-exemple-2.html",
                                    "categorie-exemple-sous-1-1.html")),
                 C1: (200, cat([card(11), card(12)])), C2: (200, cat([card(12)]))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [INDEX, C1, C2])
        self.assertEqual([(r["ledger_id"], r["location"], r["contract"], r["posted"]) for r in recs], [
            ("senejobs:11", "Dakar", "CDD", "2026-12-10"), ("senejobs:12", "Dakar", "CDD", "2026-12-10")])
        self.assertEqual(recs[0]["url"], "https://www.senejobs.com/emploi-agent-exemple-11.html")
        self.assertIn("2 distinct offer(s) on 2 category page(s)", err)

    def test_fewer_cards_than_the_facet_counts_is_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {INDEX: (200, index("categorie-exemple-1.html")), C1: (200, cat([card(11)], counted=4))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 card(s) against its own «Localité» count of 4", err)

    def test_a_category_that_fails_is_partial_and_the_rest_is_read(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {INDEX: (200, index("categorie-exemple-1.html", "categorie-autre-exemple-2.html")),
                                         C2: (200, cat([card(21)]))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["21"])
        self.assertIn("answered HTTP 404", err)

    def test_a_card_with_no_link_is_partial(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {INDEX: (200, index("categorie-exemple-1.html")),
                                         C1: (200, cat([card(11, link=False), card(12)], counted=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["12"])

    def test_an_index_with_no_category_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {INDEX: (200, "<html><body>Rien</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("misreading", err)

    def test_an_index_that_fails_is_broken(self):
        m = self._m()
        rc, _, _, _ = self._run(m, {INDEX: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {INDEX: (200, index("categorie-exemple-1.html")),
                                      C1: (200, cat([card(11, title="Vendeuse rh@example.org")]))})
        self.assertNotIn("rh@example.org", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {INDEX: (200, index("categorie-exemple-1.html")), C1: (200, cat([card(11)]))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {INDEX: (200, index("categorie-exemple-1.html")),
                                      C1: (200, cat([card(11), card(12)]))}, limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
