"""taf4all.py reads Taf4All's Congo-Brazzaville list (#2947).

Measured 2026-12-26 on `/emploi/congo-brazzaville`: `__NEXT_DATA__` with `pageProps.total` 349,
`nbPages` 4 and 100 `jobs` (`id`, `title`, `company`, `city`, `published_at`, `scraped_at`,
`expires_at`), each linked as `/offre/<id>-<slug>`, and `?page=N` links. The fixtures are
INVENTED on that shape: no title, company, city or id is copied from the page.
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

LIST = "https://www.taf4all.fr/emploi/congo-brazzaville"
NOW = datetime.datetime(2026, 12, 26, 12, 0, tzinfo=datetime.timezone.utc)


def job(num, title="Agent d'exemple", company="Société Exemple", city="Brazzaville",
        published="2026-12-20T08:00:00.000Z", expires="2027-01-10T23:59:00.000Z"):
    return {"id": num, "title": title, "title_en": "x", "company": company, "location": "Congo-Brazzaville",
            "city": city, "country": "Congo-Brazzaville", "published_at": published,
            "scraped_at": published, "expires_at": expires}


def page(jobs, total=None, next_page=None, link=True):
    pp = {"country": "Congo-Brazzaville", "slug": "congo-brazzaville", "jobs": jobs, "notFound": False,
          "total": len(jobs) if total is None else total, "page": 1, "nbPages": 1}
    data = {"props": {"pageProps": pp}, "page": "/emploi/[pays]"}
    anchors = "".join(f'<a href="/offre/{j["id"]}-agent-exemple">x</a>' for j in jobs) if link else ""
    nav = f'<a href="/emploi/congo-brazzaville?page={next_page}">{next_page}</a>' if next_page else ""
    return (f'<html><body>{anchors}{nav}<script id="__NEXT_DATA__" type="application/json">'
            f'{json.dumps(data)}</script></body></html>')


class Taf4All(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2947_taf4all", os.path.join(SCRIPTS, "taf4all.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None, max_pages=None):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(country="congo-brazzaville", limit=limit, max_pages=max_pages),
                           get, now=NOW)
            except SystemExit as e:
                rc = e.code
        return rc, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), asked

    def test_two_pages_then_stop_when_no_next_page_is_linked(self):
        m = self._m()
        pages = {LIST: (200, page([job(11), job(12, city="Pointe-Noire")], total=3, next_page=2)),
                 LIST + "?page=2": (200, page([job(13, company="Autre Exemple")], total=3))}
        rc, recs, err, asked = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, LIST + "?page=2"])
        self.assertEqual([(r["ledger_id"], r["employer"], r["location"], r["posted"], r["closes"], r["country"])
                          for r in recs], [
            ("taf4all:11", "Société Exemple", "Brazzaville", "2026-12-20", "2027-01-10", "CG"),
            ("taf4all:12", "Société Exemple", "Pointe-Noire", "2026-12-20", "2027-01-10", "CG"),
            ("taf4all:13", "Autre Exemple", "Brazzaville", "2026-12-20", "2027-01-10", "CG")])
        self.assertEqual(recs[0]["url"], "https://www.taf4all.fr/offre/11-agent-exemple")
        self.assertTrue(all(r["aggregated"] for r in recs))
        self.assertIn("3 read on 2 list page(s) against 3 stated", err)

    def test_a_job_past_its_expiry_is_not_emitted(self):
        m = self._m()
        pages = {LIST: (200, page([job(11, expires="2026-12-26T11:59:00.000Z"),
                                   job(12, expires="2026-12-26T12:01:00.000Z")]))}
        rc, recs, err, _ = self._run(m, pages)
        self.assertIsNone(rc, err)
        self.assertEqual([r["id"] for r in recs], ["12"])
        self.assertIn("1 past their `expires_at`", err)

    def test_a_job_not_linked_on_the_page_is_partial(self):
        m = self._m()
        body = page([job(11), job(12)], link=False).replace("<body>", '<body><a href="/offre/12-x">x</a>')
        rc, recs, err, _ = self._run(m, {LIST: (200, body)})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual([r["id"] for r in recs], ["12"])
        self.assertIn("1 job(s) with no title or no link", err)

    def test_fewer_jobs_than_stated_by_more_than_a_page_is_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, page([job(11)], total=1 + m.PER_PAGE + 1))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertIn("1 jobs read against 102 stated", err)

    def test_a_shortfall_within_one_page_is_not_partial(self):
        m = self._m()
        rc, _, err, _ = self._run(m, {LIST: (200, page([job(11)], total=1 + m.PER_PAGE))})
        self.assertIsNone(rc, err)

    def test_the_page_cap_is_partial(self):
        m = self._m()
        pages = {m.page_url("congo-brazzaville", n): (200, page([job(n)], total=99, next_page=n + 1))
                 for n in range(1, 5)}
        rc, recs, err, asked = self._run(m, pages, max_pages=3)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 3)
        self.assertNotIn(m.page_url("congo-brazzaville", 4), asked)
        self.assertIn("page cap 3 reached", err)

    def test_a_first_page_with_no_job_is_a_misreading(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, "<html><body>Rien</body></html>")})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(recs, [])
        self.assertIn("misreading", err)

    def test_a_first_page_that_fails_is_broken(self):
        m = self._m()
        rc, recs, _, _ = self._run(m, {LIST: (503, "")})
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_a_second_page_that_fails_is_partial_and_page_one_is_kept(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([job(11)], total=2, next_page=2))})
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(recs), 1)
        self.assertIn("list page 2 answered 404", err)

    def test_a_contact_in_the_title_is_withheld_and_declared(self):
        m = self._m()
        rc, recs, err, _ = self._run(m, {LIST: (200, page([job(11, title="Chauffeur, appeler +242 06 123 4567")]))})
        self.assertIsNone(rc, err)
        self.assertNotIn("4567", recs[0]["title"])
        self.assertTrue(recs[0]["contacts_withheld"])

    def test_a_title_with_no_contact_declares_nothing(self):
        m = self._m()
        _, recs, _, _ = self._run(m, {LIST: (200, page([job(11)]))})
        self.assertNotIn("contacts_withheld", recs[0])

    def test_limit_stops_the_walk(self):
        m = self._m()
        pages = {LIST: (200, page([job(11), job(12)], total=3, next_page=2)),
                 LIST + "?page=2": (200, page([job(13)], total=3))}
        rc, recs, _, asked = self._run(m, pages, limit=1)
        self.assertIsNone(rc)
        self.assertEqual(len(recs), 1)
        self.assertEqual(asked, [LIST])


if __name__ == "__main__":
    unittest.main()
