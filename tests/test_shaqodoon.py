"""`shaqodoon.py` (#2777): invented list pages in the site's Jobmonster form. No test here reaches the network."""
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
LIST = "https://shaqodoon.net/jobs/"


def load():
    spec = importlib.util.spec_from_file_location("_t_shaqodoon", os.path.join(SCRIPTS, "shaqodoon.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: dt.date(2026, 12, 23)
    return mod


def art(slug, title, closes="03/01/2027"):
    u = f"https://shaqodoon.net/jobs/{slug}/"
    return (f'<article class="loadmore-item noo_job style-1 post-1 type-noo_job" data-url="{u}"> '
            f'<h3 class="loop-item-title"> <a href="{u}">{title}</a> </h3> <p class="content-meta"><span class="job-company" > '
            f'<a href="https://shaqodoon.net/companies/x/"><span >Inventada NGO</span></a> </span> '
            f'<span itemprop="jobLocation" class="job-location"> <a href="/job-location/baidoa/"><em>Baidoa</em></a> </span> '
            f'<span class="job-date"><time class="entry-date" datetime="2026-12-22T17:18:01+03:00"> '
            f'<span class="job-date__posted" > 22/12/2026 </span> <span class="job-date__closing" > - {closes} </span> '
            f'</time></span></p></article>\n')


def page(n, last, *arts):
    pager = "".join(f'<a href="https://shaqodoon.net/jobs/page/{k}/">{k}</a>' for k in range(2, last + 1))
    return f'<div class="noo-job-list-count"><span> Showing 1&ndash;10 of {n} jobs </span></div>' + "".join(arts) + pager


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

    def test_every_page_of_the_pager_the_closed_apart_and_the_count_compared(self):
        p1 = page(12, 2, *[art(f"job-{i}", f"Job {i}") for i in range(9)], art("old-one", "Old One", "20/12/2026"))
        p2 = "<p>Showing 11&ndash;12 of 12 jobs</p>" + art("job-10", "Job 10") + art("job-11", "Job 11") + art("job-0", "dup")
        recs, err, rc, asked = self.run_list({LIST: (200, p1), "https://shaqodoon.net/jobs/page/2/": (200, p2)})
        self.assertEqual((rc, asked), (0, [LIST, "https://shaqodoon.net/jobs/page/2/"]), err)
        self.assertEqual(recs[0], {"source": "shaqodoon", "country": "SO", "ledger_id": "shaqodoon:job-0", "id": "job-0",
                                   "url": "https://shaqodoon.net/jobs/job-0/", "title": "Job 0", "company": "Inventada NGO",
                                   "location": "Baidoa", "posted": "2026-12-22", "closes": "2027-01-03"})
        self.assertEqual(len(recs), 11)
        self.assertIn("2 list page(s), 12 distinct job(s) read, the list states 12 — equal. 11 emitted, 1 past", err)

    def test_a_short_middle_page_a_count_that_differs_or_no_count_is_partial(self):
        p1 = page(25, 3, *[art(f"j-{i}", f"J {i}") for i in range(10)])
        short = art("k-1", "K 1")
        p3 = "".join(art(f"l-{i}", f"L {i}") for i in range(5))
        recs, err, rc, _ = self.run_list({LIST: (200, p1), "https://shaqodoon.net/jobs/page/2/": (200, short),
                                          "https://shaqodoon.net/jobs/page/3/": (200, p3)})
        self.assertEqual(rc, 6)
        self.assertIn("page 2 (200, 1 card(s))", err)
        self.assertEqual(self.run_list({LIST: (200, page(5, 1, art("a", "A")))})[2], 6)
        recs, err, rc, asked = self.run_list({LIST: (200, "<p>nothing</p>")})
        self.assertEqual((recs, rc, asked), ([], 6, [LIST]))
        self.assertIn("INDETERMINATE", err)

    def test_somaliland_only_when_every_place_named_is_in_somaliland(self):
        m = load()
        self.assertEqual([m.country(x) for x in ("Hargeisa", "Berbera", "Hargeisa , Somaliland", "Mogadishu",
                                                  "Hargeisa , Mogadishu , Somalia , Somaliland", "Las Anod", "", None)],
                         ["SOL", "SOL", "SOL", "SO", "SO", "SO", "SO", "SO"])
        recs, err, rc, _ = self.run_list({LIST: (200, page(1, 1, art("h", "H").replace(">Baidoa<", ">Hargeisa<")))})
        self.assertEqual([(r["location"], r["country"]) for r in recs], [("Hargeisa", "SOL")], err)

    def test_nothing_but_the_list_and_its_pager_is_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://shaqodoon.net/jobs/a-job/", "https://shaqodoon.net/", "https://shaqodoon.net/page/2/",
                    LIST + "?s=x", "https://shaqodoon.net/jobs/page/2/?x=1", "http://shaqodoon.net/jobs/"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
