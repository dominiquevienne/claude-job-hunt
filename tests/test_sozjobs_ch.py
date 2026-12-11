"""sozjobs.ch (#2200): 100 s between two requests, so a small sample that says it is one."""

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

import sozjobs_ch as board  # noqa: E402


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


URLS = [f"https://www.sozjobs.ch/job/sozialpaedagogin-{n}/J100{n}" for n in range(2001, 2009)]
PAGE = '<script type="application/ld+json">' + json.dumps({
    "@type": "JobPosting", "title": "Sozialpädagogin", "datePosted": "2026-12-10", "validThrough": "2027-01-09",
    "hiringOrganization": {"name": "Tertianum"}}) + "</script>"


class TheDefaultIsASample(unittest.TestCase):

    def test_five_adverts_are_opened_and_the_run_says_how_many_are_not(self):
        sitemap = "<urlset>" + "".join(f"<url><loc>{u}</loc></url>" for u in URLS) + "</urlset>"
        self.assertEqual(board.MAX_ADS, 5)
        code, rows, err, sent = run(board.cmd_list, dict({u: PAGE for u in URLS}, **{board.SITEMAP: sitemap}),
                                    query=[], max_ads=board.MAX_ADS, full=False, max_age=60, limit=None)
        self.assertEqual((code, len(rows), len(sent)), (0, 5, 6))
        self.assertEqual(rows[0]["id"], "J1002008")
        self.assertIn("3 NOT opened", err)


class ARawTagInTheAdvertisersTextDoesNotLoseTheAdvert(unittest.TestCase):

    def test_the_text_is_emptied_and_the_rest_is_read(self):
        # The shape of advert J1001867, read on 2026-12-10: a raw `<script>` inside the description.
        broken = ('<script type="application/ld+json">{"validThrough":"2027-01-08","@type":"JobPosting",'
                  '"datePosted":"2026-12-09","hiringOrganization":{"@type":"Organization","name":"Stiftung"},'
                  '"title":"Sozialpädagogin","description":"<p class=\\"x\\">a</p><script src="/a.js" '
                  'type="module"></script><script src="/b.js"></script>"}</script>')
        sitemap = f"<urlset><url><loc>{URLS[0]}</loc></url></urlset>"
        code, rows, err, _ = run(board.cmd_list, {board.SITEMAP: sitemap, URLS[0]: broken},
                                 query=[], max_ads=5, full=False, max_age=60, limit=None)
        self.assertEqual((code, [(r["title"], r["employer"], r["closes"]) for r in rows]),
                         (0, [("Sozialpädagogin", "Stiftung", "2027-01-08")]))
        self.assertNotIn("a.js", json.dumps(rows))

    def test_a_page_without_an_advert_is_still_unread(self):
        sitemap = f"<urlset><url><loc>{URLS[0]}</loc></url></urlset>"
        code, rows, err, _ = run(board.cmd_list, {board.SITEMAP: sitemap, URLS[0]: "<p>x</p>"},
                                 query=[], max_ads=5, full=False, max_age=60, limit=None)
        self.assertEqual((code, rows), (2, []))
        self.assertIn("1 unread", err)


if __name__ == "__main__":
    unittest.main()
