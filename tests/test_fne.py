"""fne.py reads Cameroon's public employment service from its sitemap and one JobPosting per offer page (#2533).

Measured LIVE 2026-12-19: `/offres` stated «51 offres disponibles», `sitemap.xml` listed 51
`/offre/<reference>`, and each page carried one JobPosting whose `title` was the job LEVEL while the
`<h1>` named the post. The pages below are INVENTED on that shape.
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

LIST = "https://fnecm.org/offres"
SITEMAP = "https://fnecm.org/sitemap.xml"


def offer(n):
    return f"https://fnecm.org/offre/EX-OE-2026-{n:06d}"


def listing(count):
    return 200, f"<html><body><p><strong>{count}</strong> offres disponibles · 9 postes</p></body></html>"


def sitemap(ns):
    locs = "".join(f"<url><loc>{offer(n)}</loc><lastmod>2026-12-14</lastmod></url>" for n in ns)
    return 200, f'<?xml version="1.0"?><urlset><url><loc>https://fnecm.org/offres</loc></url>{locs}</urlset>'


def page(n, closes="2026-12-22T00:00:00+01:00", h1=None, level="Cadre"):
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": level, "description": "Texte jamais porté.",
          "identifier": {"@type": "PropertyValue", "name": "FNE", "value": f"EX-OE-2026-{n:06d}"},
          "datePosted": "2026-12-14", "validThrough": closes,
          "hiringOrganization": {"@type": "Organization", "name": "Fonds National de l'Emploi (FNE)"},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "DOUALA", "addressCountry": "CM"}},
          "employmentType": "FULL_TIME", "totalJobOpenings": 2}
    return 200, (f'<html><head><script type="application/ld+json">{json.dumps(jp)}</script></head>'
                 f'<body><h1 class="t">{h1 if h1 is not None else f"Technicien exemple {n}"}</h1></body></html>')


class Fne(unittest.TestCase):

    def _m(self):
        spec = importlib.util.spec_from_file_location("_t2533_fne", os.path.join(SCRIPTS, "fne.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _run(self, m, pages, limit=None, today="2026-12-19"):
        asked = []

        def get(url):
            asked.append(url)
            return pages.get(url, (404, ""))
        out, err = io.StringIO(), io.StringIO()
        rc = None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_jobs(argparse.Namespace(limit=limit), get=get, today=today)
            except SystemExit as e:
                rc = e.code
        rows = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        return rc, rows, err.getvalue(), asked

    def _site(self, ns, count=None, **over):
        p = {LIST: listing(len(ns) if count is None else count), SITEMAP: sitemap(ns)}
        p.update({offer(n): page(n) for n in ns})
        p.update(over)
        return p

    def test_every_sitemap_offer_is_read_against_the_stated_count(self):
        m = self._m()
        rc, rows, err, asked = self._run(m, self._site([1, 2, 3]))
        self.assertIsNone(rc, err)
        self.assertEqual(asked, [LIST, SITEMAP, offer(1), offer(2), offer(3)])
        self.assertEqual(len(rows), 3)
        self.assertIn("states 3 offres disponibles — the sitemap lists as many", err)

    def test_a_count_that_differs_is_said(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, self._site([1, 2], count=5))
        self.assertIsNone(rc, err)
        self.assertIn("the sitemap lists **2**", err)

    def test_the_title_is_the_heading_and_the_postings_title_is_the_level(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, self._site([7]))
        r = rows[0]
        self.assertEqual((r["title"], r["level"], r["id"], r["ledger_id"], r["url"]),
                         ("Technicien exemple 7", "Cadre", "EX-OE-2026-000007", "fne:EX-OE-2026-000007", offer(7)))
        self.assertEqual((r["employer"], r["place"], r["country"], r["positions"], r["posted"], r["closes"], r["employment_type"]),
                         (None, "DOUALA", "CM", 2, "2026-12-14", "2026-12-22", "FULL_TIME"))
        self.assertNotIn("jamais", json.dumps(r, ensure_ascii=False))

    def test_the_last_day_is_read_in_cameroons_time(self):
        m = self._m()
        self.assertEqual(m.local_day("2026-12-22T00:00:00+01:00"), "2026-12-22")
        self.assertEqual(m.local_day("2026-12-21T23:30:00Z"), "2026-12-22")
        self.assertIsNone(m.local_day("demain"))

    def test_a_past_last_day_is_not_emitted_and_today_is(self):
        m = self._m()
        pages = self._site([1, 2], **{offer(1): page(1, closes="2026-12-18T00:00:00+01:00"),
                                      offer(2): page(2, closes="2026-12-19T00:00:00+01:00")})
        rc, rows, err, _ = self._run(m, pages)
        self.assertEqual([r["id"] for r in rows], ["EX-OE-2026-000002"])
        self.assertIn("1 past their `validThrough`", err)

    def test_a_contact_in_the_heading_is_withheld_and_declared(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, self._site([1], **{offer(1): page(1, h1="Chauffeur — appeler +237 6 99 00 00 00")}))
        r = rows[0]
        self.assertNotIn("99 00", r["title"])
        self.assertIn("[telephone withheld]", r["title"])
        self.assertTrue(r["contacts_withheld"])
        clean = self._run(m, self._site([2]))[1][0]
        self.assertNotIn("contacts_withheld", clean)

    def test_a_page_without_heading_or_posting_is_partial(self):
        m = self._m()
        pages = self._site([1, 2, 3], **{offer(2): page(2, h1=""), offer(3): (200, "<html><h1>x</h1></html>")})
        rc, rows, err, _ = self._run(m, pages)
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 1)
        self.assertIn("2 offer page(s) with no readable", err)

    def test_an_offer_page_that_fails_is_partial(self):
        m = self._m()
        rc, rows, err, _ = self._run(m, self._site([1, 2], **{offer(2): (500, "")}))
        self.assertEqual(rc, m.EXIT_PARTIAL)
        self.assertEqual(len(rows), 1)

    def test_a_list_or_sitemap_that_fails_is_broken(self):
        m = self._m()
        for over in ({LIST: (503, "")}, {SITEMAP: (503, "")}):
            rc, rows, err, _ = self._run(m, self._site([1], **over))
            self.assertEqual(rc, m.EXIT_BROKEN, over)
        # a stated zero must not hide a sitemap that failed: only the sitemap's own check can say so
        rc, rows, err, _ = self._run(m, self._site([], count=0, **{SITEMAP: (503, "")}))
        self.assertEqual(rc, m.EXIT_BROKEN)

    def test_an_empty_sitemap_with_offers_stated_is_broken_and_a_stated_zero_is_not(self):
        m = self._m()
        rc, _, _, _ = self._run(m, self._site([], count=4))
        self.assertEqual(rc, m.EXIT_BROKEN)
        rc, rows, err, _ = self._run(m, self._site([], count=0))
        self.assertIsNone(rc, err)
        self.assertEqual(rows, [])

    def test_only_the_list_the_sitemap_and_offer_pages_are_ever_sent(self):
        m = self._m()
        for ok in (LIST, SITEMAP, offer(3)):
            self.assertTrue(m.is_ours(ok), ok)
        m.robots_allowed = lambda host, path: self.fail("the guard must refuse before the rules are asked")
        for url in ("https://fnecm.org/api/offres", "https://fnecm.org/offres?page=2", "https://fnecm.org/offre/x/postuler",
                    "http://fnecm.org/offres", "https://emploi.fnecm.org/offres", "https://fnecm.org/cvtheque"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(url)
            self.assertEqual(e.exception.code, m.EXIT_REFUSED, url)

    def test_a_refused_path_is_never_asked(self):
        m = self._m()
        m.robots_allowed = lambda host, path: {"allowed": False, "reason": "Disallow"}
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            m.fetch(LIST)
        self.assertEqual(e.exception.code, m.EXIT_REFUSED)


if __name__ == "__main__":
    unittest.main()
