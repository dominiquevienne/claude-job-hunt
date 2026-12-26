"""emploipartner.py reads the offers of EmploiPartner's declared jobs sitemap (#2930).

Measured 2026-12-26: `sitemap.xml` (declared in robots.txt) is an index naming
`sitemap.jobs.xml`, which lists 300 `<url>` with `/fr/jobs/<id>/<slug>` and `<lastmod>`. The
fixtures are INVENTED on that shape.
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

INDEX = "https://www.emploipartner.com/sitemap.xml"
JOBS = "https://www.emploipartner.com/sitemap.jobs.xml"


def index(*maps):
    return ('<?xml version="1.0"?><sitemapindex>' +
            "".join(f"<sitemap><loc>{u}</loc></sitemap>" for u in maps) + "</sitemapindex>")


def urlset(*locs):
    return ('<?xml version="1.0"?><urlset>' +
            "".join(f"<url>\n <loc>{u}</loc>\n <lastmod>2026-12-24</lastmod>\n</url>" for u in locs) + "</urlset>")


def offer(n, slug="agent-d-exemple"):
    return f"https://www.emploipartner.com/fr/jobs/{n}/{slug}"


class EmploiPartner(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2930_ep", os.path.join(SCRIPTS, "emploipartner.py"))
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

    def test_only_the_jobs_sitemap_is_read_and_each_offer_once(self):
        m = self._m()
        pages = {INDEX: (200, index("https://www.emploipartner.com/sitemap.static.xml", JOBS,
                                    "https://www.emploipartner.com/sitemap.companies.xml")),
                 JOBS: (200, urlset(offer(11), offer(12, "commercial-18"), offer(11)))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [INDEX, JOBS])
        self.assertEqual([(r["ledger_id"], r["title"], r["changed"], r["title_from_address"]) for r in recs], [
            ("emploipartner:11", "agent d exemple", "2026-12-24", True),
            ("emploipartner:12", "commercial", "2026-12-24", True)])
        self.assertEqual(recs[0]["country"], "DZ")

    def test_an_address_that_is_not_an_offer_is_never_emitted(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {INDEX: (200, index(JOBS)),
                                         JOBS: (200, urlset("https://www.emploipartner.com/fr/cv/77/un-profil", offer(11)))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["11"])
        self.assertIn("1 entr(y/ies) not an offer address", err)

    def test_a_jobs_sitemap_that_fails_is_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {INDEX: (200, index(JOBS))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("answered HTTP 404", err)

    def test_an_index_with_no_jobs_sitemap_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {INDEX: (200, index("https://www.emploipartner.com/sitemap.blog.xml"))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("no jobs sitemap", err)

    def test_an_empty_jobs_sitemap_is_a_misreading(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {INDEX: (200, index(JOBS)), JOBS: (200, urlset())})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("no entry", err)

    def test_an_index_that_fails_is_broken(self):
        m = self._m()
        rc, _, _, _ = self._run(m, {INDEX: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_slug_that_is_only_a_number_keeps_it(self):
        m = self._m()
        self.assertEqual(m.words("42"), "42")
        self.assertEqual(m.words("ingenieur-3d-7"), "ingenieur 3d")

    def test_limit(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {INDEX: (200, index(JOBS)), JOBS: (200, urlset(offer(11), offer(12)))}, limit=1)
        self.assertEqual(len(recs), 1)


if __name__ == "__main__":
    unittest.main()
