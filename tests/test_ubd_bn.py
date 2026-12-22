"""Universiti Brunei Darussalam (#2678): the job sitemap, newest first, and the `JobPosting` of each advert.

Every page here is invented; no real advert is kept in the repository."""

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

import ubd_bn as board  # noqa: E402

TODAY = datetime.date(2026, 12, 21)
J = "https://ubd.edu.bn/job/"


def run(table, **args):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    a = dict(query=[], max_ads=board.MAX_ADS, full=False, max_age=60, limit=None)
    a.update(args)
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            board.cmd_list(argparse.Namespace(**a), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def sitemap(*entries):
    urls = "".join(f"<url><loc>{u}</loc>" + (f"<lastmod>{m}</lastmod>" if m else "") + "</url>" for u, m in entries)
    return f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'


def advert(title, posted, closes=None, unit="Faculty of Invented Studies", pid="90001", identifier=True):
    p = {"@context": "https://schema.org/", "@type": "JobPosting", "datePosted": posted, "title": title,
         "description": "<p>An invented post.</p>", "employmentType": "Full-time",
         "hiringOrganization": {"@type": "Organization", "name": "Universiti Brunei Darussalam"},
         "jobLocation": {"@type": "Place", "address": unit}}
    if closes:
        p["validThrough"] = closes
    if identifier:
        p["identifier"] = {"@type": "PropertyValue", "name": "Universiti Brunei Darussalam",
                           "value": f"https://ubd.edu.bn/?post_type=jb-job&amp;#038;p={pid}"}
    return f'<html><script type="application/ld+json">{json.dumps(p)}</script></html>'


MAP = sitemap((J + "older-post/", "2026-11-24T00:49:18+00:00"), (J + "newest-post/", "2026-12-21T00:10:09+00:00"),
              (J + "closed-post/", "2026-12-01T00:00:00+00:00"), ("https://ubd.edu.bn/about/", "2026-12-21T00:00:00+00:00"))
PAGES = {board.SITEMAP: MAP,
         J + "newest-post/": advert("Invented Research Assistant", "2026-12-21T08:00:00+08:00", "2026-12-26T00:00:00+00:00",
                                    pid="90003"),
         J + "older-post/": advert("Invented Lecturer", "2026-11-24T11:25:23+08:00", "2026-12-25T00:00:00+00:00",
                                   unit="Universiti Brunei Darussalam", pid="90001"),
         J + "closed-post/": advert("Invented Technician", "2026-12-01T09:00:00+08:00", "2026-12-20T00:00:00+00:00",
                                    pid="90002")}


class TheSitemap(unittest.TestCase):
    def test_adverts_only_newest_first_each_once(self):
        body = sitemap((J + "a/", "2026-01-01"), (J + "b/", "2026-12-01"), (J + "a/", "2026-12-30"),
                       ("https://ubd.edu.bn/job/", "2026-12-31"), ("https://other.example/job/c/", "2026-12-31"))
        self.assertEqual(board.adverts(body), [("b", J + "b/"), ("a", J + "a/")])

    def test_an_address_without_lastmod_comes_last(self):
        self.assertEqual([s for s, _u in board.adverts(sitemap((J + "x/", None), (J + "y/", "2026-12-01")))], ["y", "x"])


class TheRow(unittest.TestCase):
    def test_the_post_id_is_the_key_and_the_unit_a_tag(self):
        p = board._adverts.posting(PAGES[J + "newest-post/"])
        r = board.row(p, "newest-post", J + "newest-post/")
        self.assertEqual((r["ledger_id"], r["id"], r["tags"], r["place"]),
                         ("ubd-bn:90003", "90003", ["Faculty of Invented Studies"], ""))

    def test_without_an_identifier_the_slug_is_the_key(self):
        p = board._adverts.posting(advert("X", "2026-12-01", identifier=False))
        self.assertEqual(board.row(p, "some-slug", J + "some-slug/")["ledger_id"], "ubd-bn:some-slug")

    def test_the_university_itself_is_no_unit(self):
        p = board._adverts.posting(PAGES[J + "older-post/"])
        self.assertIsNone(board.row(p, "older-post", J + "older-post/")["tags"])

    def test_a_structured_location_is_no_unit(self):
        page = advert("X", "2026-12-01").replace('"address": "Faculty of Invented Studies"',
                                                 '"address": {"addressLocality": "Gadong"}')
        p = board._adverts.posting(page)
        self.assertIsNone(board.row(p, "x", J + "x/")["tags"])

    def test_the_post_id_reads_plain_and_escaped(self):
        for v in ("https://ubd.edu.bn/?post_type=jb-job&p=12", "https://ubd.edu.bn/?post_type=jb-job&amp;#038;p=12",
                  "https://ubd.edu.bn/?p=12"):
            self.assertEqual(board.post_id({"identifier": {"value": v}}), "12", v)
        self.assertIsNone(board.post_id({"identifier": {"value": "https://ubd.edu.bn/?page=12"}}))
        self.assertIsNone(board.post_id({"identifier": {"value": "https://ubd.edu.bn/?step=12"}}))

    def test_the_post_id_is_read_from_the_value_not_the_name(self):
        self.assertEqual(board.post_id({"identifier": {"name": "https://x.example/?p=5",
                                                       "value": "https://ubd.edu.bn/?p=12"}}), "12")
        self.assertIsNone(board.post_id({}))


class TheWalk(unittest.TestCase):
    def test_open_adverts_emitted_newest_first_the_closed_set_aside(self):
        code, rows, err, sent = run(PAGES)
        self.assertEqual(code, 0, err)
        self.assertEqual([r["ledger_id"] for r in rows], ["ubd-bn:90003", "ubd-bn:90001"])
        self.assertEqual({k: rows[0][k] for k in ("source", "country", "employer", "posted", "closes", "url")},
                         {"source": "ubd-bn", "country": "BN", "employer": "Universiti Brunei Darussalam",
                          "posted": "2026-12-21", "closes": "2026-12-26", "url": J + "newest-post/"})
        self.assertIn("3 advert(s) in the sitemap", err)
        self.assertIn("1 past their closing date", err)
        self.assertEqual(sent, [board.SITEMAP, J + "newest-post/", J + "closed-post/", J + "older-post/"])

    def test_the_sitemap_misread_dies(self):
        for ans in (503, "<urlset></urlset>", sitemap(("https://ubd.edu.bn/about/", "2026-12-01"))):
            code, rows, err, _ = run({board.SITEMAP: ans})
            self.assertEqual((code, rows), (2, []), ans)
            self.assertIn("a misreading, not an empty board", err)

    def test_an_advert_without_a_posting_is_partial(self):
        pages = dict(PAGES)
        pages[J + "older-post/"] = "<html>no posting</html>"
        code, rows, err, _ = run(pages)
        self.assertEqual((code, len(rows)), (board._adverts.EXIT_PARTIAL, 1))
        self.assertIn("1 unread", err)

    def test_a_sitemap_not_served_in_200_dies_even_when_readable(self):
        sent = []

        def get(url):
            sent.append(url)
            return (503, MAP)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as e:
            board.cmd_list(argparse.Namespace(query=[], max_ads=60, full=False, max_age=60, limit=None), get=get, today=TODAY)
        self.assertEqual((e.exception.code, sent), (2, [board.SITEMAP]))     # no advert page asked
        self.assertIn("HTTP 503", err.getvalue())

    def test_the_sitemap_order_wins_over_the_number_in_a_slug(self):
        pages = {board.SITEMAP: sitemap((J + "post-9/", "2026-12-20"), (J + "post-10/", "2026-12-01")),
                 J + "post-9/": advert("Nine", "2026-12-20", "2027-01-01", pid="9"),
                 J + "post-10/": advert("Ten", "2026-12-01", "2027-01-01", pid="10")}
        code, rows, _, _ = run(pages)
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["9", "10"]))

    def test_full_opens_past_the_cap(self):
        code, rows, _, sent = run(PAGES, max_ads=1, full=True)
        self.assertEqual((code, len(rows), len(sent)), (0, 2, 4))

    def test_the_cap_opens_the_newest(self):
        code, rows, _, sent = run(PAGES, max_ads=1)
        self.assertEqual((code, [r["id"] for r in rows], sent[1:]), (0, ["90003"], [J + "newest-post/"]))


if __name__ == "__main__":
    unittest.main()
