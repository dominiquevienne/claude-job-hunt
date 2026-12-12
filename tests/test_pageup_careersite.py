"""PageUp careersite (#835): the sitemap the rules declare, then each advert's JobPosting. Nothing here reaches the network."""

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

import _robots  # noqa: E402
import pageup_careersite as board  # noqa: E402

TODAY = datetime.date(2026, 12, 12)
HOST = "careers.acme.example"
RULES_URL = f"https://{HOST}/robots.txt"
MAP = f"https://{HOST}/sitemap.xml"

# The careersite's rules as served by careers.duratec.com.au's host on 2026-12-12, the sitemap renamed.
RULES = ("User-agent: bedrockbot\nDisallow: /\n\nUser-agent: *\nDisallow: /v1/candidate_details\nDisallow: /me/\n"
         "Disallow: /api/\nDisallow: /pages/*/blocks/\nDisallow: /jobs/search?query=\nDisallow: /jobs/search?*&query=\n"
         f"Crawl-delay: 5\nSitemap: {MAP}\n")
# The classic site's rules (#2383): another product.
CLASSIC = "User-agent: *\nDisallow: /admin\nDisallow: /awake\nDisallow: /uat\n"


def setUpModule():
    """The pacer reads a host's rules on its own: the one way out is cut for this whole file."""
    cut = mock.patch.object(_robots, "_fetch", side_effect=AssertionError("a test reached the network"))
    cut.start()
    unittest.addModuleCleanup(cut.stop)


def sitemap(*entries):
    return ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in entries) + "</urlset>")


def page(title="Specialist Applicator", posted="2026-12-09T07:38:24Z", **over):
    """An advert as served on 2026-12-12: its `validThrough` is the page's time plus 90 days, the same on every advert."""
    d = {"@context": "https://schema.org/", "@type": "JobPosting", "title": title, "description": "<p>Apply to Ana, 0412 345 678</p>",
         "datePosted": posted, "employmentType": "FULL_TIME", "validThrough": "2027-03-11T19:30:39Z",
         "hiringOrganization": {"@type": "Organization", "name": "Acme Careers"},
         "jobLocation": [{"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Brisbane",
                                                        "addressRegion": "QLD", "addressCountry": "AU"}}]}
    d.update(over)
    return f'<html><script type="application/ld+json">{json.dumps(d)}</script></html>'


def ad(slug):
    return f"https://{HOST}/jobs/{slug}"


def run(fn, answers, **args):
    out, err, code, sent = io.StringIO(), io.StringIO(), 0, []

    def get(url):
        sent.append(url)
        a = answers[url]
        return a if isinstance(a, tuple) else (200, a)

    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            fn(argparse.Namespace(**args), get=get, today=TODAY)
    except SystemExit as e:
        code = e.code or 0
    return code, [json.loads(x) for x in out.getvalue().splitlines()], err.getvalue(), sent, out.getvalue()


def listing(answers, **over):
    return run(board.cmd_list, answers, **dict({"host": HOST, "query": [], "max_ads": 60, "full": False,
                                                "max_age": 60, "limit": None}, **over))


class TheSitemapThenEachAdvert(unittest.TestCase):

    def test_the_newest_first_and_never_the_search(self):
        answers = {RULES_URL: RULES,
                   MAP: sitemap((ad("old-one"), "2026-10-01"), (ad("new-one"), "2026-12-10"),
                                (f"https://{HOST}/jobs/search", "2026-12-12"), ("https://other.example/jobs/x", "2026-12-12")),
                   ad("new-one"): page(title="New"), ad("old-one"): page(title="Old", posted="2026-11-30T00:00:00Z")}
        code, rows, _err, sent, _raw = listing(answers)
        self.assertEqual(code, 0)
        self.assertEqual([r["title"] for r in rows], ["New", "Old"])
        self.assertEqual(sent, [RULES_URL, MAP, ad("new-one"), ad("old-one")])
        self.assertFalse(any("search" in u for u in sent))

    def test_the_generated_valid_through_is_not_a_closing_date(self):
        _c, rows, *_ = listing({RULES_URL: RULES, MAP: sitemap((ad("a"), "2026-12-10")), ad("a"): page()})
        self.assertIsNone(rows[0]["closes"])
        self.assertEqual((rows[0]["posted"], rows[0]["place"], rows[0]["country"]), ("2026-12-09", "Brisbane", "AU"))

    def test_age_decides_and_a_gone_advert_is_counted(self):
        answers = {RULES_URL: RULES, MAP: sitemap((ad("a"), "2026-12-10"), (ad("b"), "2026-09-23"), (ad("c"), "2026-12-01")),
                   ad("a"): page(), ad("b"): page(posted="2026-09-23T00:00:00Z"), ad("c"): (404, "")}
        code, rows, err, *_ = listing(answers)
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("1 gone (404 or 410)", err)
        self.assertIn("1 without one and posted more than 60 days ago", err)

    def test_the_advert_text_and_its_contact_never_leave(self):
        *_, raw = listing({RULES_URL: RULES, MAP: sitemap((ad("a"), "2026-12-10")), ad("a"): page()})
        self.assertNotIn("Ana", raw)
        self.assertNotIn("345 678", raw)


class OnlyThisProduct(unittest.TestCase):

    def test_the_classic_sites_rules_stop_the_run(self):
        code, rows, err, sent, _ = listing({RULES_URL: CLASSIC})
        self.assertEqual((code, rows, sent), (2, [], [RULES_URL]))
        self.assertIn("use pageup.py", err)

    def test_no_sitemap_on_the_host_and_an_empty_sitemap_are_misreadings(self):
        self.assertEqual(listing({RULES_URL: RULES.replace(f"Sitemap: {MAP}\n", "")})[0], 6)
        self.assertEqual(listing({RULES_URL: RULES.replace(MAP, "https://elsewhere.example/sitemap.xml")})[0], 6)
        self.assertEqual(listing({RULES_URL: RULES, MAP: sitemap()})[0], 6)

    def test_the_vendors_own_hosts_are_not_a_careers_host(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            board.host_of("https://careers.pageuppeople.com/311/fb/en/listing/")
        self.assertEqual(board.host_of("https://jobs.yooralla.com.au/jobs/x"), "jobs.yooralla.com.au")
        self.assertEqual(board.host_of("8rhdommdqh.0e5e1b5246f86c65c16a8cab0a907df4.careersite.pageuppeople.com"),
                         "8rhdommdqh.0e5e1b5246f86c65c16a8cab0a907df4.careersite.pageuppeople.com")


class OneAdvert(unittest.TestCase):

    def test_ad(self):
        code, rows, *_ = run(board.cmd_ad, {ad("a"): page()}, url=ad("a"))
        self.assertEqual((code, rows[0]["ledger_id"]), (0, f"pageup-careersite:{HOST}:a"))
        self.assertEqual(run(board.cmd_ad, {ad("a"): (404, "")}, url=ad("a"))[0], 2)
        self.assertEqual(run(board.cmd_ad, {ad("a"): "<html></html>"}, url=ad("a"))[0], 6)


if __name__ == "__main__":
    unittest.main()
