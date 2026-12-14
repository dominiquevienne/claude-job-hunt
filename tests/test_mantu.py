"""Mantu (#2349, Q56): off until the user's line; the declared sitemap, then the newest ids' `JobPosting`."""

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

import checked_run  # noqa: E402
import mantu as board  # noqa: E402

TODAY = datetime.date(2026, 12, 14)
_EXIT_REFUSED = board._refusal.EXIT_REFUSED


def run(table, acknowledged=True, **over):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    args = dict(query=[], max_ads=board.MAX_ADS, full=False, max_age=60, limit=None)
    args.update(over)
    said = (True, "config.yml (a test)") if acknowledged else (False, "config.yml (a test)")
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(board._refusal, "acknowledged", lambda _b: said), mock.patch.object(board._refusal, "_said", set()):
            board.cmd_list(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def address(brand, slug, ident):
    return f"https://careers.mantu.com/brands/{brand}/jobs/{slug}-{ident}"


def sitemap(*entries, extra=()):
    """`entries`: `(brand, slug, id)`; no `lastmod`, and the site's other pages listed too, as on 2026-12-14."""
    locs = [f"https://careers.mantu.com/{x}" for x in ("inside-mantu/a-story", "work-at-mantu/amaris-consulting", "jobs/")]
    locs += [address(*e) for e in entries] + list(extra)
    return ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"    <url><loc>{u}</loc></url>" for u in locs) + "</urlset>")


# The shape of advert 46068, read on 2026-12-14; the values are invented.
def page(title="Full Stack Engineer", posted="2026-12-14T13:38:41+01:00", org="Amaris", country="IT", kind="FULL_TIME"):
    ld = {"@context": "https://schema.org", "@type": "JobPosting", "title": title, "datePosted": posted,
          "description": "<p>Texte de l'annonce.</p>",
          "identifier": {"@type": "PropertyValue", "name": org, "value": "1"}, "directApply": True,
          "hiringOrganization": {"@type": "Organization", "name": org},
          "jobLocation": [{"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Modena",
                                                         "addressCountry": country}}],
          "employmentType": [kind]}
    return f'<html><body><script type="application/ld+json">{json.dumps(ld)}</script></body></html>'


A = ("amaris", "full-stack-engineer-settore-automation", "46068")
B = ("amaris", "developpeur-c-net-f-h-x", "45221")
C = ("mantu", "community-builder-6-internship-french-speaker", "46092")


class TheWrittenRefusalComesFirst(unittest.TestCase):

    def test_without_the_users_line_no_request_is_made_not_even_the_rules(self):
        with mock.patch.object(board, "robots_allowed") as rules:
            code, rows, err, sent = run({board.SITEMAP: sitemap(A)}, acknowledged=False)
        self.assertEqual((code, rows, sent), (_EXIT_REFUSED, [], []))
        self.assertIn("boards.mantu.terms_acknowledged: true", err)
        rules.assert_not_called()

    def test_with_it_the_board_is_read_and_the_clause_and_its_scope_are_said(self):
        code, rows, err, sent = run({board.SITEMAP: sitemap(A), address(*A): page()})
        self.assertEqual((code, len(rows), sent), (0, 1, [board.SITEMAP, address(*A)]))
        self.assertIn("Crawling or scraping data", err)
        self.assertIn("will cover all our losses and costs", err)

    def test_the_gate_stops_before_the_rules_and_then_refuses_what_robots_refuses(self):
        with mock.patch.object(board._refusal, "acknowledged", lambda _b: (False, "t")), \
                mock.patch.object(board._refusal, "_said", set()), mock.patch.object(board, "robots_allowed") as rules, \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            board.READER.get(board.SITEMAP)
        self.assertEqual(cm.exception.code, _EXIT_REFUSED)
        rules.assert_not_called()
        no = {"allowed": False, "reason": "Disallow: /*?*"}
        with mock.patch.object(board._refusal, "acknowledged", lambda _b: (True, "t")), \
                mock.patch.object(board._refusal, "_said", set()), \
                mock.patch.object(board._adverts, "robots_allowed", return_value=no), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            board.READER.get("https://careers.mantu.com/jobs?text[]=x")
        self.assertEqual(cm.exception.code, _EXIT_REFUSED)


class TheSitemapGivesTheAdverts(unittest.TestCase):

    def test_only_advert_addresses_are_kept_each_once_and_the_highest_id_is_opened_first(self):
        table = {board.SITEMAP: sitemap(B, A, C, A), address(*A): page(), address(*B): page(title="Développeur"),
                 address(*C): page(title="Community Builder", org="Mantu", country="ES", kind="INTERN")}
        code, rows, err, sent = run(table)
        self.assertEqual(code, 0)
        self.assertEqual(sent, [board.SITEMAP, address(*C), address(*A), address(*B)])
        self.assertEqual([r["ledger_id"] for r in rows], ["mantu:46092", "mantu:46068", "mantu:45221"])
        self.assertIn("3 advert(s) in the sitemap", err)

    def test_the_row_carries_the_brand_as_employer_and_the_stated_country(self):
        table = {board.SITEMAP: sitemap(C), address(*C): page(title="Community Builder", org="Mantu", country="ES",
                                                                 kind="INTERN")}
        _, rows, _, _ = run(table)
        r = rows[0]
        self.assertEqual((r["employer"], r["country"], r["posted"], r["training"], r["url"]),
                         ("Mantu", "ES", "2026-12-14", True, address(*C)))
        self.assertNotIn("Texte de l'annonce", json.dumps(rows))

    def test_a_sitemap_without_an_advert_address_is_a_misreading_not_an_empty_board(self):
        for table in ({board.SITEMAP: sitemap()}, {board.SITEMAP: 503}):
            with self.subTest(table=list(table.values())[0] if isinstance(list(table.values())[0], int) else "no advert"):
                code, rows, err, sent = run(table)
                self.assertNotEqual(code, 0)
                self.assertEqual((rows, sent), ([], [board.SITEMAP]))
                self.assertIn("not an empty board", err)

    def test_an_address_of_another_host_is_not_an_advert(self):
        other = "https://careers.example.com/brands/amaris/jobs/x-99999"
        code, rows, err, sent = run({board.SITEMAP: sitemap(A, extra=(other,)), address(*A): page()})
        self.assertNotIn(other, sent)
        self.assertIn("1 advert(s) in the sitemap", err)


class WhatIsSetAside(unittest.TestCase):

    def test_an_old_advert_and_a_gone_one_are_set_aside_and_counted(self):
        table = {board.SITEMAP: sitemap(A, B, C), address(*A): page(), address(*B): page(posted="2026-09-01T10:00:00+02:00")}
        code, rows, err, _ = run(table)
        self.assertEqual((code, [r["id"] for r in rows]), (0, ["46068"]))
        self.assertIn("1 gone (404 or 410)", err)
        self.assertIn("1 without one and posted more than 60 days ago", err)

    def test_max_ads_bounds_the_requests_and_says_how_many_are_not_opened(self):
        many = [("amaris", f"slug-{n}", str(40000 + n)) for n in range(5)]
        table = dict({address(*e): page() for e in many}, **{board.SITEMAP: sitemap(*many)})
        code, rows, err, sent = run(table, max_ads=2)
        self.assertEqual((code, len(rows), sent[1:]), (0, 2, [address(*many[4]), address(*many[3])]))
        self.assertIn("3 NOT opened", err)

    def test_the_run_keeps_its_contract(self):
        code, _, err, _ = run({board.SITEMAP: sitemap(A), address(*A): page()})
        out = json.dumps(run({board.SITEMAP: sitemap(A), address(*A): page()})[1][0]) + "\n"
        self.assertIsNone(checked_run.verdict(code, out, err, board.RUN_CONTRACT, True)[0])


if __name__ == "__main__":
    unittest.main()
