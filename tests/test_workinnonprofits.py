"""`workinnonprofits.py` (#2223): an invented feed in the form `/dynamic/job_feed_rss2.xml` serves (2026-12-23). No network."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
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
FEED = "https://workinnonprofits.ca/dynamic/job_feed_rss2.xml"


def load():
    spec = importlib.util.spec_from_file_location("_t2223_winp", os.path.join(SCRIPTS, "workinnonprofits.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def item(i, title, deadline="Friday, 08 January 2027", link=None):
    link = link or "https://workinnonprofits.ca/jobs/view/%d/E" % i
    desc = ("&lt;b&gt;Employer:&lt;/b&gt; Org %d&lt;br/&gt;&lt;b&gt;Location:&lt;/b&gt; Toronto, ON&lt;br/&gt;"
            "&lt;b&gt;Type:&lt;/b&gt; Full time - $50,000 - $60,000&lt;br/&gt;&lt;b&gt;Deadline:&lt;/b&gt; %s&lt;br/&gt;"
            "&lt;a href=\"%s\"&gt;more details...&lt;/a&gt;" % (i, deadline, link))
    return ("<item><title>%s</title><link>%s</link><description>%s</description><guid>%s</guid>"
            "<pubDate>Wed, 23 Dec 2026 18:15:02 +0000</pubDate></item>" % (title, link, desc, link))


def feed(*items):
    return '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>x</title>%s</channel></rss>' % "".join(items)


class ARun(unittest.TestCase):
    def run_list(self, body, code=200):
        m = load()
        sent = []

        def get(url):
            sent.append(url)
            return code, body
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                m.cmd_list(argparse.Namespace(limit=None), get=get, today=dt.date(2026, 12, 23))
            except SystemExit as e:
                rc = e.code or 0
        return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), rc, sent

    def test_the_feed_is_read_and_a_past_deadline_counted_apart(self):
        recs, err, rc, sent = self.run_list(feed(item(11, "Program Manager"), item(12, "Old Post", "Monday, 21 December 2026"),
                                                 item(11, "Program Manager")))
        self.assertEqual((rc, sent), (0, [FEED]))
        self.assertEqual(recs, [{"source": "workinnonprofits", "country": "CA", "ledger_id": "workinnonprofits:11", "id": "11",
                                 "url": "https://workinnonprofits.ca/jobs/view/11/E", "title": "Program Manager",
                                 "employer": "Org 11", "place": "Toronto, ON", "terms": "Full time - $50,000 - $60,000",
                                 "posted": "2026-12-23", "closes": "2027-01-08"}])
        self.assertIn("the job feed's 3 item(s), its newest only", err)
        self.assertIn("1 past their deadline. **1 emitted.**", err)

    def test_an_item_that_does_not_read_is_named_and_the_run_is_partial(self):
        recs, err, rc, _ = self.run_list(feed(item(11, "Program Manager"), item(13, "Odd", "soon"),
                                              item(14, "Elsewhere", link="https://example.org/jobs/view/14/E")))
        self.assertEqual((rc, [r["id"] for r in recs]), (6, ["11"]))
        self.assertIn("Odd: a deadline that does not read, «soon»", err)
        self.assertIn("Elsewhere — https://example.org/jobs/view/14/E", err)

    def test_not_a_feed_is_broken_and_a_dtd_is_never_parsed(self):
        for body in ("<html><body>maintenance</body></html>",
                     '<?xml version="1.0"?><!DOCTYPE rss [<!ENTITY x "y">]><rss><channel>%s</channel></rss>' % item(1, "&x;")):
            _, err, rc, _ = self.run_list(body)
            self.assertEqual(rc, 2, body)
            self.assertIn("not an RSS feed", err)


class TheAddressGuard(unittest.TestCase):
    def test_nothing_but_the_job_feed_is_asked(self):
        m = load()
        for u in ("https://workinnonprofits.ca/dynamic/voljob_feed_rss2.xml", "https://workinnonprofits.ca/jobs/list?page=1",
                  "http://workinnonprofits.ca/dynamic/job_feed_rss2.xml"):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                m.fetch(u)
            self.assertEqual(e.exception.code, 7, u)


if __name__ == "__main__":
    unittest.main()
