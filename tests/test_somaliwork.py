"""`somaliwork.py` (#2775): an invented home page, sitemap and job pages in the site's form. No test reaches the network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
HOME, SITEMAP = "https://somaliwork.info/", "https://somaliwork.info/sitemap.xml"
A, B, C = "a" * 24, "b" * 24, "c" * 24


def load():
    spec = importlib.util.spec_from_file_location("_t_somaliwork", os.path.join(SCRIPTS, "somaliwork.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: dt.date(2026, 12, 23)
    return mod


def home(*counts):
    return "".join(f'<a href="/jobs?category=C{i}" class="x"><span>C{i}</span> <span>{n} open job{"s" if n != 1 else ""}</span></a>'
                   for i, n in enumerate(counts))


def sitemap(*ids):
    return "<urlset>" + "".join(f"<url><loc>https://somaliwork.info/jobs/{i}</loc></url>" for i in ids) + \
        "<url><loc>https://somaliwork.info/jobs</loc></url><url><loc>https://somaliwork.info/about</loc></url></urlset>"


def job(i, title="Inventado Officer", posted="2026-11-11T11:43:24.704Z", until=None, org="Inventada NGO"):
    p = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "datePosted": posted,
         "employmentType": "CONTRACTOR", "industry": "NGO & Development", "description": "long",
         "hiringOrganization": {"@type": "Organization", "name": org},
         "jobLocation": {"@type": "Place", "address": {"addressLocality": "Bardera, Gedo", "addressCountry": "SO"}},
         "url": f"https://somaliwork.info/jobs/{i}"}
    if until:
        p["validThrough"] = until
    return f'<script type="application/ld+json">{json.dumps(p)}</script>'


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        asked = []
        m.request = lambda url: (asked.append(url), pages.get(url, (404, "")))[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def jp(self, i):
        return f"https://somaliwork.info/jobs/{i}"

    def test_every_job_page_of_the_sitemap_by_its_posting_the_expired_apart_the_platform_not_an_employer(self):
        pages = {HOME: (200, home(2, 0, 1)), SITEMAP: (200, sitemap(A, B, C)),
                 self.jp(A): (200, job(A)), self.jp(B): (200, job(B, until="2026-12-01")),
                 self.jp(C): (200, job(C, "Old One", posted="2026-09-01T00:00:00Z", org="somaliwork main"))}
        recs, err, rc, asked = self.run_list(pages)
        self.assertEqual((rc, asked), (0, [HOME, SITEMAP, self.jp(A), self.jp(B), self.jp(C)]), err)
        self.assertEqual(recs[0], {"source": "somaliwork", "country": "SO", "ledger_id": f"somaliwork:{A}", "id": A,
                                   "url": self.jp(A), "title": "Inventado Officer", "company": "Inventada NGO",
                                   "location": "Bardera, Gedo", "employment_type": "CONTRACTOR",
                                   "category": "NGO & Development", "posted": "2026-11-11", "valid_through": None})
        self.assertEqual([(r["id"], r["company"]) for r in recs], [(A, "Inventada NGO"), (C, None)])
        self.assertIn("3 job page(s) in the sitemap, the home page's categories state 3 open — equal. 2 emitted "
                      "(1 with no closing date and posted more than 60 days ago, likely stale), 1 past", err)

    def test_a_count_that_differs_a_page_without_posting_a_failed_page_or_no_count_is_partial(self):
        base = {HOME: (200, home(1)), SITEMAP: (200, sitemap(A)), self.jp(A): (200, job(A))}
        self.assertEqual(self.run_list(dict(base, **{HOME: (200, home(4))}))[2], 6)
        self.assertEqual(self.run_list(dict(base, **{self.jp(A): (200, "<p>no posting</p>")}))[2], 6)
        self.assertEqual(self.run_list(dict(base, **{self.jp(A): (500, "")}))[2], 6)
        recs, err, rc, asked = self.run_list(dict(base, **{HOME: (200, "<p>nothing</p>")}))
        self.assertEqual((recs, rc, asked), ([], 6, [HOME]))
        self.assertIn("INDETERMINATE", err)

    def test_the_list_page_and_the_api_are_never_asked(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://somaliwork.info/jobs", "https://somaliwork.info/api/jobs", "https://somaliwork.info/jobs/abc",
                    self.jp(A) + "?x=1", "http://somaliwork.info/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
