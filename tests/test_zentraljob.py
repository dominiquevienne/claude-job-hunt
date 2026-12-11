"""zentraljob.ch (#2199): an advert can be listed and gone."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import zentraljob as board  # noqa: E402


def run(fn, table, **args):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, today=datetime.date(2026, 12, 10))
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


LIVE = "https://www.zentraljob.ch/job/teamleiter-hlks-m-w-d/226796"
GONE = "https://www.zentraljob.ch/job/chauffeur-chaufferin/226790"
PAGE = '<script type="application/ld+json">' + json.dumps({
    "@type": "JobPosting", "title": "Teamleiter HLKS (m/w/d)", "datePosted": "2026-12-10",
    "employmentType": ["FULL_TIME", "PART_TIME"], "hiringOrganization": {"name": "Strüby Unternehmungen"},
    "jobLocation": {"address": {"addressCountry": "CH", "addressLocality": "Seewen", "postalCode": "6423"}}}) + "</script>"
SITEMAP = f"<urlset><url><loc>{GONE}</loc></url><url><loc>{LIVE}</loc></url></urlset>"


class AnAdvertThatIsGoneIsNeverEmitted(unittest.TestCase):

    def lst(self, gone):
        return run(board.cmd_list, {board.SITEMAP: SITEMAP, LIVE: PAGE, GONE: gone},
                   query=[], max_ads=150, full=False, max_age=60, limit=None)

    def test_410_and_404_are_counted_and_the_run_is_whole(self):
        for gone in (410, 404):
            code, rows, err, _ = self.lst(gone)
            self.assertEqual((code, [r["id"] for r in rows]), (0, ["226796"]))
            self.assertIn("1 gone (404 or 410)", err)
            self.assertIn("0 unread", err)

    def test_a_server_error_is_unread_and_not_gone(self):
        code, rows, err, _ = self.lst(503)
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("0 gone", err)
        self.assertIn("226790 (HTTP 503)", err)


if __name__ == "__main__":
    unittest.main()
