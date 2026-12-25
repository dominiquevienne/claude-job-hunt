"""`goodwork.py` (#2221): invented rows in the form `/jobs` serves (2026-12-23). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)
B = "https://www.goodwork.ca"


def load():
    spec = importlib.util.spec_from_file_location("_t2221_gw", os.path.join(SCRIPTS, "goodwork.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def row(n, path, title, rest, status="Open/apply now", posted="Dec 21, 2026"):
    return ('<div id="%d" class="listingthumb row" >\n<div class="eight columns clearfix alpha"> <span style="color:black;"> '
            '<a href="%s">%s</a>%s</span></div>\n<div class="two columns hide-mobile clearfix omega">\n'
            '<span title="Status: %s. Date posted: %s.">\n<a href="%s"><img src="/x.jpg" alt=""></a></span></div>\n</div>\n'
            % (n, path, title, rest, status, posted, path))


def page(n, of, total, body, links):
    return ("<p>Page %d of %d (50 of %d postings)</p>" % (n, of, total) + "".join('<a href="%s">%d</a>' % (h, i)
            for i, h in enumerate(links, 1)) + body)


P1 = page(1, 2, 6, row(1, "/jobs/manager-jobs-101", '<span style="font-weight:bold;">Manager</span>',
                       ", full-time, Some Trust, Toronto ON")
     + row(2, "/a/camps-and-guides-102", "Canoe trips", ", free/vol. +accom., Algonquin Park, Ontario")
     + row(3, "/volunteer/research-volunteers-103", "Research Volunteers", ", vol., 3–6 months, Somewhere")
     + row(4, "/jobs/treasurer-jobs-104", "Treasurer", ", vol./board, A Green Hub, Guelph, Ontario"),
     ["/jobs/2"])
P2 = page(2, 2, 6, row(5, "/jobs/farm-crew-jobs-105", "Farm crew 2027", ", full-time, A Farm, Wakefield QC", posted="Dec 9, 2026")
     + row(6, "/jobs/manager-jobs-101", "Manager", ", full-time, Some Trust, Toronto ON")
     + row(7, "/jobs/closed-jobs-107", "Closed Post", ", part-time, Org, Ottawa ON", status="Closed"), ["/jobs/1"])


class ARun(unittest.TestCase):
    def run_list(self, pages):
        m = load()
        sent = []

        def get(url):
            sent.append(url)
            return (200, pages[url]) if url in pages else (404, "")
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(limit=None), get=get)
            except SystemExit as e:
                code = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, sent

    def test_postings_are_emitted_and_the_rest_counted_apart(self):
        recs, err, code, sent = self.run_list({B + "/jobs": P1, B + "/jobs/2": P2})
        self.assertEqual(sent, [B + "/jobs", B + "/jobs/2"])
        self.assertEqual([r["id"] for r in recs], ["101", "105"])
        self.assertEqual(recs[0], {"source": "goodwork", "country": "CA", "ledger_id": "goodwork:101", "id": "101",
                                   "url": B + "/jobs/manager-jobs-101", "title": "Manager",
                                   "details": "full-time, Some Trust, Toronto ON", "posted": "2026-12-21"})
        self.assertEqual(recs[1]["posted"], "2026-12-09")
        self.assertIn("2 page(s) read of the 2 the site states; 6 posting(s) of the 6 it states", err)
        self.assertIn("2 volunteer, 1 standing page(s) under /a/, 1 not open, 1 repeated. **2 emitted.**", err)
        self.assertEqual(code, 0, err)

    def test_a_page_that_fails_or_a_row_that_does_not_read_is_partial(self):
        recs, err, code, _ = self.run_list({B + "/jobs": P1})
        self.assertEqual((code, [r["id"] for r in recs]), (6, ["101"]))
        self.assertIn(B + "/jobs/2: HTTP 404, no row — not read, named here", err)
        # every row of page 1 shares the broken date; the site states 3 and 3 rows read: only the unreadable rows can make this run partial
        broken = P1.replace('Date posted: Dec 21, 2026', 'Date posted: soon').replace("of 6 postings", "of 3 postings")
        _, err, code, _ = self.run_list({B + "/jobs": broken, B + "/jobs/2": P2.replace("of 6 postings", "of 3 postings")})
        self.assertIn("3 posting(s) of the 3 it states", err)
        self.assertEqual(code, 6)
        self.assertIn("a row that does not read, named here: Manager", err)


class TheAddressGuard(unittest.TestCase):
    def test_only_the_list_and_its_pager_pass(self):
        m = load()
        for u in (B + "/jobs", B + "/jobs/2", B + "/jobs/14"):
            self.assertTrue(m.addressed(u), u)
        for u in (B + "/jobs/manager-jobs-101", B + "/a/camps-102", B + "/jobs?page=2", "http://www.goodwork.ca/jobs",
                  "https://goodwork.ca.evil.example/jobs", B + "/senior"):
            self.assertFalse(m.addressed(u), u)


if __name__ == "__main__":
    unittest.main()
