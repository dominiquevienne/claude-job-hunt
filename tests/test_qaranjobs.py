"""`qaranjobs.py` (#2768): invented answers of the list's own endpoint. No test here reaches the network."""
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
LIST = "https://qaranjobs.com/jm-ajax/get_listings/"
TODAY = dt.date(2026, 12, 23)


def load():
    spec = importlib.util.spec_from_file_location("_t_qaranjobs", os.path.join(SCRIPTS, "qaranjobs.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: TODAY
    return mod


def card(n, slug, title, posted):
    return (f'<li class="post-{n} job_listing type-job_listing status-publish " data-longitude=""> '
            f'<a href="https://qaranjobs.com/job/{slug}/"> <div class="position"> <h3>{title}</h3> '
            f'<div class="company"> <strong>Inventada NGO</strong> </div> </div> <div class="location"> Mogadishu, Somalia '
            f'</div> <ul class="meta"> <li class="date"><time datetime="{posted}">Posted</time></li> </ul> </a> </li>\n')


def answer(last, *cards):
    return json.dumps({"found_jobs": True, "max_num_pages": last, "html": "".join(cards)})


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        sent = []

        def request(url, form=None):
            sent.append(form["page"] if form else url)
            return pages.get(form["page"], (500, "")) if form else (404, "")
        m.request = request
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, sent

    def test_newest_first_until_a_page_is_all_old_the_stale_counted(self):
        fresh = [card(i, f"fresh-{i}", f"Fresh {i}", "2026-12-21") for i in range(119)]
        p1 = answer(165, *fresh, card(999, "old-one", "Old One", "2026-09-05"))
        p2 = answer(165, *[card(500 + i, f"old-{i}", f"Old {i}", "2026-08-01") for i in range(120)])
        recs, err, rc, sent = self.run_list({1: (200, p1), 2: (200, p2), 3: (200, p2)})
        self.assertEqual((rc, sent), (0, [1, 2]), err)
        self.assertEqual(len(recs), 119)
        self.assertEqual(recs[0], {"source": "qaranjobs", "country": "SO", "ledger_id": "qaranjobs:fresh-0",
                                   "id": "https://qaranjobs.com/job/fresh-0/", "title": "Fresh 0", "employer": "Inventada NGO",
                                   "place": "Mogadishu, Somalia", "posted": "2026-12-21",
                                   "url": "https://qaranjobs.com/job/fresh-0/"})
        self.assertIn("2 of 165 list page(s) read, 240 distinct: 119 emitted, 121 posted more than 60 days ago", err)
        self.assertIn("stopped after page 2 of 165", err)

    def test_a_short_page_before_the_last_or_a_card_that_does_not_read_is_partial(self):
        p1 = answer(2, card(1, "a", "A", "2026-12-20"))
        self.assertEqual(self.run_list({1: (200, p1), 2: (200, answer(2, card(2, "b", "B", "2026-12-20")))})[2], 6)
        bad = answer(1, card(1, "a", "A", "2026-12-20").replace("qaranjobs.com/job/a/", "evil.example/job/a/"))
        self.assertEqual(self.run_list({1: (200, bad)})[2], 6)
        recs, err, rc, _ = self.run_list({1: (503, "")})
        self.assertEqual((recs, rc), ([], 6))
        recs, err, rc, _ = self.run_list({1: (200, answer(3))})
        self.assertEqual((recs, rc), ([], 6))
        self.assertIn("INDETERMINATE", err)

    def test_only_the_page_s_own_values_are_posted(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url, form in ((LIST, {"per_page": 1000, "orderby": "featured", "order": "DESC", "page": 1}),
                          (LIST, {"per_page": 120, "orderby": "featured", "order": "DESC", "page": 1, "search_keywords": "x"}),
                          ("https://qaranjobs.com/wp-json/", None), ("https://qaranjobs.com/job/a/?x=1", None),
                          ("https://evil.example/jm-ajax/get_listings/", {"per_page": 120, "orderby": "featured",
                                                                          "order": "DESC", "page": 1})):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url, form)
            self.assertEqual(e.exception.code, 7, (url, form))


if __name__ == "__main__":
    unittest.main()
