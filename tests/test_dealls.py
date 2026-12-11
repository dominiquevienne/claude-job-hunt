"""Dealls (#2171): the sitemap runs oldest first, and a closed advert says so in words."""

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

import dealls as board  # noqa: E402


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
    return f"https://dealls.com/loker/staff-{n}~pt-x"


def page(posted):
    return '<script type="application/ld+json">' + json.dumps({
        "@type": "JobPosting", "title": "Staff", "datePosted": posted, "hiringOrganization": {"name": "PT X"},
        "jobLocation": {"address": {"addressCountry": "ID", "addressLocality": "Salatiga"}}}) + "</script>"


SITEMAP = ("<urlset>" + "".join(f"<url><loc>{u}</loc></url>" for u in (
    url(7), url(2), url(3), "https://dealls.com/en/loker/staff-3~pt-x", "https://dealls.com/loker/lokasi/jakarta")) + "</urlset>")


def lst(table, **kw):
    return run(board.cmd_list, dict({board.SITEMAP: SITEMAP}, **table),
               **dict(dict(query=[], max_ads=2, full=False, max_age=60, limit=None), **kw))


class TheEndOfTheSitemapIsTheNewest(unittest.TestCase):

    def test_the_last_adverts_are_opened_and_the_english_copy_is_not(self):
        # the first address carries the highest number: the place in the file counts, not the number
        code, rows, err, sent = lst({url(3): page("2026-12-09"), url(2): page("2026-12-08")})
        self.assertEqual((code, sent[1:]), (0, [url(3), url(2)]))
        self.assertEqual([r["ledger_id"] for r in rows], ["dealls:staff-3~pt-x", "dealls:staff-2~pt-x"])
        self.assertIn("1 NOT opened", err)


class AClosedAdvertIsNeverEmitted(unittest.TestCase):

    def test_the_sentence_of_the_page_closes_it(self):
        closed = "<h2>Lowongan ini sudah <b>ditutup</b></h2>"
        code, rows, err, _ = lst({url(3): closed, url(2): page("2026-12-08")})
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 past their closing date or said closed by the page", err)

    def test_an_unknown_page_is_unread_not_closed(self):
        code, rows, err, _ = lst({url(3): "<p>x</p>", url(2): page("2026-12-08")})
        self.assertEqual((code, len(rows)), (6, 1))
        self.assertIn("1 unread", err)

    def test_an_advert_of_2022_is_set_aside(self):
        code, rows, err, _ = lst({url(3): page("2022-04-01"), url(2): page("2026-10-11")})
        self.assertEqual([r["posted"] for r in rows], ["2026-10-11"])


if __name__ == "__main__":
    unittest.main()
