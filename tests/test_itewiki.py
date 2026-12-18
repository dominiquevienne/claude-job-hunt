"""ite wiki (#2131): the declared jobs sitemap, the `JobPosting` of each advert, the town read from the page."""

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

import itewiki as board  # noqa: E402

TODAY = datetime.date(2026, 12, 18)
BASE = "https://www.itewiki.fi/rekryilmoitus/"


def run(table, **over):
    """`(code, rows, stderr, addresses asked)`; `table` maps an address to its page or its HTTP code."""
    sent = []

    def get(url):
        sent.append(url)
        v = table.get(url, 404)
        return (v, "") if isinstance(v, int) else (200, v)

    args = dict(query=[], max_ads=board.MAX_ADS, full=False, max_age=60, limit=None)
    args.update(over)
    out, err, code = io.StringIO(), io.StringIO(), 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            board.cmd_list(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent


def sitemap(*slugs, other=()):
    """The shape of `write/sitemaps/jobs.xml` on 2026-12-18: `<loc>`, no `lastmod`, the newest first."""
    urls = [f"<url>\n  <loc>{BASE}{s}</loc>\n  <changefreq>weekly</changefreq>\n  <priority>0.7</priority>\n </url>"
            for s in slugs]
    urls += [f"<url><loc>{u}</loc></url>" for u in other]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset>\n' + "\n".join(urls) + "\n</urlset>"


def page(title, posted, closes=None, town="Helsinki", employer="Nordea", sidebar_town="Oulu"):
    """The shape of advert «data-driven-senior-business-analyst-…», read on 2026-12-18.

    The `JobPosting` names the country only; the advert's own table names the town; the sidebar
    lists other adverts, each with its own «Sijainti».
    """
    ld = {"@context": "http://schema.org", "@type": "JobPosting", "datePosted": posted, "title": title,
          "description": "Job ID: 7296 We are looking for", "employmentType": "FULL_TIME",
          "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": None,
                                                        "addressCountry": "Finland"}},
          "hiringOrganization": {"@type": "Organization", "name": employer, "sameAs": "https://www.nordea.com"}}
    if closes:
        ld["validThrough"] = closes
    rows = f"\t\t\t\t<td>Julkaisija:</td>\n\t\t\t\t<td>{employer}</td>\t\t\t\n\t\t\t</tr>\n\t\t\t<tr>\n"
    if town:
        rows += f"\t\t\t\t<td>Sijainti:</td>\n\t\t\t\t<td>{town}</td>\t\t\t\n\t\t\t</tr>\n"
    side = (f'<div class="search_result post_item"><p class="tags_"><b>Sijainti:</b> {sidebar_town}</p></div>'
            if sidebar_town else "")
    return (f'<html><head><script type="application/ld+json">[{json.dumps(ld)}]</script></head>'
            f"<body><table><tr>{rows}</table>{side}</body></html>")


class TheRoute(unittest.TestCase):

    def test_the_sitemap_then_the_adverts_in_its_order(self):
        table = {board.SITEMAP: sitemap("new-one", "older-one"),
                 BASE + "new-one": page("New one", "2026-12-14", "2027-01-03"),
                 BASE + "older-one": page("Older one", "2026-11-23", town="Oulu")}
        code, rows, err, sent = run(table)
        self.assertEqual(code, 0, err)
        self.assertEqual(sent, [board.SITEMAP, BASE + "new-one", BASE + "older-one"])
        self.assertEqual([r["title"] for r in rows], ["New one", "Older one"])
        self.assertEqual(rows[0]["ledger_id"], "itewiki:new-one")
        self.assertEqual(rows[0]["country"], "FI")
        self.assertEqual(rows[0]["closes"], "2027-01-03")

    def test_no_list_is_ever_asked_for(self):
        table = {board.SITEMAP: sitemap("a", other=["https://www.itewiki.fi/list/jobs", "https://www.itewiki.fi/job/1"]),
                 BASE + "a": page("A", "2026-12-14")}
        _, rows, _, sent = run(table)
        self.assertEqual([r["title"] for r in rows], ["A"])
        self.assertFalse([u for u in sent if "/list/" in u or "/job/" in u], sent)

    def test_max_ads_opens_only_the_first_of_the_sitemap(self):
        slugs = [f"ad-{i}" for i in range(5)]
        table = {board.SITEMAP: sitemap(*slugs), **{BASE + s: page(s, "2026-12-14") for s in slugs}}
        _, rows, err, sent = run(table, max_ads=2)
        self.assertEqual(sent, [board.SITEMAP, BASE + "ad-0", BASE + "ad-1"])
        self.assertIn("3 NOT opened", err)

    def test_a_sitemap_with_no_advert_is_a_misreading(self):
        code, rows, err, _ = run({board.SITEMAP: sitemap(other=["https://www.itewiki.fi/nordea"])})
        self.assertNotEqual(code, 0)
        self.assertEqual(rows, [])
        self.assertIn("misreading", err)


class TheTown(unittest.TestCase):

    def test_the_town_comes_from_the_advert_own_row_not_the_sidebar(self):
        table = {board.SITEMAP: sitemap("a"), BASE + "a": page("A", "2026-12-14", town="Tampere", sidebar_town="Oulu")}
        _, rows, _, _ = run(table)
        self.assertEqual(rows[0]["place"], "Tampere")

    def test_no_row_no_town_even_when_the_sidebar_has_one(self):
        # «pl-sql-developer-nordea-finance-helsinki», 2026-12-18: no «Sijainti» row in its own table.
        table = {board.SITEMAP: sitemap("a"), BASE + "a": page("A", "2026-12-08", town=None, sidebar_town="Helsinki")}
        _, rows, _, _ = run(table)
        self.assertIsNone(rows[0]["place"])


class WhatIsSetAside(unittest.TestCase):

    def test_a_past_closing_date_is_not_emitted(self):
        table = {board.SITEMAP: sitemap("a", "b"),
                 BASE + "a": page("Closed", "2026-11-27", "2026-12-17"),
                 BASE + "b": page("Open today", "2026-11-27", "2026-12-18")}
        _, rows, err, _ = run(table)
        self.assertEqual([r["title"] for r in rows], ["Open today"])
        self.assertIn("1 past their closing date", err)

    def test_an_old_advert_without_a_closing_date_is_not_emitted(self):
        # «haetaan-lead-developeria-eeedon-tiimiin», the sitemap's last address: posted 2017-08-01, no `validThrough`.
        table = {board.SITEMAP: sitemap("a", "b"),
                 BASE + "a": page("Recent", "2026-11-20"),
                 BASE + "b": page("From 2017", "2017-08-01")}
        _, rows, err, _ = run(table)
        self.assertEqual([r["title"] for r in rows], ["Recent"])
        self.assertIn("1 without one and posted more than 60 days ago", err)

    def test_a_gone_advert_is_counted(self):
        _, rows, err, _ = run({board.SITEMAP: sitemap("a")})
        self.assertEqual(rows, [])
        self.assertIn("1 gone", err)


if __name__ == "__main__":
    unittest.main()
