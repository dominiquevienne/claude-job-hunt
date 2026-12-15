"""medienjobs.ch and ictjobs.ch (#2202, #2203): one script, two boards, each off until its own line is written."""

import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

import medienjobs_ch as board  # noqa: E402

TODAY = datetime.date(2026, 12, 14)
MAP = {"medienjobs": "https://medienjobs.ch/post-sitemap.xml", "ictjobs": "https://ictjobs.ch/post-sitemap.xml"}


def run(table, site="medienjobs", on=("medienjobs-ch", "ictjobs-ch"), **over):
    """`(code, rows, stderr, addresses asked)`; `on` are the boards whose line the user wrote."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    args = dict(site=site, query=[], max_ads=board.MAX_ADS, full=False, max_age=60, limit=None)
    args.update(over)
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(board._refusal, "acknowledged", lambda b: (b in on, "config.yml (a test)")), \
                mock.patch.object(board._refusal, "_said", set()):
            board.cmd_list(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def sitemap(*entries):
    """`entries`: `(address, lastmod)`, in the WordPress plugin's CDATA form read on 2026-12-14."""
    return ("<urlset>" + "".join(f"<url>\n\t\t<loc><![CDATA[{u}]]></loc>\n\t\t<lastmod><![CDATA[{m}]]></lastmod>\n\t</url>"
                                 for u, m in entries) + "</urlset>")


# The shape of advert «praktikant-ux-ui-m-w-d», read on 2026-12-14: a BlogPosting graph, then the JobPosting.
def page(title="Praktikant UX/UI (m/w/d)", kind="INTERN", posted="2026-11-23", closes="2027-01-22T23:59"):
    ld = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "datePosted": posted,
          "validThrough": closes, "employmentType": kind,
          "hiringOrganization": {"@type": "Organization", "name": "Rheinmetall Air Defence AG"},
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "Birchstrasse 155",
                                                        "addressLocality": "Zürich", "postalCode": "8050"}}}
    graph = {"@context": "https://schema.org", "@graph": [{"@type": "BlogPosting", "headline": title}]}
    return (f'<script type="application/ld+json">{json.dumps(graph)}</script>'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')


M1 = "https://medienjobs.ch/grafikdesign-foto-video-multimedia-produktion/praktikant-ux-ui-m-w-d/"
M2 = "https://medienjobs.ch/grafik-druck-verpackung/sachbearbeiter_in-verkauf-innendienst-mit-polygrafen-kenntnissen/"
I1 = "https://ictjobs.ch/software-entwicklung/data-engineer-exadata-80-100/"


class EachBoardWaitsForItsOwnLine(unittest.TestCase):

    def test_without_its_line_a_site_is_not_asked_even_for_its_sitemap(self):
        code, rows, err, sent = run({MAP["ictjobs"]: sitemap((I1, "2026-10-15T13:16:00+00:00"))},
                                    site="ictjobs", on=("medienjobs-ch",))
        self.assertEqual((code, rows, sent), (board._refusal.EXIT_REFUSED, [], []))
        self.assertIn("boards.ictjobs-ch.terms_acknowledged: true", err)
        self.assertIn("https://ictjobs.ch/service/agb/", err)

    def test_the_line_of_one_site_reads_that_site_only(self):
        table = {MAP["medienjobs"]: sitemap((M1, "2026-11-23T10:00:00+00:00")), M1: page()}
        code, rows, err, sent = run(table, on=("medienjobs-ch",))
        self.assertEqual((code, len(rows), sent), (0, 1, [MAP["medienjobs"], M1]))
        self.assertEqual(rows[0]["ledger_id"], "medienjobs-ch:praktikant-ux-ui-m-w-d")
        self.assertIn("durch Programme", err)

    def test_the_guard_of_each_request_asks_the_line_of_that_requests_site(self):
        """A twin's address passing through the guard under the other's line is stopped there, whatever command sent it."""
        reached = []
        with mock.patch.object(board._refusal, "acknowledged", lambda b: (b == "medienjobs-ch", "a test")), \
                mock.patch.object(board._refusal, "_said", set()), \
                mock.patch.object(board._adverts, "robots_allowed", lambda *a, **k: reached.append(a) or {"allowed": True}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            board.gate(I1)
        self.assertEqual((e.exception.code, reached), (board._refusal.EXIT_REFUSED, []))

    def test_the_guard_refuses_an_address_of_neither_site(self):
        with mock.patch.object(board._refusal, "acknowledged", lambda b: (True, "a test")), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            board.gate("https://example.org/x-1")
        self.assertEqual(e.exception.code, board._refusal.EXIT_REFUSED)


class TheSitemapIsTheList(unittest.TestCase):

    def test_a_slug_with_an_underscore_is_an_advert_too(self):
        # One address in 128 on 2026-12-14; a pattern of letters, digits and hyphens lost it.
        found = board.adverts(sitemap((M1, "2026-11-23T10:00:00+00:00"), (M2, "2026-12-01T10:00:00+00:00")), "medienjobs")
        self.assertEqual([i for i, _ in found], ["sachbearbeiter_in-verkauf-innendienst-mit-polygrafen-kenntnissen",
                                                 "praktikant-ux-ui-m-w-d"])

    def test_one_sites_addresses_are_not_read_as_the_others(self):
        body = sitemap((M1, "2026-11-23T10:00:00+00:00"), (I1, "2026-12-01T10:00:00+00:00"))
        self.assertEqual([u for _, u in board.adverts(body, "ictjobs")], [I1])

    def test_an_empty_sitemap_is_a_misreading_not_an_empty_board(self):
        code, rows, err, _ = run({MAP["medienjobs"]: "<urlset></urlset>"})
        self.assertNotEqual(code, 0)
        self.assertIn("not an empty board", err)


class TheJobPostingDecides(unittest.TestCase):

    def test_an_internship_is_training_and_a_past_closing_date_is_set_aside(self):
        table = {MAP["medienjobs"]: sitemap((M1, "2026-11-23T10:00:00+00:00"), (M2, "2026-10-15T10:00:00+00:00")),
                 M1: page(), M2: page(title="Sachbearbeiter:in", kind=["FULL_TIME"], posted="2026-10-15",
                                       closes="2026-12-13T23:59")}
        code, rows, err, _ = run(table)
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["praktikant-ux-ui-m-w-d"]))
        self.assertTrue(rows[0]["training"])
        self.assertIn("1 past their closing date", err)

    def test_max_ads_bounds_the_requests(self):
        many = [(f"https://medienjobs.ch/medien-journalismus-verlage/job-{n}/", f"2026-12-0{n + 1}T10:00:00+00:00")
                for n in range(5)]
        table = dict({u: page(title=f"Job {u}", kind=["FULL_TIME"]) for u, _ in many}, **{MAP["medienjobs"]: sitemap(*many)})
        code, rows, err, sent = run(table, max_ads=2)
        self.assertEqual((code, len(rows), len(sent)), (0, 2, 3))
        self.assertEqual(sent[1], many[-1][0])
        self.assertIn("3 NOT opened", err)


if __name__ == "__main__":
    unittest.main()
