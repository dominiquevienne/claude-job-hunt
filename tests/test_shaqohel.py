"""`shaqohel.py` (#2770): an invented list page and an invented JSON feed in the site's form. No test reaches the network."""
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
LIST, FEED = "https://shaqohel.com/jobs", "https://shaqohel.com/api/feeds/jobs.json"


def load():
    spec = importlib.util.spec_from_file_location("_t_shaqohel", os.path.join(SCRIPTS, "shaqohel.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.today = lambda: dt.date(2026, 12, 23)
    return mod


def item(slug, title="Inventado Officer at Inventada NGO", kind="FULL_TIME", expires="2027-01-03", status="OPEN"):
    return {"id": slug, "url": f"https://shaqohel.com/jobs/{slug}", "title": title, "summary": "long text",
            "date_published": "2026-12-22T11:23:41.618Z", "date_expires": f"{expires}T00:00:00.000Z",
            "external_url": "https://apply.example/inventado", "tags": ["x"],
            "_geo_metadata": {"organization": "Inventada NGO", "location": "Baidoa", "employment_type": kind,
                              "category": "Healthcare & Medical", "status": status}}


def listing(n):
    return f'<p class="x">Showing <!-- -->1<!-- --> – <!-- -->15<!-- --> of <!-- -->{n}<!-- --> jobs · Page 1 of 2</p>'


class ARun(unittest.TestCase):
    def run_list(self, n, items, list_code=200, feed_code=200):
        m = load()
        asked = []
        pages = {LIST: (list_code, listing(n) if n is not None else "<p>x</p>"),
                 FEED: (feed_code, items if isinstance(items, str) else json.dumps({"version": "1.1", "items": items}))}
        m.request = lambda url: (asked.append(url), pages[url])[1]
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.main(["list"])
            except SystemExit as e:
                rc = e.code
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, asked

    def test_each_job_once_tenders_and_the_expired_apart_and_the_count_compared(self):
        recs, err, rc, asked = self.run_list(5, [item("a-1"), item("t-2", "Tender at X", kind="TENDER"),
                                                 item("old-3", expires="2026-12-20"), item("shut-4", status="CLOSED"),
                                                 item("b-5", kind="CONTRACT"), item("a-1", "again")])
        self.assertEqual((rc, asked), (0, [LIST, FEED]), err)
        self.assertEqual(recs[0], {"source": "shaqohel", "country": "SO", "ledger_id": "shaqohel:a-1", "id": "a-1",
                                   "url": "https://shaqohel.com/jobs/a-1", "title": "Inventado Officer at Inventada NGO",
                                   "company": "Inventada NGO", "location": "Baidoa", "employment_type": "FULL_TIME",
                                   "category": "Healthcare & Medical", "posted": "2026-12-22", "expires": "2027-01-03",
                                   "apply_url": "https://apply.example/inventado"})
        self.assertEqual([r["id"] for r in recs], ["a-1", "b-5"])
        self.assertIn("5 distinct item(s) in the site's feed, its list states 5 — equal. 2 emitted, 1 tender(s) set "
                      "apart, 1 past their expiry, 1 not OPEN, 0 unreadable", err)

    def test_a_count_that_differs_a_foreign_item_or_a_missing_count_is_partial(self):
        self.assertEqual(self.run_list(3, [item("a-1")])[2], 6)
        foreign = item("a-1")
        foreign["url"] = "https://evil.example/jobs/a-1"
        self.assertEqual(self.run_list(1, [foreign])[2], 6)
        recs, err, rc, asked = self.run_list(None, [item("a-1")])
        self.assertEqual((recs, rc, asked), ([], 6, [LIST]))
        self.assertIn("INDETERMINATE", err)
        self.assertEqual(self.run_list(1, "not json")[2], 6)
        self.assertEqual(self.run_list(1, [], feed_code=503)[2], 6)

    def test_nothing_but_the_list_and_the_declared_feed_is_sent(self):
        m = load()
        m.gate = lambda url: self.fail(f"gated {url}")
        for url in ("https://shaqohel.com/api/jobs", "https://shaqohel.com/api/feeds/jobs.xml", "https://shaqohel.com/jobs/a-1",
                    LIST + "?page=2", "http://shaqohel.com/jobs"):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                m.request(url)
            self.assertEqual(e.exception.code, 7, url)


if __name__ == "__main__":
    unittest.main()
