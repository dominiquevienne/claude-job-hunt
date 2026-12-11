"""Hiredly (#2173): closed adverts stay in the sitemap, and the closing date decides."""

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

import hiredly as board  # noqa: E402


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


def url(n):
    return f"https://my.hiredly.com/jobs/jobs-malaysia-x-sdn-bhd-job-{n}"


def page(title="Jr. Art Director", closes="2027-05-21T13:38:25+08:00", country="MY", kind="FULL_TIME"):
    """The shape read on 2026-12-10: `jobLocationType` holds a town."""
    return '<script type="application/ld+json">' + json.dumps({
        "@type": "JobPosting", "title": title, "datePosted": "2026-06-25", "validThrough": closes, "employmentType": kind,
        "jobLocationType": "Petaling Jaya", "hiringOrganization": {"name": "Mindmade"},
        "jobLocation": {"address": {"addressCountry": country, "addressLocality": "Petaling Jaya"}}}) + "</script>"


def lst(*pages):
    urls = [url(n) for n in range(len(pages))]
    sitemap = "<urlset>" + "".join(f"<url><loc>{u}</loc></url>" for u in ["https://my.hiredly.com/jobs"] + urls) + "</urlset>"
    return run(board.cmd_list, dict(zip(urls, pages), **{board.SITEMAP: sitemap}),
               query=[], max_ads=100, full=False, max_age=60, limit=None)


class TheClosingDateDecides(unittest.TestCase):

    def test_an_old_advert_still_open_leaves_and_a_closed_one_does_not(self):
        code, rows, err, sent = lst(page(), page(closes="2026-11-26T06:51:17+08:00"))
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["x-sdn-bhd-job-0"]))
        self.assertIn("1 past their closing date,", err)
        self.assertEqual(sent[1:], [url(0), url(1)])          # the sitemap's own order

    def test_the_country_is_the_adverts_and_a_region_is_not_a_country(self):
        _c, rows, _e, _s = lst(page(), page(country="SG"), page(country="Sabah"), page(country=""))
        self.assertEqual([r["country"] for r in rows], ["MY", "SG", None, "MY"])

    def test_an_internship_is_marked_by_its_type_or_its_title(self):
        _c, rows, _e, _s = lst(page(), page(kind="INTERN"), page(title="Internship Human Resource"), page(title="Internal Auditor"))
        self.assertEqual([r["training"] for r in rows], [False, True, True, False])


if __name__ == "__main__":
    unittest.main()
